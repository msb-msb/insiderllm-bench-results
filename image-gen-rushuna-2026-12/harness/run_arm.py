"""Copy of image-gen-comfyui-2026-11/harness/run_arm.py for the 2026-12 Rushuna pre-reg. Changes: seed_paths.json lists
one or more paths per arm (Q-PE reseeds the enhancer too), text outputs (the rewritten prompt) are kept, and the Ollama
service state is recorded. Protocol and timing unchanged. Original header:

Run one arm of the image-gen lock (G6 per-arm protocol) on the rig it's started on.

  ~/comfy-2026-11/venv/bin/python run_arm.py --arm A2 --cell A2 --out ~/comfy-2026-11/runs [--reserve-vram 4] [--extra-arg ...]

1. Machine state: nvidia-smi memory/processes/persistence/power, free -m, /proc/vmstat swap counters.
2. nvidia-smi logger (-lms 200: memory.used plus PCIe gen/width, utilisation, power) across warm-up and scored runs.
3. ComfyUI started fresh: python main.py --port 8188 --disable-auto-launch --preview-method none [+ cell flags].
4. Warm-up at seed 20251125+99 (reported as cold time, not scored), then three scored runs at 20251125, +1, +2.
   s/image = wall time from the /prompt POST to the websocket's execution_success for that prompt id.
5. ComfyUI stopped; log, outputs (PNG sha256 + mean pixel value), timings and swap deltas written to <out>/<cell>/.
Nothing here judges void/hit; summarize.py does that from result.json.
"""
import argparse, asyncio, hashlib, json, os, signal, subprocess, sys, time, uuid
import aiohttp
import numpy as np
from PIL import Image

HOME = os.path.expanduser("~/comfy-2026-11")
COMFY = os.path.join(HOME, "ComfyUI")
PY = os.path.join(HOME, "venv/bin/python")
HERE = os.path.dirname(os.path.abspath(__file__))
BASE_SEED = 20251125
URL = "http://127.0.0.1:8188"


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout


def vmstat_swap():
    v = dict(l.split() for l in open("/proc/vmstat") if l.startswith(("pswpin", "pswpout")))
    return {k: int(x) for k, x in v.items()}


def machine_state():
    return {
        "time": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "gpu": sh("nvidia-smi --query-gpu=name,driver_version,memory.used,memory.total,persistence_mode,"
                  "power.limit,power.default_limit,pcie.link.gen.max,pcie.link.width.max --format=csv,noheader").strip(),
        "compute_apps": sh("nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader").strip(),
        "free_m": sh("free -m").strip(),
        "swap": sh("swapon --show --bytes").strip(),
        "vmstat": vmstat_swap(),
        "ollama_service": sh("systemctl is-active ollama").strip(),
        "ollama_procs": sh("pgrep -a ollama").strip(),
        "comfy_procs": sh("pgrep -af 'main.py --port'").strip(),
    }


async def wait_up(sess, proc, timeout=600):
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


async def run_one(sess, ws, client_id, wf, label):
    t_post = time.perf_counter()
    wall_post = time.time()
    async with sess.post(URL + "/prompt", json={"prompt": wf, "client_id": client_id}) as r:
        body = await r.json()
        if r.status != 200:
            return {"label": label, "error": body}
    pid = body["prompt_id"]
    err = None
    while True:
        msg = await ws.receive(timeout=7200)
        if msg.type != aiohttp.WSMsgType.TEXT:
            continue
        m = json.loads(msg.data)
        d = m.get("data", {})
        if d.get("prompt_id") != pid:
            continue
        if m["type"] == "execution_success":
            break
        if m["type"] in ("execution_error", "execution_interrupted"):
            err = d
            break
    t_done = time.perf_counter()
    async with sess.get(f"{URL}/history/{pid}") as r:
        hist = (await r.json()).get(pid, {})
    return {"label": label, "prompt_id": pid, "wall_post": wall_post, "wall_done": time.time(),
            "seconds": round(t_done - t_post, 3), "error": err, "outputs": hist.get("outputs", {})}


def image_facts(outputs):
    files = []
    for node in outputs.values():
        for im in node.get("images", []):
            p = os.path.join(COMFY, "output", im.get("subfolder", ""), im["filename"])
            a = np.asarray(Image.open(p).convert("RGB"), dtype=np.float32)
            files.append({"file": p, "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(),
                          "mean_pixel": round(float(a.mean()), 2), "size": list(a.shape[1::-1])})
    return files


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True, help="workflow name in workflows/")
    ap.add_argument("--cell", required=True, help="cell id for the output folder, e.g. A4a-R2 or A2-8G")
    ap.add_argument("--out", required=True)
    ap.add_argument("--reserve-vram", type=float)
    ap.add_argument("--extra-arg", action="append", default=[])
    a = ap.parse_args()

    out = os.path.join(os.path.expanduser(a.out), a.cell)
    os.makedirs(out, exist_ok=True)
    wf_base = json.load(open(os.path.join(HERE, "workflows", f"{a.arm}.json")))
    seed_path = json.load(open(os.path.join(HERE, "workflows", "seed_paths.json"))).get(a.arm)
    res = {"arm": a.arm, "cell": a.cell, "reserve_vram": a.reserve_vram, "extra_args": a.extra_arg,
           "state_before": machine_state()}

    gpu_log = open(os.path.join(out, "gpu.csv"), "w")
    smi = subprocess.Popen(["nvidia-smi", "--query-gpu=timestamp,memory.used,pcie.link.gen.current,"
                            "pcie.link.width.current,utilization.gpu,power.draw", "--format=csv,nounits", "-lms", "200"],
                           stdout=gpu_log, stderr=subprocess.STDOUT)
    cmd = [PY, "main.py", "--port", "8188", "--disable-auto-launch", "--preview-method", "none"]
    if a.reserve_vram is not None:
        cmd += ["--reserve-vram", str(a.reserve_vram)]
    cmd += a.extra_arg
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
                plan = [("warmup", BASE_SEED + 99)] + [(f"scored{i}", BASE_SEED + i) for i in range(3)]
                for label, seed in plan:
                    wf = json.loads(json.dumps(wf_base))
                    for node, key in seed_path:
                        wf[node]["inputs"][key] = seed
                    wf["save"]["inputs"]["filename_prefix"] = f"{a.cell}/{label}_s{seed}"
                    if label != "warmup":
                        res.setdefault("vmstat_scored_start", vmstat_swap())
                    r = await run_one(sess, ws, client_id, wf, label)
                    r["seed"] = seed
                    if r.get("outputs"):
                        r["texts"] = [x for o in r["outputs"].values() for x in o.get("text", [])]
                        r["images"] = image_facts(r.pop("outputs"))
                    runs.append(r)
                    print(json.dumps({k: r.get(k) for k in ("label", "seconds", "error")}), flush=True)
                    if r.get("error"):
                        break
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
        smi.terminate()
        res["state_after"] = machine_state()
        json.dump(res, open(os.path.join(out, "result.json"), "w"), indent=1)
        print("wrote", os.path.join(out, "result.json"))


if __name__ == "__main__":
    asyncio.run(main())
