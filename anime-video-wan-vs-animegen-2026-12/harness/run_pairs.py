"""Twelve clips for PLAN.md, on Tamanna: each still animated once by Wan 2.2 A14B Q8 and once by AnimeGen-I2V Q8.
  cd ~/anime-ab-2026-12/harness && ~/video-2026-12/venv/bin/python run_pairs.py --stills ../stills --out ../run1
Graphs are V2-Q8 and V4-Q8 of video-gen-comfyui-2026-12 (build_workflows.py, unchanged) with only image, prompt and seed
swapped. run_one/clip_facts/wait_up/machine_state are run_arm.py's, with the /history fix. One ComfyUI per model, fresh start.
No re-rolls: a finished clip is never remade."""
import argparse, asyncio, hashlib, json, os, shutil, signal, subprocess, sys, time, uuid
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import aiohttp, run_arm as ra, build_workflows as bw
MODELS = {"wan22": "V2-Q8", "animegen": "V4-Q8"}

async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--stills", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(); out = os.path.abspath(a.out); os.makedirs(out)
    S = json.load(open(os.path.join(HERE, "scenes.json")))
    st = ra.machine_state(); assert not st["compute_apps"], "GPU busy: " + st["compute_apps"]
    res = {"state_before": st, "runs": []}
    for s in S["scenes"]:
        shutil.copy2(os.path.join(a.stills, s["id"] + ".png"), os.path.join(ra.COMFY, "input", f"anime-ab-{s['id']}.png"))
    for model, arm in MODELS.items():
        g0, sp = bw.ARMS[arm]()
        assert (g0["i2v"]["inputs"]["width"], g0["i2v"]["inputs"]["height"], g0["i2v"]["inputs"]["length"]) == (832, 480, 81)
        log = open(os.path.join(out, f"comfy-{model}.log"), "w")
        p = subprocess.Popen([ra.PY, "main.py", "--port", "8188", "--disable-auto-launch", "--preview-method", "none"],
                             cwd=ra.COMFY, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=None)) as sess:
                await ra.wait_up(sess, p); cid = str(uuid.uuid4())
                async with sess.ws_connect(f"{ra.URL}/ws?clientId={cid}", max_msg_size=0) as ws:
                    for s in S["scenes"]:
                        g = json.loads(json.dumps(g0))
                        g["img"]["inputs"]["image"] = f"anime-ab-{s['id']}.png"
                        g["pos"]["inputs"]["text"] = S["motion_prefix"] + s["motion"]
                        for node, key in sp: g[node]["inputs"][key] = s["video_seed"]
                        g["save"]["inputs"]["filename_prefix"] = f"video/anime-ab/{model}/{s['id']}"
                        r = await ra.run_one(sess, ws, cid, g, s["id"])
                        r.update(model=model, scene=s["id"], graph_sha256=hashlib.sha256(json.dumps(g, sort_keys=True).encode()).hexdigest())
                        r["clips"] = ra.clip_facts(r.pop("outputs", {})); res["runs"].append(r)
                        json.dump(res, open(os.path.join(out, "result.json"), "w"), indent=1)
                        c = r["clips"]
                        print(model, s["id"], r["seconds"], "s", "error" if r["error"] else "", "clips", len(c),
                              "ok" if c and c[0].get("smoke_ok") and c[0]["frames"] == 81 else "CHECK", flush=True)
        finally:
            os.killpg(p.pid, signal.SIGINT)
            try: p.wait(30)
            except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL)
            time.sleep(2)
    res["state_after"] = ra.machine_state(); json.dump(res, open(os.path.join(out, "result.json"), "w"), indent=1); print("DONE", flush=True)
asyncio.run(main())
