#!/usr/bin/env python3
"""Video-gen pre-reg (docs/candidates/video-gen-comfyui-3060-3090-2026-12.md), G4 transfer.

Runs on Miu. For each manifest row:
  1. source -> Rushuna canonical store, streamed through Miu (nothing written to Miu or to Tamanna's /):
       hf      : curl on Tamanna fetches resolve/<commit>/<path> (ungated rows only; no token is sent)
       staged  : cat of the file Mark already downloaded into Tamanna's staging dir (gated rows 17, 19-22)
       miu     : row 25 only, the identical image-gen clip_l already in Miu's LLM_repo
     The source side hashes the stream (tee -> sha256sum). Rushuna writes <dst>.part and hashes it from disk.
  2. Rushuna canonical -> Miu mirror; Miu hashes the mirror copy from disk.
  All hashes must equal the manifest sha256 (lock table + F1), or the file is fetched again (one retry).
  On success: <file>.sha256-verified markers next to the canonical and mirror copies, one log line per step.

Usage: stream.py [--rows N ...] [--workers 2] [--source-gated staged]
Hosts: TAMANNA_SSH (default tamanna), RUSHUNA_SSH (default rushuna). Checked with BatchMode before anything starts.
Stop: kill this process group; remote cats/curls die on the broken pipe.
"""
import argparse, hashlib, json, os, queue, re, shlex, subprocess, sys, threading, time

D = os.path.dirname(os.path.abspath(__file__))
M = {r["row"]: r for r in json.load(open(os.path.join(D, "manifest.json")))}
TAM = os.environ.get("TAMANNA_SSH", "tamanna")
RUS = os.environ.get("RUSHUNA_SSH", "rushuna")
CANON = "/mnt/llmdata/LLM_repo/video-gen-2026-12"                       # Rushuna, canonical (Mark, 2026-12-04)
MIRROR = "/media/minotaur/Storage_Disk_1/LLM_repo/video-gen-2026-12"    # Miu, mirror
STAGE = "/mnt/models/video-gen-2026-12/staging"                         # Tamanna, gated downloads (Mark's run)
ROW25_MIU = "/media/minotaur/Storage_Disk_1/LLM_repo/image-gen-2026-11/comfyanonymous/flux_text_encoders/clip_l.safetensors"
LOG = open(os.path.join(D, "stream-" + time.strftime("%F") + ".log"), "a", buffering=1)
lk = threading.Lock()


def log(*a):
    with lk:
        LOG.write(time.strftime("%F %T ") + " ".join(map(str, a)) + "\n")
        print(*a, flush=True)


def sha_local(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def ssh(host, cmd, **kw):
    return subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ServerAliveInterval=30", host, cmd], **kw)


def source_cmd(r, mode):
    q = shlex.quote
    if mode == "hf":
        url = f"https://huggingface.co/{r['repo']}/resolve/{r['commit']}/{r['path']}"
        return TAM, f"bash -c {q('set -o pipefail; curl -sSfL --retry 5 --retry-delay 10 ' + q(url) + ' | tee >(sha256sum >&2)')}"
    if mode == "staged":
        src = f"{STAGE}/{r['repo']}/{r['path']}"
        return TAM, f"bash -c {q('set -o pipefail; cat ' + q(src) + ' | tee >(sha256sum >&2)')}"
    if mode == "miu":
        return None, None
    raise ValueError(mode)


def one(n, gated_mode):
    r = M[n]; want = r["sha256"]; assert re.fullmatch("[0-9a-f]{64}", want)
    rel = f"{r['repo']}/{r['path']}"
    dst = f"{CANON}/{rel}"; mir = os.path.join(MIRROR, rel)
    mode = "miu" if n == 25 else (gated_mode if r["gated"] else "hf")
    if r["gated"] and mode == "hf":
        log(f"#{n} REFUSED: gated row needs Mark's staged download (fetch_gated_ltx.sh)"); return False
    if os.path.exists(mir + ".sha256-verified"):
        log(f"#{n} skip (mirror already verified)"); return True
    for attempt in (1, 2):
        t0 = time.time()
        sink = f"mkdir -p {shlex.quote(os.path.dirname(dst))} && cat > {shlex.quote(dst + '.part')}"
        if mode == "miu":
            src_hash = sha_local(ROW25_MIU)
            with open(ROW25_MIU, "rb") as f:
                p2 = ssh(RUS, sink, stdin=f, stderr=subprocess.PIPE)
            rc1 = 0; err = ""
        else:
            host, cmd = source_cmd(r, mode)
            p1 = subprocess.Popen(["ssh", "-o", "BatchMode=yes", "-o", "ServerAliveInterval=30", host, cmd],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            p2 = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ServerAliveInterval=30", RUS, sink],
                                stdin=p1.stdout, stderr=subprocess.PIPE)
            p1.stdout.close(); err = p1.stderr.read().decode(errors="replace"); rc1 = p1.wait()
            hs = re.findall(r"\b[0-9a-f]{64}\b", err); src_hash = hs[-1] if hs else None
        chk = ssh(RUS, f"stat -c %s {shlex.quote(dst + '.part')} && sha256sum {shlex.quote(dst + '.part')}",
                  capture_output=True, text=True)
        out = chk.stdout.split()
        size = int(out[0]) if out and out[0].isdigit() else -1
        rus_hash = out[1] if len(out) > 1 else None
        dt = time.time() - t0
        good = rc1 == 0 and p2.returncode == 0 and src_hash == want and rus_hash == want and size == r["size"]
        log(f"#{n} canon try{attempt} src={mode} bytes={size}/{r['size']} {size / max(dt, 1) / 2**20:.1f}MiB/s "
            f"source={src_hash} rushuna={rus_hash} want={want} {'OK' if good else 'FAIL'} {rel}"
            + ("" if good else " err=" + err.strip()[-300:].replace("\n", " | ")))
        if good:
            marker = (f"{want}  {os.path.basename(dst)}\\nsource={mode}:{src_hash}\\nrushuna_disk={rus_hash}\\n"
                      f"repo={r['repo']}@{r['commit']}\\nverified={time.strftime('%FT%T%z')}\\n")
            ssh(RUS, f"mv -f {shlex.quote(dst + '.part')} {shlex.quote(dst)} && chmod a-w {shlex.quote(dst)} && "
                     f"printf {shlex.quote(marker)} > {shlex.quote(dst + '.sha256-verified')}", check=True)
            break
        if rc1 in (-15, -9, 255) or p2.returncode in (-15, -9, 255):
            return False
    else:
        return False
    # Rushuna canonical -> Miu mirror
    os.makedirs(os.path.dirname(mir), exist_ok=True)
    with open(mir + ".part", "wb") as f:
        p = ssh(RUS, f"cat {shlex.quote(dst)}", stdout=f, stderr=subprocess.PIPE)
    mh = sha_local(mir + ".part") if p.returncode == 0 else None
    ok = mh == want and os.path.getsize(mir + ".part") == r["size"]
    log(f"#{n} mirror miu={mh} want={want} {'OK' if ok else 'FAIL'}")
    if not ok:
        return False
    os.replace(mir + ".part", mir)
    open(mir + ".sha256-verified", "w").write(
        f"{want}  {os.path.basename(mir)}\nrushuna_canonical={CANON}/{rel}\nmiu_mirror_disk={mh}\n"
        f"repo={r['repo']}@{r['commit']}\nverified={time.strftime('%FT%T%z')}\n")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", type=int, nargs="*", default=[n for n in M if not M[n]["gated"]])
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--source-gated", default="hf", choices=["hf", "staged"])
    a = ap.parse_args()
    for h in (TAM, RUS):
        if ssh(h, "true", capture_output=True).returncode != 0:
            sys.exit(f"cannot reach {h} with BatchMode ssh; set TAMANNA_SSH / RUSHUNA_SSH")
    q = queue.Queue(); [q.put(n) for n in a.rows]; res = {}

    def w():
        while True:
            try:
                n = q.get_nowait()
            except queue.Empty:
                return
            res[n] = one(n, a.source_gated)
    log("START rows", a.rows, "workers", a.workers, "gated source", a.source_gated)
    ts = [threading.Thread(target=w) for _ in range(a.workers)]
    [t.start() for t in ts]; [t.join() for t in ts]
    bad = [n for n in a.rows if not res.get(n)]
    log("DONE ok=", len(a.rows) - len(bad), "fail=", bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
