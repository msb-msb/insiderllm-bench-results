"""Re-hash a rig's copies against the pre-reg file table and link them into ComfyUI/models/ (G4 "Working copies").

  ~/video-2026-12/venv/bin/python stage.py --repo <root> --arms V1 V2-Q4 ... --log rehash-<rig>-<when>.jsonl [--no-link]

  Tamanna: --repo /mnt/models/video-gen-2026-12/repo (working copies: ungated rows rsynced from Miu's hash-verified
           mirror, gated rows hardlinked from Mark's staging dir, which was checked against F1)
  Rushuna: --repo /mnt/llmdata/LLM_repo/video-gen-2026-12 (the canonical copies themselves, read-only; no second copy)

* Each row's file under <root>/<publisher>/<repo>/<path> is sha256'd from disk (page cache dropped first) and
  compared with transfer/manifest.json (the file table + F1). Size and hash must both match.
* A match gets a symlink ComfyUI/models/<folder>/<name> (models.py). A mismatch is reported, never linked, never
  deleted, and the script exits 1.
* The three input PNGs are copied into ComfyUI/input/. Every hash is appended to --log with a timestamp.
  --no-link only re-hashes (the after-last-arm check).
"""
import argparse, hashlib, json, os, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from models import ROWS, ARM_ROWS

COMFY = os.path.expanduser("~/video-2026-12/ComfyUI")
M = {r["row"]: r for r in json.load(open(os.path.join(HERE, "..", "transfer", "manifest.json")))}


def sha256_disk(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        os.posix_fadvise(f.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
        while b := f.read(64 << 20):
            h.update(b)
    return h.hexdigest()


ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True)
ap.add_argument("--rows", type=int, nargs="*", default=[])
ap.add_argument("--arms", nargs="*", default=[])
ap.add_argument("--log", required=True)
ap.add_argument("--no-link", action="store_true")
a = ap.parse_args()
rows = sorted(set(a.rows) | {r for arm in a.arms for r in ARM_ROWS[arm]})
bad = 0
with open(a.log, "a") as log:
    for row in rows:
        t = M[row]
        src = os.path.join(a.repo, t["repo"], t["path"])
        t0 = time.time()
        got = sha256_disk(src) if os.path.exists(src) else None
        size = os.path.getsize(src) if got else None
        ok = got == t["sha256"] and size == t["size"]
        rec = {"time": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "host": os.uname().nodename, "row": row,
               "repo": t["repo"], "commit": t["commit"], "path": t["path"], "rig_copy": src, "size": size,
               "sha256": got, "want": t["sha256"], "match": ok, "seconds": round(time.time() - t0, 1)}
        log.write(json.dumps(rec) + "\n"); log.flush()
        print(row, "OK " if ok else "BAD", (got or "missing")[:16], t["path"], flush=True)
        if not ok:
            bad += 1
            continue
        if not a.no_link:
            folder, nm = ROWS[row]
            d = os.path.join(COMFY, "models", folder)
            os.makedirs(d, exist_ok=True)
            link = os.path.join(d, nm)
            if os.path.lexists(link):
                os.remove(link)
            os.symlink(src, link)
if not a.no_link:
    os.makedirs(os.path.join(COMFY, "input"), exist_ok=True)
    for img in ("vid-in-1280x704.png", "vid-in-832x480.png", "vid-in-768x512.png"):
        shutil.copy2(os.path.join(HERE, "inputs", img), os.path.join(COMFY, "input", img))
print("DONE stage rows", len(rows), "bad", bad)
sys.exit(1 if bad else 0)
