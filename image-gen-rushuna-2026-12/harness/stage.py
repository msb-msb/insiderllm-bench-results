"""Re-hash canonical copies against transfer/manifest.json and (with --link) symlink them into ComfyUI/models.
  stage.py --log rehash.jsonl [--link]      exit 1 on any mismatch"""
import argparse, hashlib, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from models import ROWS
REPO = "/mnt/llmdata/LLM_repo/image-gen-2026-12"; MODELS = os.path.expanduser("~/comfy-2026-11/ComfyUI/models")
ap = argparse.ArgumentParser(); ap.add_argument("--log", required=True); ap.add_argument("--link", action="store_true")
a = ap.parse_args(); bad = 0
for t in json.load(open(os.path.join(HERE, "..", "transfer", "manifest.json"))):
    src = os.path.join(REPO, t["repo"], t["path"]); h = hashlib.sha256()
    with open(src, "rb") as f:
        os.posix_fadvise(f.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
        while b := f.read(1 << 24):
            h.update(b)
        os.posix_fadvise(f.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
    ok = h.hexdigest() == t["sha256"] and os.path.getsize(src) == t["size"]; bad += not ok
    with open(a.log, "a") as log:
        log.write(json.dumps({"time": time.strftime("%F %T %Z"), "row": t["row"], "path": src, "sha256": h.hexdigest(), "match": ok}) + "\n")
    print(t["row"], "OK" if ok else "BAD", t["path"], flush=True)
    if ok and a.link:
        folder, nm = ROWS[t["row"]]; link = os.path.join(MODELS, folder, nm)
        if os.path.islink(link):
            os.remove(link)
        elif os.path.exists(link):
            sys.exit(f"{link} is a real file, not touching it")
        os.symlink(src, link)
sys.exit(1 if bad else 0)
