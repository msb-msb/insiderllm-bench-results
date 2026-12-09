#!/usr/bin/env python3
"""G11 item 5 load tests on luvia / uncho (CPU build 1579b025), pre-lock, not scored. Runs on the rig.

-p 0 -n 16 -d 0 -r 1 -t 8 -lm mmap -v. Files evicted (posix_fadvise DONTNEED) first. Sampled every 0.1 s.
Safety: the child gets oom_score_adj 1000 and is killed if RssAnon passes ANON_CAP, swap-out in the invocation passes
256 MiB, or it runs 20 min. (Default weight repacking copies Q4_K tensors to anonymous memory on AVX2.)
An arm killed that way is rerun as "<arm>+norepack" with --repack 0. IQ1_S is also tried with --repack 0.
"""
import json, os, re, subprocess, threading, time
H = os.uname().nodename
M = os.path.expanduser("~/bench/qwen4-lowend"); BIN = os.path.expanduser("~/bench/llama.cpp-1579b025/build/bin/llama-bench")
OUT = os.path.expanduser("~/bench/qwen4-lowend-loadtest"); os.makedirs(OUT, exist_ok=True)
C36, Q4, IQ1 = (f"{M}/{f}" for f in ("Qwen3.6-35B-A3B-UD-Q4_K_M.gguf", "Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf", "Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf"))
ANON_CAP = int(os.environ.get("ANON_CAP", {"luvia": 6144, "uncho": 3072}[H]))  # 12-09 rerun of L-Q4-lazy: 9216
ARMS = {"luvia": [("L-IQ1-lazy", IQ1, ["-lzm", "on"], True), ("L-IQ1-ram", IQ1, ["-lzm", "off"], False), ("L-Q4-lazy", Q4, ["-lzm", "on"], True)],
        "uncho": [("U-IQ1-lazy", IQ1, ["-lzm", "on"], True), ("U-C36", C36, [], None)]}[H]
BASE = ["-p", "0", "-n", "16", "-d", "0", "-r", "1", "-t", "8", "-lm", "mmap", "-v", "-o", "json"]


def kv(path, sep=None):
    d = {}
    for l in open(path):
        a = l.replace(":", "").split()
        if len(a) >= 2 and a[1].isdigit(): d[a[0]] = int(a[1])
    return d


def rd():
    return next(int(l.split()[5]) * 512 for l in open("/proc/diskstats") if l.split()[2] == "nvme0n1")


def log(s):
    s = time.strftime("%Y-%m-%dT%H:%M:%S%z ") + s; print(s, flush=True); open(f"{OUT}/run.log", "a").write(s + "\n")


def run(arm, model, extra, lazy_exp):
    os.sync()
    for f in {model, model.replace("00001-of", "00002-of")}:
        fd = os.open(f, os.O_RDONLY); os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED); os.close(fd)
    m0, sw0, rd0, t0 = kv("/proc/meminfo"), kv("/proc/vmstat")["pswpout"], rd(), time.time()
    cmd = [BIN, "-m", model] + BASE + extra
    p = subprocess.Popen(cmd, stdout=open(f"{OUT}/{arm}.stdout", "w"), stderr=open(f"{OUT}/{arm}.stderr", "w"),
                         preexec_fn=lambda: open("/proc/self/oom_score_adj", "w").write("1000"))
    pk = {"VmHWM": 0, "RssAnon": 0, "RssFile": 0}; amin = 10**9; why = None
    while p.poll() is None:
        try:
            s = kv(f"/proc/{p.pid}/status")
            for k in pk: pk[k] = max(pk[k], s.get(k, 0) // 1024)
        except Exception: pass
        amin = min(amin, kv("/proc/meminfo")["MemAvailable"] // 1024)
        sw = (kv("/proc/vmstat")["pswpout"] - sw0) * 4 // 1024
        why = (f"RssAnon {pk['RssAnon']} MiB > cap {ANON_CAP}" if pk["RssAnon"] > ANON_CAP else f"swap-out {sw} MiB" if sw > int(os.environ.get("SWAP_CAP", 256))
               else "timeout 20 min" if time.time() - t0 > 1200 else None)
        if why: p.kill(); p.wait(); break
        time.sleep(0.1)
    err = open(f"{OUT}/{arm}.stderr", errors="replace").read(); out = open(f"{OUT}/{arm}.stdout").read()
    lazy = [l.strip() for l in err.splitlines() if "lazy read enabled" in l]
    bufs = {}
    for n, v in re.findall(r"(\w+) model buffer size =\s*([\d.]+) MiB", err): bufs[n] = round(bufs.get(n, 0) + float(v), 1)
    m1 = kv("/proc/meminfo")
    r = {"rig": H, "arm": arm, "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "cmd": cmd, "rc": p.returncode, "killed": why, "elapsed_s": round(time.time() - t0, 1),
         **pk, "memavail_before_mib": m0["MemAvailable"] // 1024, "memavail_min_mib": amin, "swap_out_mib": (kv("/proc/vmstat")["pswpout"] - sw0) * 4 // 1024,
         "swap_used_before_kib": m0["SwapTotal"] - m0["SwapFree"], "swap_used_after_kib": m1["SwapTotal"] - m1["SwapFree"],
         "nvme_read_mib": (rd() - rd0) // 2**20, "lazy_lines": lazy, "model_buffers_mib": bufs,
         "lazy_check": None if lazy_exp is None or (why and not lazy) else "pass" if bool(lazy) == lazy_exp else "FAIL"}
    if p.returncode == 0: r["tg16"] = round(json.loads(out)[0]["avg_ts"], 2)
    elif not why: r["stderr_tail"] = err[-1500:]
    open(f"{OUT}/results.jsonl", "a").write(json.dumps(r) + "\n")
    log(f"{arm} rc={p.returncode} killed={why} {r['elapsed_s']}s hwm {pk['VmHWM']} anon {pk['RssAnon']} file {pk['RssFile']} MiB MemAvail {r['memavail_before_mib']}->min {amin} "
        f"swap_out {r['swap_out_mib']} read {r['nvme_read_mib']} MiB lazy {len(lazy)} {r['lazy_check']} bufs {bufs} tg16 {r.get('tg16')}")
    time.sleep(3)
    return why


log(f"START {H} {os.uname().release}")
import sys
if len(sys.argv) > 1: ARMS = [(a + "+cap9g", *r) for a, *r in ARMS if a in sys.argv[1:]]
for arm, model, extra, lz in ARMS:
    why = run(arm, model, extra, lz)
    if why or model == IQ1: run(arm + "+norepack", model, extra + ["--repack", "0"], lz)
log("DONE")
