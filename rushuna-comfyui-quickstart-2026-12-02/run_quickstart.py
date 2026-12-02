#!/usr/bin/env python3
"""Quick-start check for the getting-started / flux pages (2026-12-02). Submits three workflows twice each to a
fresh ComfyUI and records wall time (submit -> history done), plus nvidia-smi peak per workflow. Not a benchmark."""
import json, time, urllib.request, subprocess, threading, sys, copy
URL = "http://127.0.0.1:8188"
def post(p):
    r = urllib.request.urlopen(urllib.request.Request(URL + "/prompt", json.dumps({"prompt": p}).encode(),
                               {"Content-Type": "application/json"}))
    return json.load(r)["prompt_id"]
def wait(pid):
    while True:
        h = json.load(urllib.request.urlopen(f"{URL}/history/{pid}"))
        if pid in h and h[pid].get("status", {}).get("completed") is not None:
            return h[pid]
        time.sleep(0.2)
peak = {"v": 0}; stop = {"v": False}
def sampler():
    while not stop["v"]:
        o = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True).stdout.strip()
        try: peak["v"] = max(peak["v"], int(o))
        except ValueError: pass
        time.sleep(0.5)
ZDEF_POS = ("anime RPG game style, cute anime girl with gigantic fennec ears and a big fluffy fox tail with long wavy "
            "blonde hair and large blue eyes blonde colored eyelashes wearing a pink sweater a large oversized gold "
            "trimmed black winter coat and a long blue maxi skirt and a red scarf, she is sitting beside a campfire in "
            "the wilderness at night playing guitar with a milky way galaxy sky")
ZDEF_NEG = "low quality, bad anatomy, extra digits, missing digits, extra limbs, missing limbs"
default_zimage = {  # ComfyUI frontend prodDefaultGraph (v0.47.0 frontend), converted to API format by hand
 "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "z_image_turbo_bf16.safetensors", "weight_dtype": "default"}},
 "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_4b.safetensors", "type": "lumina2", "device": "default"}},
 "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
 "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": 3}},
 "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": ZDEF_POS}},
 "6": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": ZDEF_NEG}},
 "7": {"class_type": "EmptySD3LatentImage", "inputs": {"width": 1024, "height": 1024, "batch_size": 1}},
 "8": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["5", 0], "negative": ["6", 0],
       "latent_image": ["7", 0], "seed": 42, "steps": 8, "cfg": 1, "sampler_name": "res_multistep",
       "scheduler": "simple", "denoise": 1}},
 "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["3", 0]}},
 "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": "qs-default-zimage"}},
}
sdxl = {  # legacy default graph (CheckpointLoaderSimple, 20 steps, cfg 8, euler/normal) with the page's two edits
 "4": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "juggernautXL_ragnarok.safetensors"}},
 "6": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["4", 1], "text": "beautiful scenery nature glass bottle landscape, , purple galaxy bottle,"}},
 "7": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["4", 1], "text": "text, watermark"}},
 "5": {"class_type": "EmptyLatentImage", "inputs": {"width": 1024, "height": 1024, "batch_size": 1}},
 "3": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["6", 0], "negative": ["7", 0],
       "latent_image": ["5", 0], "seed": 42, "steps": 20, "cfg": 8, "sampler_name": "euler", "scheduler": "normal", "denoise": 1}},
 "8": {"class_type": "VAEDecode", "inputs": {"samples": ["3", 0], "vae": ["4", 2]}},
 "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "qs-sdxl"}},
}
a5 = json.load(open(sys.argv[1])); a5 = a5.get("prompt", a5)
a5["noise"]["inputs"]["noise_seed"] = 42; a5["save"]["inputs"]["filename_prefix"] = "qs-klein4b"
out = []
for name, wf in [("default-zimage", default_zimage), ("sdxl-juggernaut", sdxl), ("flux2-klein-4b", a5)]:
    peak["v"] = 0; stop["v"] = False; t = threading.Thread(target=sampler); t.start()
    for run in (1, 2, 3):
        w = copy.deepcopy(wf)
        for n in w.values():  # new seed per run, so ComfyUI's result cache can't answer
            if "seed" in n["inputs"]: n["inputs"]["seed"] = 1000 + run
            if "noise_seed" in n["inputs"]: n["inputs"]["noise_seed"] = 1000 + run
        t0 = time.time(); pid = post(w); h = wait(pid); dt = time.time() - t0
        st = h["status"]; imgs = [i["filename"] for n in h["outputs"].values() for i in n.get("images", [])]
        rec = {"workflow": name, "run": run, "seconds": round(dt, 2), "status": st.get("status_str"), "images": imgs}
        print(json.dumps(rec), flush=True); out.append(rec)
    stop["v"] = True; t.join()
    print(json.dumps({"workflow": name, "peak_mib": peak["v"]}), flush=True); out.append({"workflow": name, "peak_mib": peak["v"]})
json.dump(out, open(sys.argv[2] if len(sys.argv) > 2 else "quickstart-results.json", "w"), indent=1)
