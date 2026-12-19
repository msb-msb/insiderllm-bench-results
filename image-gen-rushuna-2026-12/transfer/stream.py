#!/usr/bin/env python3
"""Copy of the video-gen transfer script (video-gen-comfyui-2026-12/transfer/stream.py), paths switched to image-gen-2026-12
for docs/candidates/image-gen-rushuna-krea2-moss-qwenturbo-2026-12.md (2026-12-18). Original header follows.
Video-gen pre-reg (docs/candidates/video-gen-comfyui-3060-3090-2026-12.md), G4 transfer, v2 (2026-12-05).

Three hops, each run and verified on its own, each resumable, each skipped on rerun once its marker exists:

  canon        RUN ON RUSHUNA (in tmux). HF -> Rushuna canonical /mnt/llmdata/LLM_repo/image-gen-2026-12.
               Rushuna's own urllib pulls resolve/<commit>/<path> with an HTTP Range from the current .part size
               (status 206 and a Content-Range matching offset and manifest size are required; anything else stops
               the row and leaves the .part alone). No token is sent; gated rows are refused here. Row 25 comes
               from HF too (same pinned file the image-gen clip_l is; Rushuna can't read Miu's copy).
  push-staged  RUN ON MIU. Gated rows 17, 19-22: Tamanna staging (fetch_gated_ltx.sh, Mark's HF login, sha256
               checked there) -> Rushuna canonical. Rushuna can't ssh to Tamanna, so Miu pipes
               `tail -c +<offset+1>` on Tamanna into `stream.py recv` on Rushuna. Resumes the same way.
  mirror       RUN ON MIU. Rushuna canonical (only rows with a .sha256-verified marker whose sha256 equals the
               manifest) -> Miu mirror /media/minotaur/Storage_Disk_1/LLM_repo/image-gen-2026-12, resumed with
               `tail -c +<offset+1>` over ssh.

Every hop: the receiver hashes the stream as it lands (on resume the hash is seeded by re-reading the partial from
disk), fsyncs, drops the file from page cache, re-reads it from disk and hashes again. Only when stream hash,
disk hash and size all equal the manifest is <file>.part renamed to <file> (read-only) with a
<file>.sha256-verified marker. A .part is never deleted: a full-size .part that fails the hash is renamed
<file>.part.mismatch-<time> and kept, and the row stops for Mark.

Usage:  stream.py canon [--rows N ...]           (Rushuna; default = all ungated rows)
        stream.py push-staged [--rows N ...]     (Miu; default = gated rows)
        stream.py mirror [--rows N ...]          (Miu; default = all rows)
        stream.py recv --row N --offset B        (Rushuna; internal, stdin -> canonical .part)
Hosts for the Miu-side commands: TAMANNA_SSH (default tamanna), RUSHUNA_SSH (default rushuna).
Stop: kill it (SIGKILL is fine). Rerun the same command to resume.
"""
import argparse, hashlib, json, os, re, shlex, socket, subprocess, sys, time, urllib.error, urllib.request

D = os.path.dirname(os.path.abspath(__file__))
M = {r["row"]: r for r in json.load(open(os.path.join(D, "manifest.json")))}
TAM = os.environ.get("TAMANNA_SSH", "tamanna")
RUS = os.environ.get("RUSHUNA_SSH", "rushuna")
CANON = "/mnt/llmdata/LLM_repo/image-gen-2026-12"                       # Rushuna, canonical (Mark, 2026-12-04)
MIRROR = "/media/minotaur/Storage_Disk_1/LLM_repo/image-gen-2026-12"    # Miu, mirror
STAGE = "/mnt/models/image-gen-2026-12/staging"                         # Tamanna, gated downloads (Mark's run)
RUS_SCRIPT = "/mnt/llmdata/transfer/image-gen-2026-12/stream.py"        # this file's copy on Rushuna
CHUNK = 1 << 20
MAX_TRIES = 200            # transient failures per row (DNS, resets, stalls); backoff caps at 5 min, about 16 h
_log = None


class Stop(Exception):
    """Not transient: the row stops and its .part is left as it is."""


def log(*a):
    global _log
    if _log is None:
        _log = open(os.path.join(D, f"stream-{socket.gethostname()}-{time.strftime('%F')}.log"), "a", buffering=1)
    line = time.strftime("%F %T ") + " ".join(map(str, a))
    _log.write(line + "\n"); print(line, flush=True)


def sha_file(p, upto=None):
    h = hashlib.sha256(); left = upto
    with open(p, "rb") as f:
        while left is None or left > 0:
            b = f.read(1 << 24 if left is None else min(1 << 24, left))
            if not b:
                break
            h.update(b)
            if left is not None:
                left -= len(b)
    return h


def sha_disk(p):
    """sha256 read back from the disk, not from page cache."""
    with open(p, "rb") as f:
        os.fsync(f.fileno()); os.posix_fadvise(f.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
    return sha_file(p).hexdigest()


def size(p):
    try:
        return os.path.getsize(p)
    except FileNotFoundError:
        return 0


def marker_ok(path, want):
    try:
        return open(path + ".sha256-verified").read().split()[0] == want and size(path) > 0
    except (FileNotFoundError, IndexError):
        return False


class Receiver:
    """Appends to <dst>.part and keeps a running sha256 that always covers exactly the bytes in the .part."""

    def __init__(self, r, dst):
        self.r, self.dst, self.part = r, dst, dst + ".part"
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        self.h, self.hoff, self.resumed = None, -1, []

    def offset(self):
        off = size(self.part)
        if off > self.r["size"]:
            raise Stop(f".part is {off} bytes, more than the manifest {self.r['size']}")
        if off != self.hoff:                       # first attempt, or the .part changed under us: reseed from disk
            self.h, self.hoff = sha_file(self.part, off) if off else hashlib.sha256(), off
        if off:                                    # every attempt that starts past byte 0 is a resume, including
            self.resumed.append(off)               # a retry inside this process (v2 logged only reseeds)
        return off

    def take(self, chunks):
        with open(self.part, "ab") as f:
            try:
                for b in chunks:
                    f.write(b); self.h.update(b); self.hoff += len(b)
            finally:
                f.flush(); os.fsync(f.fileno())

    def finish(self, src_desc, extra=""):
        r, want = self.r, self.r["sha256"]
        stream = self.h.hexdigest(); n = size(self.part)
        disk = sha_disk(self.part)
        ok = stream == want and disk == want and n == r["size"]
        if not ok:
            keep = f"{self.part}.mismatch-{time.strftime('%Y%m%dT%H%M%S')}"
            os.rename(self.part, keep)
            raise Stop(f"HASH MISMATCH stream={stream} disk={disk} bytes={n} want={want}; kept as {keep}")
        os.rename(self.part, self.dst); os.chmod(self.dst, 0o444)
        with open(self.dst + ".sha256-verified", "w") as f:
            f.write(f"{want}  {os.path.basename(self.dst)}\nsource={src_desc}\nstream_sha256={stream}\n"
                    f"disk_sha256={disk}\nbytes={n}\nresumed_at={self.resumed}\nrepo={r['repo']}@{r['commit']}\n"
                    f"host={socket.gethostname()}\nverified={time.strftime('%FT%T%z')}\n{extra}")
            f.flush(); os.fsync(f.fileno())
        return stream, disk


def hf_chunks(r, off):
    url = f"https://huggingface.co/{r['repo']}/resolve/{r['commit']}/{r['path']}"
    req = urllib.request.Request(url, headers={"User-Agent": "stream.py/2", "Range": f"bytes={off}-"})
    try:
        resp = urllib.request.urlopen(req, timeout=60)     # redirects keep the Range header
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 404, 416):
            raise Stop(f"HTTP {e.code} for {url}")
        raise
    with resp:
        cr = (resp.headers.get("Content-Range") or "").strip()
        m = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", cr)
        if resp.status != 206 or not m or int(m[1]) != off or int(m[3]) != r["size"]:
            raise Stop(f"no usable range response: status {resp.status}, Content-Range {cr!r}, wanted from {off} "
                       f"of {r['size']}; .part left as it is")
        while True:
            b = resp.read(CHUNK)
            if not b:
                return
            yield b


def retry_loop(n, what, attempt):
    """attempt() returns True when the row is complete; raises Stop to give up; anything else is retried."""
    for t in range(1, MAX_TRIES + 1):
        try:
            if attempt():
                return True
            err = "short read"
        except Stop as e:
            log(f"#{n} {what} STOP: {e}"); return False
        except Exception as e:                       # DNS, reset, timeout, IncompleteRead, ssh exit
            err = f"{type(e).__name__}: {e}"
        wait = min(300, 10 * 2 ** min(t - 1, 5))
        log(f"#{n} {what} try {t} interrupted ({err}); retry in {wait}s")
        time.sleep(wait)
    log(f"#{n} {what} STOP: {MAX_TRIES} tries used"); return False


def canon_row(n):
    r = M[n]; rel = f"{r['repo']}/{r['path']}"; dst = f"{CANON}/{rel}"
    if r["gated"]:
        log(f"#{n} canon REFUSED: gated row, use push-staged from Miu"); return False
    if marker_ok(dst, r["sha256"]):
        log(f"#{n} canon skip (verified) {rel}"); return True
    rc = Receiver(r, dst); t0 = time.time(); start = None

    def attempt():
        nonlocal start
        off = rc.offset()
        if start is None:
            start = off
            log(f"#{n} canon start at byte {off}/{r['size']} {rel}")
        if off < r["size"]:
            rc.take(hf_chunks(r, off))
        return size(rc.part) == r["size"]

    if not retry_loop(n, "canon", attempt):
        return False
    try:
        s, d = rc.finish(f"hf:{r['repo']}@{r['commit']}")
    except Stop as e:
        log(f"#{n} canon STOP: {e}"); return False
    mib = (r["size"] - start) / max(time.time() - t0, 1) / 2 ** 20
    log(f"#{n} canon OK {mib:.1f}MiB/s resumed_at={rc.resumed} stream={s} disk={d} {rel}")
    return True


def recv_main(n, off):
    """Rushuna side of push-staged: stdin -> canonical .part, starting at off. Exit 0 complete+verified, 3 short."""
    r = M[n]; dst = f"{CANON}/{r['repo']}/{r['path']}"; rc = Receiver(r, dst)
    try:
        have = rc.offset()
        if have != off:
            raise Stop(f".part is {have} bytes, sender started at {off}")
        rc.take(iter(lambda: sys.stdin.buffer.read(CHUNK), b""))
        if size(rc.part) != r["size"]:
            log(f"#{n} recv short at {size(rc.part)}/{r['size']}"); return 3
        s, d = rc.finish(f"tamanna-staged:{STAGE}/{r['repo']}/{r['path']}",
                         "tamanna_staging_check=sha256sum -c in fetch_gated_ltx.sh\n")
    except Stop as e:
        log(f"#{n} recv STOP: {e}"); return 4
    log(f"#{n} recv OK resumed_at={rc.resumed} stream={s} disk={d}")
    return 0


def ssh(host, cmd, **kw):
    return subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ServerAliveInterval=30", host, cmd], **kw)


def remote_state(path, want):
    """(marker_ok, part_size) of a file on Rushuna."""
    q = shlex.quote(path)
    p = ssh(RUS, f"head -1 {q}.sha256-verified 2>/dev/null | cut -d' ' -f1; stat -c %s {q}.part 2>/dev/null || echo 0",
            capture_output=True, text=True, check=True)
    lines = p.stdout.split("\n")
    return lines[0].strip() == want, int(lines[1].strip() or 0)


def push_row(n):
    r = M[n]; rel = f"{r['repo']}/{r['path']}"; dst = f"{CANON}/{rel}"; src = f"{STAGE}/{rel}"
    if not r["gated"]:
        log(f"#{n} push REFUSED: ungated row, use canon on Rushuna"); return False
    if remote_state(dst, r["sha256"])[0]:
        log(f"#{n} push skip (Rushuna verified) {rel}"); return True

    def attempt():
        done, off = remote_state(dst, r["sha256"])
        if done:
            return True
        log(f"#{n} push from byte {off}/{r['size']} {rel}")
        p1 = subprocess.Popen(["ssh", "-o", "BatchMode=yes", "-o", "ServerAliveInterval=30", TAM,
                               f"tail -c +{off + 1} {shlex.quote(src)}"], stdout=subprocess.PIPE)
        p2 = ssh(RUS, f"python3 -I {RUS_SCRIPT} recv --row {n} --offset {off}", stdin=p1.stdout)
        p1.stdout.close(); p1.wait()
        if p2.returncode == 4:
            raise Stop("Rushuna recv stopped; see its log")
        return p2.returncode == 0

    ok = retry_loop(n, "push", attempt)
    log(f"#{n} push {'OK' if ok else 'FAIL'} {rel}")
    return ok


def mirror_row(n):
    r = M[n]; rel = f"{r['repo']}/{r['path']}"; src = f"{CANON}/{rel}"; dst = os.path.join(MIRROR, rel)
    if marker_ok(dst, r["sha256"]):
        log(f"#{n} mirror skip (verified) {rel}"); return True
    if not remote_state(src, r["sha256"])[0]:
        log(f"#{n} mirror WAIT: no verified canonical copy on Rushuna yet {rel}"); return False
    rc = Receiver(r, dst)

    def attempt():
        off = rc.offset()
        if off < r["size"]:
            p = subprocess.Popen(["ssh", "-o", "BatchMode=yes", "-o", "ServerAliveInterval=30", RUS,
                                  f"tail -c +{off + 1} {shlex.quote(src)}"], stdout=subprocess.PIPE)
            try:
                rc.take(iter(lambda: p.stdout.read(CHUNK), b""))
            finally:
                p.stdout.close(); p.wait()
        return size(rc.part) == r["size"]

    if not retry_loop(n, "mirror", attempt):
        return False
    try:
        s, d = rc.finish(f"rushuna-canonical:{src}")
    except Stop as e:
        log(f"#{n} mirror STOP: {e}"); return False
    log(f"#{n} mirror OK resumed_at={rc.resumed} stream={s} disk={d} {rel}")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["canon", "push-staged", "mirror", "recv"])
    ap.add_argument("--rows", type=int, nargs="*")
    ap.add_argument("--row", type=int)
    ap.add_argument("--offset", type=int)
    a = ap.parse_args()
    if a.cmd == "recv":
        sys.exit(recv_main(a.row, a.offset))
    if a.cmd == "canon" and not os.path.isdir(os.path.dirname(CANON)):
        sys.exit(f"{os.path.dirname(CANON)} not here: canon runs on Rushuna")
    if a.cmd in ("push-staged", "mirror"):
        for h in ([TAM, RUS] if a.cmd == "push-staged" else [RUS]):
            if ssh(h, "true", capture_output=True).returncode != 0:
                sys.exit(f"cannot reach {h} with BatchMode ssh; set TAMANNA_SSH / RUSHUNA_SSH")
    default = {"canon": [n for n in M if not M[n]["gated"]], "push-staged": [n for n in M if M[n]["gated"]],
               "mirror": list(M)}[a.cmd]
    rows = a.rows if a.rows else default
    fn = {"canon": canon_row, "push-staged": push_row, "mirror": mirror_row}[a.cmd]
    log(f"START {a.cmd} rows {rows}")
    bad = [n for n in rows if not fn(n)]
    log(f"DONE {a.cmd} ok={len(rows) - len(bad)} fail={bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
