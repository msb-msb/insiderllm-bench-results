"""Stage working copies for a pass (lock G4 "Working copies", G7) and re-hash them on the rig.

  ~/comfy-2026-11/venv/bin/python stage.py --repo /mnt/models/comfy-2026-11/repo --rows 1 2 3 ... --log rehash.jsonl
  ~/comfy-2026-11/venv/bin/python stage.py --repo ... --arms A1 A2 --log rehash.jsonl

* --repo holds the rig's working copies in LLM_repo's layout (<publisher>/<repo>/<path>), copied from Miu
  LLM_repo/image-gen-2026-11/ (canonical copy, invariant (ae)).
* Each row's working copy is sha256'd from the rig's disk and compared with the lock's file table
  (transfer/manifest-2026-11-26.json, which holds the table rows incl. F1). A mismatch stops the script.
* Matching copies get a symlink in ComfyUI/models/<folder>/<name> (models.py), and the two input images are copied
  into ComfyUI/input/. Every hash is appended to --log with a timestamp.
"""
import argparse, hashlib, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from models import ROWS, ARM_ROWS

COMFY = os.path.expanduser("~/comfy-2026-11/ComfyUI")
MANIFEST = os.path.join(HERE, "..", "transfer", "manifest-2026-11-26.json")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(64 << 20):
            h.update(b)
    return h.hexdigest()


ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True)
ap.add_argument("--rows", type=int, nargs="*", default=[])
ap.add_argument("--arms", nargs="*", default=[])
ap.add_argument("--log", required=True)
a = ap.parse_args()
rows = sorted(set(a.rows) | {r for arm in a.arms for r in ARM_ROWS[arm]})
table = json.load(open(MANIFEST))  # list in file-table order: row = index + 1
bad = 0
with open(a.log, "a") as log:
    for row in rows:
        t = table[row - 1]
        src = os.path.join(a.repo, t["repo"].split("/")[0], t["repo"].split("/")[1], t["path"])
        got = sha256(src)
        ok = got == t["sha256"] and os.path.getsize(src) == t["size"]
        rec = {"time": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "row": row, "repo": t["repo"], "commit": t["commit"],
               "path": t["path"], "rig_copy": src, "size": os.path.getsize(src), "sha256": got, "match": ok}
        log.write(json.dumps(rec) + "\n")
        print(row, "OK " if ok else "BAD", got[:16], t["path"], flush=True)
        if not ok:
            bad += 1
            continue
        if ROWS[row]:
            folder, nm = ROWS[row]
            d = os.path.join(COMFY, "models", folder)
            os.makedirs(d, exist_ok=True)
            link = os.path.join(d, nm)
            if os.path.lexists(link):
                os.remove(link)
            os.symlink(src, link)
for img in ("cn-canny-1024.png", "up-in-1024.png"):
    os.makedirs(os.path.join(COMFY, "input"), exist_ok=True)
    os.system(f"cp -p '{os.path.join(HERE, 'inputs', img)}' '{os.path.join(COMFY, 'input', img)}'")
sys.exit(1 if bad else 0)
