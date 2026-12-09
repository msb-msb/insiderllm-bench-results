#!/usr/bin/env python3
"""Scored run for the locked low-end Qwen 4 pre-reg (lock 228d474e, docs/candidates/qwen4-35b-a3b-lowend-2026-12.md).

Runs on the rig (Miu, luvia or uncho) and writes only there. Status: cat <out>/STATUS. Re-running resumes: an
invocation already in results.jsonl is not repeated. Each "pair" is G6's evict -> discarded warm-up -> scored invocation.
Before every pair the rig's gates are checked; while one is unmet, STATUS says WAIT and nothing runs.
"""
import ctypes, ctypes.util, fcntl, hashlib, json, mmap, os, re, subprocess, sys, threading, time
H = os.uname().nodename.lower(); HOME = os.path.expanduser("~"); MIU = H == "miu"
R = {"miu": f"{HOME}/qwen4-lowend-2026-12", "luvia": f"{HOME}/bench", "uncho": f"{HOME}/bench"}[H]
OUT = f"{R}/scored" if MIU else f"{R}/qwen4-lowend-scored"
MODELS = f"{HOME}/bench-models/qwen4-lowend-2026-12" if MIU else f"{R}/qwen4-lowend"
BIN = (f"{R}/llama.cpp" if MIU else f"{R}/llama.cpp-1579b025") + "/build/bin/llama-bench"
BIN_SHA = "baa558a456613367f4f4142b6f63fd23de7f471eab81d60758b7bfdf8a5d650d" if MIU else "bd41c2021895232d02c36a8cfc56eeea6fb22e3da172d37d0cb8a113dd711596"
SUMS = f"{MODELS}/SHA256SUMS.repo" if MIU else f"{MODELS}/SHA256SUMS.staged"
C36, Q4, IQ1 = (f"{MODELS}/{f}" for f in ("Qwen3.6-35B-A3B-UD-Q4_K_M.gguf", "Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf", "Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf"))
COMMON = ["-ngl", "99", "-fa", "1", "-t", "6", "-lm", "mmap", "-v"] if MIU else ["-t", "8", "-lm", "mmap", "--repack", "0", "-v"]
SCORED = ["-p", "512", "-n", "128", "-d", "0,4096" if MIU else "0", "-r", "3"]
WARM = ["-p", "0", "-n", "32", "-r", "1"]
ANON_CAP = {"luvia": 6144, "uncho": 3072}.get(H); TIMEBOX = 3600
LZ, RAM = ["-lzm", "on"], ["-lzm", "off"]
# arm: (model, extra, RAM gate GiB, lazy line expected)
ARMS = {"miu": {"M-C36-c40": (C36, ["-ncmoe", "40"], 26, None), "M-C36-c38": (C36, ["-ncmoe", "38"], 26, None),
                "M-Q4-c40-lazy": (Q4, ["-ncmoe", "40"] + LZ, 26, True), "M-Q4-c40-ram": (Q4, ["-ncmoe", "40"] + RAM, 38, False),
                "M-IQ1-c40-lazy": (IQ1, ["-ncmoe", "40"] + LZ, 14, True), "M-IQ1-c40-ram": (IQ1, ["-ncmoe", "40"] + RAM, 24, False)},
        "luvia": {"L-IQ1-lazy": (IQ1, LZ, 0, True), "L-IQ1-ram": (IQ1, RAM, 0, False), "L-Q4-lazy": (Q4, LZ, 0, True), "L-C36": (C36, [], 0, None)},
        "uncho": {"U-IQ1-lazy": (IQ1, LZ, 0, True), "U-C36": (C36, [], 0, None)}}[H]
os.makedirs(f"{OUT}/raw", exist_ok=True)
_one = open(f"{OUT}/.running", "w"); fcntl.flock(_one, fcntl.LOCK_EX | fcntl.LOCK_NB)   # one driver per rig
PAIRLOCK = open(f"{R}/invocation.lock", "w")   # held for a whole pair; the luvia stager takes it on Miu (G7 step 4)
RES = f"{OUT}/results.jsonl"; DONE = {}
if os.path.exists(RES):
    for l in open(RES):
        r = json.loads(l); DONE[r["tag"]] = r
_wait = None


def log(s):
    s = f"{time.strftime('%F %T %Z')} {s}"; print(s, flush=True)
    with open(f"{OUT}/STATUS", "a") as f: f.write(s + "\n")


def sh(*a): return subprocess.run(a, capture_output=True, text=True).stdout


def kv(p):
    d = {}
    for l in open(p):
        a = l.replace(":", "").split()
        if len(a) > 1 and a[1].isdigit(): d[a[0]] = int(a[1])
    return d


def disk(): return next(int(l.split()[5]) * 512 for l in open("/proc/diskstats") if l.split()[2] == "nvme0n1")
def free_gib(): s = os.statvfs("/"); return s.f_bavail * s.f_frsize / 2**30
def swapped(): m = kv("/proc/meminfo"); return (m["SwapTotal"] - m["SwapFree"]) // 1024
def vram():
    try: return int(sh("nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits").split()[0])
    except Exception: return None


def gates():
    bad = []
    act = sh("systemctl", "is-active", "apt-daily.timer", "apt-daily-upgrade.timer").split()
    if "active" in act: bad.append("apt timers active")
    if MIU:
        names = set(sh("ps", "-eo", "comm=").split("\n"))
        bad += [f"close {n}" for n in sorted({m for m in names if re.match(r"brave|firefox|librewolf|thunderbird|orca-slicer|chrom(e|ium)(-browser)?$", m)})]
        gpu = {l.split()[-1] for l in sh("nvidia-smi", "pmon", "-c", "1").splitlines() if l.strip() and not l.startswith("#")} - {"-", "Xorg"}
        bad += [f"close GPU client {g}" for g in sorted(gpu)]
    else:
        if kv("/proc/meminfo")["SwapTotal"]: bad.append("swap on")
        if sh("systemctl", "is-active", "ollama").strip() == "active": bad.append("ollama active")
    return bad


def wait_gates(extra=lambda: []):
    global _wait
    while True:
        bad = gates() + extra()
        if not bad: break
        if bad != _wait: log("WAIT " + "; ".join(bad)); _wait = bad
        time.sleep(20)
    if _wait: log("gates clear"); _wait = None


def swap_clear(): return [f"Miu swap {swapped()} MiB, needs swapoff/swapon"] if swapped() > 0 else []


_c = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)
_c.mmap.restype = ctypes.c_void_p; _c.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]
_c.munmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t]; _c.mincore.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]


def files(model): return [os.path.realpath(f) for f in dict.fromkeys([model, model.replace("00001-of", "00002-of")])]


def resident(model):
    d = {}
    for p in files(model):
        n = os.path.getsize(p); npg = (n + mmap.PAGESIZE - 1) // mmap.PAGESIZE; fd = os.open(p, os.O_RDONLY)
        a = _c.mmap(None, n, mmap.PROT_READ, mmap.MAP_SHARED, fd, 0); v = (ctypes.c_ubyte * npg)()
        _c.mincore(a, n, v); _c.munmap(a, n); os.close(fd)
        d[os.path.basename(p)] = round(sum(b & 1 for b in bytes(v)) / npg, 4)
    return d


def evict(model):
    os.sync()
    for p in files(model):
        fd = os.open(p, os.O_RDONLY); os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED); os.close(fd)


def invoke(tag, arm, model, flags, lazy_exp, kind):
    r = {"rig": H, "tag": tag, "arm": arm, "kind": kind, "ts": time.strftime("%FT%T%z"), "resident_before": resident(model)}
    m0, sw0, rd0 = kv("/proc/meminfo"), kv("/proc/vmstat")["pswpout"], disk()
    idle = vram() if MIU else None
    cmd = [BIN, "-m", model] + (COMMON[2:] if "-ngl" in flags else COMMON) + flags + ["-o", "json"]; t0 = time.time(); why = None
    if free_gib() < 3: log("ABORT disk guard"); sys.exit(4)
    with open(f"{OUT}/raw/{tag}.stdout", "w") as so, open(f"{OUT}/raw/{tag}.stderr", "w") as se:
        p = subprocess.Popen(cmd, stdout=so, stderr=se, preexec_fn=lambda: open("/proc/self/oom_score_adj", "w").write("1000"))
        pk = {"VmHWM": 0, "RssAnon": 0, "RssFile": 0}; amin, cmax, vmax, guard = 10**9, 0, idle or 0, False
        while p.poll() is None:
            try:
                s = kv(f"/proc/{p.pid}/status")
                for k in pk: pk[k] = max(pk[k], s.get(k, 0) // 1024)
            except Exception: pass
            m = kv("/proc/meminfo"); amin = min(amin, m["MemAvailable"] // 1024); cmax = max(cmax, m["Cached"] // 1024)
            if MIU: vmax = max(vmax, vram() or 0)
            sw = (kv("/proc/vmstat")["pswpout"] - sw0) * 4 // 1024
            if not MIU and pk["RssAnon"] > ANON_CAP: why = f"watchdog RssAnon {pk['RssAnon']} MiB"
            elif not MIU and sw > 256: why = f"watchdog swap-out {sw} MiB"
            elif time.time() - t0 > TIMEBOX: why = "timeout"
            guard = free_gib() < 3
            if why or guard: p.kill(); p.wait(); break
            time.sleep(0.5)
    err = open(f"{OUT}/raw/{tag}.stderr", errors="replace").read(); out = open(f"{OUT}/raw/{tag}.stdout").read()
    lazy = sum("per_layer_token_embd.weight" in l and "lazy read enabled" in l for l in err.splitlines()); m1 = kv("/proc/meminfo")
    r.update(cmd=cmd, rc="watchdog" if why and "watchdog" in why else why or p.returncode, why=why, elapsed_s=round(time.time() - t0, 1), **pk,
             memavail_before_mib=m0["MemAvailable"] // 1024, memavail_min_mib=amin, cached_max_mib=cmax,
             swap_before_mib=(m0["SwapTotal"] - m0["SwapFree"]) // 1024, swap_after_mib=(m1["SwapTotal"] - m1["SwapFree"]) // 1024,
             swap_out_mib=(kv("/proc/vmstat")["pswpout"] - sw0) * 4 // 1024, nvme_read_mib=(disk() - rd0) // 2**20,
             vram_idle_mib=idle, vram_peak_mib=vmax if MIU else None, lazy_lines=lazy,
             lazy_ok=None if lazy_exp is None or p.returncode != 0 else bool(lazy) == lazy_exp)
    try: r["rows"] = [{"pp": x["n_prompt"], "tg": x["n_gen"], "d": x["n_depth"], "avg_ts": x["avg_ts"], "samples_ts": x["samples_ts"]} for x in json.loads(out)]
    except Exception: r["rows"] = []
    if p.returncode != 0: r["oom"] = bool(re.search(r"out of memory|failed to allocate|CUDA_ERROR_OUT_OF_MEMORY|unable to allocate", err)); r["stderr_tail"] = err[-1500:]
    if guard: log(f"ABORT disk guard in {tag}"); sys.exit(4)
    return r


def save(r):
    with open(RES, "a") as f: f.write(json.dumps(r) + "\n"); f.flush(); os.fsync(f.fileno())
    DONE[r["tag"]] = r
    v = " ".join(f"{'pp' if x['pp'] else 'tg'}@{x['d']}={x['avg_ts']:.2f}" for x in r.get("rows", []))
    log(f"{r['tag']} rc={r.get('rc')} {r.get('elapsed_s')}s {v} {r.get('void') or ''}")


def pair(tag, arm, spec=None, pre=lambda: []):
    """One warm-up + one scored invocation. Returns the scored record."""
    if tag in DONE: return DONE[tag]
    model, extra, gate, lz = spec or ARMS[arm]
    wait_gates(pre); fcntl.flock(PAIRLOCK, fcntl.LOCK_EX)
    try:
        evict(model); time.sleep(2)
        avail = kv("/proc/meminfo")["MemAvailable"] / 2**20
        if avail < gate:
            r = {"rig": H, "tag": tag, "arm": arm, "kind": "gate", "rc": "not run (RAM gate)", "memavail_gib": round(avail, 1), "ts": time.strftime("%FT%T%z")}
            save(r); return r
        log(f"{tag} begin")
        w = invoke(tag + "-warmup", arm, model, WARM + extra, lz, "warmup")
        with open(f"{OUT}/warmups.jsonl", "a") as f: f.write(json.dumps(w) + "\n")
        r = invoke(tag, arm, model, SCORED + extra, lz, "scored"); r["warmup_rc"] = w["rc"]; r["warmup_swap_out_mib"] = w["swap_out_mib"]
        if r["lazy_ok"] is False: r["void"] = "VOID lazy line (rule 2)"
        if MIU and max(r["swap_out_mib"], w["swap_out_mib"]) > 1024: r["void"] = f"VOID swap-out {w['swap_out_mib']}/{r['swap_out_mib']} MiB"
        save(r); return r
    finally:
        fcntl.flock(PAIRLOCK, fcntl.LOCK_UN); time.sleep(10)


def rot(arms, specs=None):
    for i, order in enumerate((arms, arms[::-1], arms), 1):
        for a in order: pair(f"{a}-{i}", a, (specs or {}).get(a))


def verify(only=None):
    h = sh("sha256sum", BIN).split()[0]
    if h != BIN_SHA: log(f"ABORT llama-bench sha256 {h[:12]}"); sys.exit(5)
    for l in open(SUMS):
        want, name = l.split(); name = name.lstrip("*")
        if only and name not in only: continue
        if not os.path.exists(f"{MODELS}/{name}"): log(f"hash skip (absent): {name}"); continue
        got = sh("sha256sum", f"{MODELS}/{name}").split()[0]
        if got != want: log(f"ABORT sha256 mismatch {name}"); sys.exit(5)
    log("llama-bench and model files match their sha256")


def miu():
    rot(["M-C36-c40", "M-C36-c38"])
    q = ["M-Q4-c40-lazy", "M-Q4-c40-ram"]; first = pair("M-Q4-c40-lazy-1", "M-Q4-c40-lazy")
    if first["rc"] not in (0, "not run (RAM gate)"):            # G5 fallback: step -ngl down from 40 by 2
        n = None
        for k in range(40, -1, -2):
            tag = f"M-Q4-ngl-search-{k}"; e = ["-ncmoe", "40", "-ngl", str(k)] + LZ
            r = DONE.get(tag) or pair(tag, "M-Q4-ngl", (Q4, e, 26, True))
            if r["rc"] == 0: n = str(k); break
        log(f"M-Q4 fallback -ngl {n}")
        if n: rot(["M-Q4-ngl", "M-Q4-ngl-ram"], {"M-Q4-ngl": (Q4, ["-ncmoe", "40", "-ngl", n] + LZ, 26, True), "M-Q4-ngl-ram": (Q4, ["-ncmoe", "40", "-ngl", n] + RAM, 38, False)})
    else: rot(q)
    rot(["M-IQ1-c40-lazy", "M-IQ1-c40-ram"])
    best = None                                                 # G5 M-IQ1-fit: 38, 36, ... until a failure
    for k in range(38, -1, -2):
        tag = f"M-IQ1-fit-search-{k}"
        if tag not in DONE:
            wait_gates(); fcntl.flock(PAIRLOCK, fcntl.LOCK_EX); log(tag + " begin")
            try: r = invoke(tag, "M-IQ1-fit", IQ1, ["-p", "512", "-n", "128", "-d", "0,4096", "-r", "1", "-ncmoe", str(k)] + LZ, True, "fit-search"); save(r)
            finally: fcntl.flock(PAIRLOCK, fcntl.LOCK_UN); time.sleep(10)
        if DONE[tag]["rc"] != 0: break
        best = k
    log(f"M-IQ1-fit N = {best}")
    if best is not None:
        for i in (1, 2, 3): pair(f"M-IQ1-fit-{i}", "M-IQ1-fit", (IQ1, ["-ncmoe", str(best)] + LZ, 14, True))
    for tag, r in list(DONE.items()):                           # Miu swap gate: void once -> rerun once after a swap clear
        if str(r.get("void", "")).startswith("VOID swap") and not tag.endswith("-rerun"):
            c = r["cmd"]; extra = c[c.index("-r") + 2:-2]
            gate, lz = ARMS.get(r["arm"], (0, 0, 14, True))[2:]
            x = pair(tag + "-rerun", r["arm"], (c[2], extra, gate, lz), pre=swap_clear)
            if str(x.get("void", "")).startswith("VOID swap"): log(f"{tag}: not scored (swap)")


def luvia():
    rot(["L-IQ1-lazy", "L-IQ1-ram"])
    for i in (1, 2, 3): pair(f"L-Q4-lazy-{i}", "L-Q4-lazy")
    if not os.path.exists(f"{OUT}/CONTROL_STAGED"):             # G7 steps 3-4 are done from Miu by stage-luvia.sh
        open(f"{OUT}/NEED_CONTROL", "w").close(); log("WAIT-STAGE: IQ1_S and Q4 arms done; waiting for the Miu stager (G7 steps 3-4)")
        while not os.path.exists(f"{OUT}/CONTROL_STAGED"): time.sleep(60)
    if "L-C36-loadtest" not in DONE:
        wait_gates(); evict(C36); log("L-C36 load test begin (G7 step 5)")
        save(invoke("L-C36-loadtest", "L-C36", C36, ["-p", "0", "-n", "16", "-d", "0", "-r", "1"], None, "loadtest"))
    if DONE["L-C36-loadtest"]["rc"] != 0: log("STOPPED: L-C36 load test failed, needs a dated amendment (G7 step 5)"); sys.exit(6)
    for i in (1, 2, 3): pair(f"L-C36-{i}", "L-C36")


def uncho(): rot(["U-IQ1-lazy", "U-C36"])


if os.path.exists(f"{OUT}/FINISHED"): sys.exit(0)
log(f"START {H} kernel {os.uname().release} harness {hashlib.sha256(open(__file__, 'rb').read()).hexdigest()[:16]}" + (f" resuming, {len(DONE)} done" if DONE else ""))
wait_gates(swap_clear if MIU and not DONE else (lambda: []))
if not DONE: verify()
globals()[H]()
open(f"{OUT}/FINISHED", "w").close(); log("DONE")
