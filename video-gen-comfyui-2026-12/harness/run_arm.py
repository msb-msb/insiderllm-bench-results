"""Run one arm of the video-gen pre-reg (G6 per-arm protocol) on the rig it's started on.

  ~/video-2026-12/venv/bin/python run_arm.py --arm V2-Q4 --out ~/video-2026-12/runs
  ~/video-2026-12/venv/bin/python run_arm.py --arm V3-Q4-L --out ... --load-test     (G11 item 4; nothing scored)

1. Machine state: nvidia-smi (driver, persistence, power, PCIe max, compute apps), kernel, free -b, swap, vmstat swap
   counters, Ollama/ComfyUI processes.
2. nvidia-smi logger every 200 ms (memory.used, PCIe gen/width, utilisation, power) and a RAM sampler every 1 s
   (MemTotal - MemAvailable) across the whole arm, each sample tagged with the run label.
3. ComfyUI started fresh (G6 step 1): python main.py --port 8188 --disable-auto-launch --preview-method none, plus
   the arm's G5 flags (models.ARM_FLAGS). Every arm cold-loads.
4. Scored mode: warm-up at seed 20261204+99 (cold time, not scored), then seeds 20261204, +1, +2.
   Seconds per clip = wall time from the /prompt POST to the websocket's execution_success for that prompt id.
   Run cap (G6 step 6): a run past 120 min is interrupted and recorded as "did not finish under the cap".
   Load-test mode: one run of workflows/loadtest/<workflow>.json at seed +99, no scored runs.
5. ComfyUI stopped; comfy.log, gpu.csv, ram.csv, result.json written to <out>/<cell>/. Each saved clip is hashed and
   smoke-checked with PyAV (G6 step 7): playable, frame count/size/fps, mean pixel of first/middle/last frame,
   mean |first - last|.
Nothing here judges void/hit/band; summarize.py does that from result.json.
"""
import argparse, asyncio, hashlib, json, os, signal, subprocess, sys, threading, time, uuid
import aiohttp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from models import ARM_FLAGS, ARM_WORKFLOW

HOME = os.path.expanduser("~/video-2026-12")
COMFY = os.path.join(HOME, "ComfyUI")
PY = os.path.join(HOME, "venv/bin/python")
BASE_SEED = 20261204
URL = "http://127.0.0.1:8188"
RUN_CAP_S = 120 * 60
label_now = ["startup"]


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout


def vmstat_swap():
    v = dict(l.split() for l in open("/proc/vmstat") if l.startswith(("pswpin", "pswpout")))
    return {k: int(x) for k, x in v.items()}


def mem_used():
    m = dict((l.split(":")[0], int(l.split()[1])) for l in open("/proc/meminfo"))
    return (m["MemTotal"] - m["MemAvailable"]) * 1024, (m["SwapTotal"] - m["SwapFree"]) * 1024


def machine_state():
    return {
        "time": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "host": os.uname().nodename, "kernel": os.uname().release,
        "gpu": sh("nvidia-smi --query-gpu=name,driver_version,memory.used,memory.total,persistence_mode,"
                  "power.limit,power.default_limit,pcie.link.gen.max,pcie.link.width.max --format=csv,noheader").strip(),
        "compute_apps": sh("nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader").strip(),
        "free_b": sh("free -b").strip(),
        "swap": sh("swapon --show --bytes").strip(),
        "vmstat": vmstat_swap(),
        "ollama_procs": sh("pgrep -a ollama").strip(),
        "comfy_procs": sh("pgrep -af 'main.py --port'").strip(),
        "apt_timers": sh("systemctl is-active apt-daily.timer apt-daily-upgrade.timer unattended-upgrades").split(),
    }


def ram_sampler(path, stop):
    with open(path, "w") as f:
        f.write("time,label,mem_used_b,swap_used_b\n")
        while not stop.is_set():
            u, s = mem_used()
            f.write(f"{time.time():.1f},{label_now[0]},{u},{s}\n"); f.flush()
            stop.wait(1.0)


async def wait_up(sess, proc, timeout=900):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if proc.poll() is not None:
            raise RuntimeError(f"ComfyUI exited with {proc.returncode} during startup")
        try:
            async with sess.get(URL + "/system_stats") as r:
                if r.status == 200:
                    return await r.json()
        except aiohttp.ClientError:
            pass
        await asyncio.sleep(1)
    raise RuntimeError("ComfyUI did not come up")


async def fetch_history(sess, pid, need_outputs=True, timeout=60.0, every=0.25):
    """Fixed 2026-12-30, after the scored runs (which used sha256 82f4aad2...c26f): ComfyUI sends execution_success
    before it writes the outputs to /history, so one read straight after it could come back empty (README deviation 3).
    Poll until the prompt has outputs. The run's end time is taken before this, so seconds per clip are unaffected.
    Returns (history entry, seconds waited); after the timeout, whatever is there."""
    t0 = time.perf_counter()
    while True:
        async with sess.get(f"{URL}/history/{pid}") as r:
            hist = (await r.json()).get(pid, {})
        waited = time.perf_counter() - t0
        if hist.get("outputs") or not need_outputs or waited > timeout:
            return hist, round(waited, 3)
        await asyncio.sleep(every)


async def run_one(sess, ws, client_id, wf, label):
    t_post = time.perf_counter(); wall_post = time.time()
    async with sess.post(URL + "/prompt", json={"prompt": wf, "client_id": client_id}) as r:
        body = await r.json()
        if r.status != 200:
            return {"label": label, "error": body, "seconds": None}
    pid = body["prompt_id"]
    err, capped = None, False
    while True:
        left = RUN_CAP_S - (time.perf_counter() - t_post)
        if left <= 0:
            capped = True
            async with sess.post(URL + "/interrupt") as _:
                pass
            err = {"run_cap": "did not finish under the 120 min cap (G6 step 6)"}
            break
        try:
            msg = await ws.receive(timeout=min(left, 60))
        except asyncio.TimeoutError:
            continue
        if msg.type != aiohttp.WSMsgType.TEXT:
            continue
        m = json.loads(msg.data); d = m.get("data", {})
        if d.get("prompt_id") != pid:
            continue
        if m["type"] == "execution_success":
            break
        if m["type"] in ("execution_error", "execution_interrupted"):
            err = d
            break
    t_done = time.perf_counter()
    hist, waited = await fetch_history(sess, pid, need_outputs=not err)
    return {"label": label, "prompt_id": pid, "wall_post": wall_post, "wall_done": time.time(),
            "seconds": None if capped else round(t_done - t_post, 3), "capped": capped, "error": err,
            "outputs": hist.get("outputs", {}), "history_wait_s": waited}


def clip_facts(outputs):
    import av
    files = []
    for node in outputs.values():
        for it in node.get("images", []) + node.get("videos", []) + node.get("gifs", []):
            p = os.path.join(COMFY, "output", it.get("subfolder", ""), it["filename"])
            rec = {"file": p, "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(), "bytes": os.path.getsize(p)}
            try:
                with av.open(p) as c:
                    vs = c.streams.video[0]
                    frames = [f.to_ndarray(format="rgb24").astype(np.float32) for f in c.decode(vs)]
                    rec.update(playable=len(frames) > 0, frames=len(frames), size=[vs.width, vs.height],
                               fps=float(vs.average_rate) if vs.average_rate else None, codec=vs.codec_context.name,
                               audio_streams=len(c.streams.audio))
                if frames:
                    first, mid, last = frames[0], frames[len(frames) // 2], frames[-1]
                    rec["mean_pixel"] = [round(float(x.mean()), 2) for x in (first, mid, last)]
                    rec["mad_first_last"] = round(float(np.abs(first - last).mean()), 3)
                    rec["smoke_ok"] = all(5 <= v <= 250 for v in rec["mean_pixel"]) and rec["mad_first_last"] > 1.0
            except Exception as e:  # unplayable is a finding, not a crash
                rec.update(playable=False, decode_error=repr(e))
            files.append(rec)
    return files


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True, help="arm id from G5, e.g. V1, V1-8G, V3-Q4-L, V5-6G")
    ap.add_argument("--out", required=True)
    ap.add_argument("--load-test", action="store_true", help="G11 item 4: one reduced run, nothing scored")
    ap.add_argument("--extra-flag", action="append", default=[],
                    help="extra ComfyUI flag (diagnostic load tests only, or an amendment that names it); recorded")
    ap.add_argument("--cell-suffix", default="", help="appended to the output folder name, e.g. -rv2")
    a = ap.parse_args()

    wf_name = ARM_WORKFLOW.get(a.arm, a.arm)
    flags = ARM_FLAGS.get(a.arm, []) + [x for f in a.extra_flag for x in f.split()]
    cell = a.arm + a.cell_suffix + ("-loadtest" if a.load_test else "")
    out = os.path.join(os.path.expanduser(a.out), cell)
    os.makedirs(out, exist_ok=True)
    wdir = os.path.join(HERE, "workflows", "loadtest" if a.load_test else "")
    wf_base = json.load(open(os.path.join(wdir, f"{wf_name}.json")))
    seed_paths = json.load(open(os.path.join(HERE, "workflows", "seed_paths.json")))[wf_name]
    res = {"arm": a.arm, "workflow": wf_name, "load_test": a.load_test, "flags": flags, "extra_flags": a.extra_flag,
           "workflow_sha256": hashlib.sha256(open(os.path.join(wdir, f"{wf_name}.json"), "rb").read()).hexdigest(),
           "state_before": machine_state()}

    gpu_log = open(os.path.join(out, "gpu.csv"), "w")
    smi = subprocess.Popen(["nvidia-smi", "--query-gpu=timestamp,memory.used,pcie.link.gen.current,"
                            "pcie.link.width.current,utilization.gpu,power.draw", "--format=csv,nounits", "-lms", "200"],
                           stdout=gpu_log, stderr=subprocess.STDOUT)
    stop = threading.Event()
    rt = threading.Thread(target=ram_sampler, args=(os.path.join(out, "ram.csv"), stop), daemon=True); rt.start()
    cmd = [PY, "main.py", "--port", "8188", "--disable-auto-launch", "--preview-method", "none"] + flags
    res["launch"] = " ".join(cmd[1:])
    log = open(os.path.join(out, "comfy.log"), "w")
    t_launch = time.time()
    proc = subprocess.Popen(cmd, cwd=COMFY, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    runs = []
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=None)) as sess:
            res["system_stats"] = await wait_up(sess, proc)
            res["startup_seconds"] = round(time.time() - t_launch, 1)
            client_id = str(uuid.uuid4())
            async with sess.ws_connect(f"{URL}/ws?clientId={client_id}", max_msg_size=0) as ws:
                plan = [("warmup", BASE_SEED + 99)]
                if not a.load_test:
                    plan += [(f"scored{i}", BASE_SEED + i) for i in range(3)]
                for label, seed in plan:
                    wf = json.loads(json.dumps(wf_base))
                    for node, key in seed_paths:
                        wf[node]["inputs"][key] = seed
                    wf["save"]["inputs"]["filename_prefix"] = f"video/{cell}/{label}_s{seed}"
                    if label.startswith("scored"):
                        res.setdefault("vmstat_scored_start", vmstat_swap())
                    label_now[0] = label
                    r = await run_one(sess, ws, client_id, wf, label)
                    r["seed"] = seed
                    if r.get("outputs"):
                        r["clips"] = clip_facts(r.pop("outputs"))
                    runs.append(r)
                    print(json.dumps({k: r.get(k) for k in ("label", "seconds", "error")}), flush=True)
                    if r.get("error"):
                        break
                label_now[0] = "after"
                res["vmstat_scored_end"] = vmstat_swap()
    except Exception as e:  # recorded, not hidden: an OOM or crash is a result (G6 void rules)
        res["exception"] = repr(e)
    finally:
        res["runs"] = runs
        res["comfy_returncode_before_stop"] = proc.poll()
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGINT)
            try:
                proc.wait(30)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
        time.sleep(1)
        smi.terminate(); stop.set(); rt.join(5)
        res["state_after"] = machine_state()
        json.dump(res, open(os.path.join(out, "result.json"), "w"), indent=1)
        print("wrote", os.path.join(out, "result.json"))


if __name__ == "__main__":
    asyncio.run(main())
