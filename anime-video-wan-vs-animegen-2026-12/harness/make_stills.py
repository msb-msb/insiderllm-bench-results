"""Stills for the anime video comparison, on Rushuna: Z-Image-Turbo (workflow Z of image-gen-rushuna-2026-12), 1664x960.
  ~/comfy-2026-11/venv/bin/python make_stills.py --workflow Z.json --out ~/anime-ab-2026-12/stills [--only 1-keeper --bump 1]
--bump N adds N to a scene's still seed (PLAN.md: one with a clear fault is remade with the next seed)."""
import argparse, json, os, shutil, signal, subprocess, time, urllib.request
C = os.path.expanduser("~/comfy-2026-11/ComfyUI"); PY = os.path.expanduser("~/comfy-2026-11/venv/bin/python")
U = "http://127.0.0.1:8188"
def get(p): return json.load(urllib.request.urlopen(U + p, timeout=10))
ap = argparse.ArgumentParser(); ap.add_argument("--workflow"); ap.add_argument("--out"); ap.add_argument("--only"); ap.add_argument("--bump", type=int, default=0)
a = ap.parse_args(); here = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(here, "scenes.json"))); os.makedirs(a.out, exist_ok=True)
busy = subprocess.run("nvidia-smi --query-compute-apps=pid --format=csv,noheader", shell=True, capture_output=True, text=True).stdout.strip()
assert not busy, "GPU busy: " + busy
log = open(os.path.join(a.out, "comfy.log"), "a")
p = subprocess.Popen([PY, "main.py", "--port", "8188", "--disable-auto-launch"], cwd=C, stdout=log, stderr=log, start_new_session=True)
try:
    for _ in range(180):
        try: get("/system_stats"); break
        except Exception: assert p.poll() is None, "ComfyUI exited"; time.sleep(1)
    for s in S["scenes"]:
        if a.only and s["id"] != a.only: continue
        seed = s["still_seed"] + a.bump * 100
        g = json.load(open(a.workflow))
        g["pos"]["inputs"]["text"] = S["still_prefix"] + s["still"]; g["sampler"]["inputs"]["seed"] = seed
        g["latent"]["inputs"].update(width=1664, height=960); g["save"]["inputs"]["filename_prefix"] = f"anime-ab/{s['id']}_s{seed}"
        r = urllib.request.Request(U + "/prompt", json.dumps({"prompt": g}).encode(), {"Content-Type": "application/json"})
        pid = json.load(urllib.request.urlopen(r))["prompt_id"]; t = time.time()
        while True:
            h = get(f"/history/{pid}").get(pid, {})
            if h.get("outputs"): break
            assert h.get("status", {}).get("status_str") != "error" and time.time() - t < 400, h.get("status")
            time.sleep(0.5)
        im = h["outputs"]["save"]["images"][0]
        shutil.copy2(os.path.join(C, "output", im["subfolder"], im["filename"]), os.path.join(a.out, f"{s['id']}_s{seed}.png"))
        print(s["id"], seed, round(time.time() - t, 1), "s", flush=True)
finally:
    os.killpg(p.pid, signal.SIGINT)
    try: p.wait(30)
    except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL)
