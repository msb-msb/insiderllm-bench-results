#!/usr/bin/env python3
"""Qwen4-35B-A3B placement / speed / MTP harness. Lock: docs/candidates/qwen4-35b-a3b-3090-3060-2026-12.md.

Usage (on the rig):
  q4bench.py tamanna bench           G5 Tamanna llama-bench arms, 3 reps rotated (G7), P1 fit step if needed
  q4bench.py tamanna mtp             G5 Tamanna server MTP arm (k search, then 3 rounds)
  q4bench.py rushuna bench           G5 Rushuna llama-bench arms incl. the R-Q4-fit search, R-Q4-c40-ram last
  q4bench.py rushuna server          G5 Rushuna 2,343-token server prompt at R-Q4-fit and R-C36-c24
  q4bench.py <rig> load <arm> [args] one load-test invocation (G11), -n 16 -r 1
Page cache (G6): no root on either rig, so "cold" = posix_fadvise(DONTNEED) on every file the arm reads (symlinks
resolved), checked with mincore; "warm" = the same eviction, then one discarded warm-up invocation. The resident
fraction of every file is recorded before each invocation. Disk guard: abort if / has < 3 GiB free.
Every invocation is sampled at 0.5 s: VRAM peak, child VmHWM / RssAnon / RssFile, system MemAvailable min and
Cached max, pswpout delta, read bytes on the disks that hold the files. Results append to results.jsonl.
"""
import ctypes, ctypes.util, json, mmap, os, secrets, shutil, subprocess, sys, threading, time, urllib.request

RIG, MODE = sys.argv[1], sys.argv[2]
CFG = {
    "tamanna": dict(
        root="/mnt/models/qwen4-2026-12-04", bin="/mnt/models/qwen4-2026-12-04/llama.cpp/build/bin",
        disks=["nvme1n1", "nvme0n1"], threads=None,
        q4="/mnt/models/qwen4-2026-12-04/model/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf",
        iq1="/mnt/models/qwen4-2026-12-04/model-iq1s/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf",
        mtp="/mnt/models/qwen4-2026-12-04/model/mtp-Qwen4-35B-A3B-Q8_0.gguf",
        c36="/mnt/models/qwen4-2026-12-04/control/Qwen3.6-35B-A3B-UD-Q4_K_M.gguf",
        base=["-ngl", "99", "-fa", "1", "-p", "512", "-n", "128", "-d", "0,4096,8192", "-r", "5"],
    ),
    "rushuna": dict(
        root="/mnt/llmdata/qwen4-2026-12-04", bin="/mnt/llmdata/qwen4-2026-12-04/llama.cpp/build/bin",
        disks=["nvme0n1", "sda"], threads=4,
        q4_nv="/mnt/llmdata/qwen4-2026-12-04/model-nv/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf",
        q4_hdd="/mnt/llmdata/qwen4-2026-12-04/model-hdd/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf",
        c36="/mnt/llmdata/parked-2026-11-19/bench-models/Qwen3.6-35B-A3B-UD-Q4_K_M.gguf",
        base=["-ngl", "99", "-fa", "1", "-p", "0", "-n", "128", "-d", "0,4096", "-r", "3", "-t", "4", "-lm", "mmap"],
    ),
}[RIG]
ROOT, BIN = CFG["root"], CFG["bin"]
OUT = os.path.join(ROOT, "run"); os.makedirs(OUT, exist_ok=True)
# Rushuna's CUDA runtime is the user-space toolkit (no system CUDA); L4 failed rc 127 without it.
LIBS = [BIN] + ([os.path.expanduser("~/cuda-12.8/lib64")] if RIG == "rushuna" else [])
ENV = dict(os.environ, LD_LIBRARY_PATH=":".join(LIBS))
RESULTS = os.path.join(OUT, "results.jsonl")
# A1: lazy mode (auto = on for tensors > 4 GiB) silently overrides -ot, so the forced-on-card arms must set -lzm off.
TABLE_OT = ["-lzm", "off", "-ot", "per_layer_token_embd=CUDA0"]  # tensor name confirmed by load test L1

if RIG == "tamanna":
    ARMS = {
        "T-C36":      (CFG["c36"], []),
        "T-Q4-ram":   (CFG["q4"], ["-lzm", "off"]),
        "T-Q4-lazy":  (CFG["q4"], ["-lzm", "on"]),
        "T-Q4-cmoe":  (CFG["q4"], ["-lzm", "off", "-ncmoe", "40"]),
        "T-IQ1-gpu":  (CFG["iq1"], TABLE_OT),
        "T-IQ1-ram":  (CFG["iq1"], ["-lzm", "off"]),
        "T-IQ1-lazy": (CFG["iq1"], ["-lzm", "on"]),
        "T-Q4-gpu":   (CFG["q4"], TABLE_OT),
        "T-Q4-lazy-cold":  (CFG["q4"], ["-lzm", "on"]),
        "T-IQ1-lazy-cold": (CFG["iq1"], ["-lzm", "on"]),
    }
    COLD = ["T-Q4-lazy-cold", "T-IQ1-lazy-cold"]
    COLD_BASE = ["-ngl", "99", "-fa", "1", "-p", "0", "-n", "128", "-d", "0", "-r", "1", "--no-warmup"]
    ORDER = ["T-C36", "T-Q4-ram", "T-Q4-lazy", "T-Q4-cmoe", "T-IQ1-gpu", "T-IQ1-ram", "T-IQ1-lazy"]
else:
    ARMS = {
        "R-C36-c40":        (CFG["c36"], ["-ncmoe", "40"]),
        "R-Q4-c40-lazyNV":  (CFG["q4_nv"], ["-ncmoe", "40", "-lzm", "on"]),
        "R-Q4-c40-lazyHDD": (CFG["q4_hdd"], ["-ncmoe", "40", "-lzm", "on"]),
        "R-Q4-fit":         (CFG["q4_nv"], ["-lzm", "on"]),   # -ncmoe N appended from the fit search
        "R-C36-c24":        (CFG["c36"], ["-ncmoe", "24"]),
        "R-Q4-c40-ram":     (CFG["q4_nv"], ["-ncmoe", "40", "-lzm", "off"]),
        "R-Q4-c40-lazyNV-cold":  (CFG["q4_nv"], ["-ncmoe", "40", "-lzm", "on"]),
        "R-Q4-c40-lazyHDD-cold": (CFG["q4_hdd"], ["-ncmoe", "40", "-lzm", "on"]),
    }
    COLD = ["R-Q4-c40-lazyNV-cold", "R-Q4-c40-lazyHDD-cold"]
    COLD_BASE = ["-ngl", "99", "-fa", "1", "-p", "0", "-n", "128", "-d", "0", "-r", "1", "-t", "4", "-lm", "mmap", "--no-warmup"]
    ORDER = ["R-C36-c40", "R-Q4-c40-lazyNV", "R-Q4-c40-lazyHDD", "R-Q4-fit", "R-C36-c24"]


def log(s):
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {s}"
    print(line, flush=True)
    with open(os.path.join(OUT, "run.log"), "a") as f:
        f.write(line + "\n")


def record(rec):
    with open(RESULTS, "a") as f:
        f.write(json.dumps(rec) + "\n")


GUARD = {"/": 3 * 1024**3}   # Mark 12-04: abort if Rushuna's / drops below 3 GB (applied on both rigs)


class DiskGuard(SystemExit):
    pass


def disk_guard():
    for path, floor in GUARD.items():
        free = shutil.disk_usage(path).free
        if free < floor:
            return f"{path} free {free / 1024**3:.2f} GiB < {floor / 1024**3:.0f} GiB"
    return None


def check_guard(where):
    g = disk_guard()
    if g:
        log(f"DISK GUARD ABORT at {where}: {g}"); record({"rig": RIG, "event": "disk_guard_abort", "where": where, "detail": g})
        raise DiskGuard(f"disk guard: {g}")


def arm_files(model, extra=()):
    """Every file an invocation reads: the model, its split siblings, any -md file. Symlinks resolved."""
    files = [model]
    if "-00001-of-" in model:
        n = int(model.split("-of-")[1].split(".")[0])
        files += [model.replace("-00001-of-", f"-{i:05d}-of-") for i in range(2, n + 1)]
    ex = list(extra)
    if "-md" in ex:
        files.append(ex[ex.index("-md") + 1])
    return [os.path.realpath(f) for f in files]


_libc = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)
_libc.mmap.restype = ctypes.c_void_p
_libc.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]
_libc.munmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
_libc.mincore.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]


def resident_frac(path):
    size = os.path.getsize(path); pg = mmap.PAGESIZE; npg = (size + pg - 1) // pg
    fd = os.open(path, os.O_RDONLY)
    try:
        addr = _libc.mmap(None, size, mmap.PROT_READ, mmap.MAP_SHARED, fd, 0)
        if addr in (None, ctypes.c_void_p(-1).value):
            return None
        try:
            vec = (ctypes.c_ubyte * npg)()
            if _libc.mincore(ctypes.c_void_p(addr), size, vec) != 0:
                return None
            return round(sum(b & 1 for b in vec) / npg, 4)
        finally:
            _libc.munmap(ctypes.c_void_p(addr), size)
    finally:
        os.close(fd)


def cache_state(files):
    return {os.path.basename(f) + "@" + os.path.dirname(f): resident_frac(f) for f in files}


def evict(files):
    os.sync()
    for f in files:
        fd = os.open(f, os.O_RDONLY)
        try:
            os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
        finally:
            os.close(fd)
    return cache_state(files)


def smi(q):
    return subprocess.run(["nvidia-smi", f"--query-gpu={q}", "--format=csv,noheader,nounits"],
                          capture_output=True, text=True).stdout.strip().split("\n")[0]


def meminfo():
    m = {}
    for l in open("/proc/meminfo"):
        k, v = l.split(":"); m[k] = int(v.split()[0]) // 1024
    return m


def pswpout():
    for l in open("/proc/vmstat"):
        k, v = l.split()
        if k == "pswpout":
            return int(v)


def disk_read_b():
    out = {}
    for l in open("/proc/diskstats"):
        f = l.split()
        if f[2] in CFG["disks"]:
            out[f[2]] = int(f[5]) * 512
    return out


def proc_status(pid):
    d = {}
    try:
        for l in open(f"/proc/{pid}/status"):
            k = l.split(":")[0]
            if k in ("VmHWM", "VmRSS", "RssAnon", "RssFile"):
                d[k] = int(l.split()[1]) // 1024
    except Exception:
        pass
    return d


class Sampler(threading.Thread):
    def __init__(self, pid=None):
        super().__init__(daemon=True)
        self.pid = pid; self.halt = threading.Event()
        self.vram = 0; self.hwm = 0; self.anon = 0; self.file = 0; self.avail_min = 10**9; self.cached_max = 0
        self.pcie = set(); self.mem_total = meminfo()["MemTotal"]; self.guard_hit = None

    def run(self):
        while not self.halt.is_set():
            if self.pid and disk_guard():
                self.guard_hit = disk_guard()
                try: os.kill(self.pid, 9)
                except Exception: pass
            try:
                o = smi("memory.used,pcie.link.gen.current,pcie.link.width.current,utilization.gpu").split(", ")
                self.vram = max(self.vram, int(o[0]))
                if int(o[3]) >= 50:
                    self.pcie.add((int(o[1]), int(o[2])))
            except Exception:
                pass
            m = meminfo(); self.avail_min = min(self.avail_min, m["MemAvailable"]); self.cached_max = max(self.cached_max, m["Cached"])
            if self.pid:
                s = proc_status(self.pid)
                self.hwm = max(self.hwm, s.get("VmHWM", 0)); self.anon = max(self.anon, s.get("RssAnon", 0)); self.file = max(self.file, s.get("RssFile", 0))
            time.sleep(0.5)

    def summary(self):
        return {"vram_peak_mib": self.vram, "proc_vmhwm_mib": self.hwm, "proc_rssanon_max_mib": self.anon,
                "proc_rssfile_max_mib": self.file, "sys_memavailable_min_mib": self.avail_min,
                "sys_ram_used_peak_mib": self.mem_total - self.avail_min, "sys_cached_max_mib": self.cached_max,
                "pcie_under_load": sorted(self.pcie)}


def wait_idle():
    for _ in range(600):
        apps = subprocess.run(["nvidia-smi", "--query-compute-apps=pid", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
        if not apps and int(smi("memory.used")) < 50:
            return int(smi("memory.used"))
        time.sleep(1)
    raise SystemExit("card not idle")


def bench(arm, model, extra, tag, base=None, cache=None, pre_state=None):
    check_guard(tag)
    idle = wait_idle()
    files = arm_files(model, extra)
    state = pre_state if pre_state is not None else cache_state(files)
    cmd = [f"{BIN}/llama-bench", "-m", model] + (base or CFG["base"]) + extra + ["-o", "json"]
    sw0, rd0 = pswpout(), disk_read_b(); t0 = time.time()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=ENV)
    s = Sampler(p.pid); s.start()
    out, err = p.communicate()
    s.halt.set(); s.join()
    rd1 = disk_read_b()
    rec = {"rig": RIG, "arm": arm, "tag": tag, "cmd": cmd, "rc": p.returncode, "elapsed_s": round(time.time() - t0, 1),
           "idle_mib_before": idle, "swap_out_mib": (pswpout() - sw0) * 4 // 1024,
           "disk_read_mib": {k: round((rd1[k] - rd0.get(k, 0)) / 1048576, 1) for k in rd1}, **s.summary(),
           "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "cache": cache, "resident_before": state}
    if s.guard_hit:
        rec["disk_guard_abort"] = s.guard_hit
    with open(os.path.join(OUT, f"raw-{tag}.json"), "w") as f:
        json.dump({"cmd": cmd, "rc": p.returncode, "stdout": out, "stderr": err[-20000:]}, f, indent=1)
    if p.returncode == 0:
        try:
            rows = json.loads(out)
            rec["rows"] = [{"test": ("pp" if r.get("n_prompt") else "tg"), "n_prompt": r.get("n_prompt"), "n_gen": r.get("n_gen"),
                            "depth": r.get("n_depth", 0), "avg_ts": r["avg_ts"], "stddev_ts": r["stddev_ts"]} for r in rows]
        except Exception as e:
            rec["parse_error"] = str(e)
    else:
        rec["oom"] = any(k in err for k in ("out of memory", "cudaMalloc", "failed to allocate", "alloc_buffer", "CUDA_ERROR_OUT_OF_MEMORY"))
        rec["stderr_tail"] = err[-800:]
    record(rec)
    if s.guard_hit:
        log(f"DISK GUARD ABORT in {tag}: {s.guard_hit}"); raise DiskGuard(s.guard_hit)
    rows = "  ".join(f"{r['test']}@d{r['depth']} {r['avg_ts']:.2f}±{r['stddev_ts']:.2f}" for r in rec.get("rows", []))
    log(f"{tag} rc={p.returncode} vram {s.vram} MiB hwm {s.hwm} MiB anon {s.anon} file {s.file} ram_used {rec['sys_ram_used_peak_mib']} "
        f"swap_out {rec['swap_out_mib']} MiB read {rec['disk_read_mib']} {rows} {'OOM' if rec.get('oom') else ''} cache={cache} res={state}")
    return rec


def warm_bench(arm, model, extra, tag):
    """G6 warm: evict, one discarded warm-up invocation (same placement, -p 0 -n 16 -d 0 -r 1), then the scored one."""
    files = arm_files(model, extra); evict(files)
    wb = ["-ngl", "99", "-fa", "1", "-p", "0", "-n", "16", "-d", "0", "-r", "1"] + (["-t", "4", "-lm", "mmap"] if RIG == "rushuna" else [])
    bench(arm + "-warmup", model, extra, tag=tag + "-warmup", base=wb, cache="warmup-discarded")
    return bench(arm, model, extra, tag=tag, cache="warm")


def cold_bench(arm, tag):
    """G6 cold: evict every file, check residency, then one --no-warmup invocation."""
    model, extra = ARMS[arm]; st = evict(arm_files(model, extra))
    return bench(arm, model, extra, tag=tag, base=COLD_BASE, cache="cold", pre_state=st)


# ---------- Tamanna bench (G5, G7, P1 fit step) ----------
def tamanna_bench():
    log(f"start tamanna bench; machine idle {wait_idle()} MiB")
    r = bench("T-Q4-gpu", *ARMS["T-Q4-gpu"], tag="T-Q4-gpu-attempt", base=["-ngl", "99", "-fa", "1", "-p", "0", "-n", "16", "-d", "8192", "-r", "1"], cache="search")
    # P1: T-Q4-ram at -ngl 99; if it fails at d=8192, step -ncmoe 2,4,6,... until it completes
    ram_extra = list(ARMS["T-Q4-ram"][1]); lazy_extra = list(ARMS["T-Q4-lazy"][1])
    probe = bench("T-Q4-ram", CFG["q4"], ram_extra, tag="T-Q4-ram-p1probe", cache="search")
    k = 0
    while probe["rc"] != 0 and k < 40:
        k += 2
        probe = bench("T-Q4-ram", CFG["q4"], ram_extra + ["-ncmoe", str(k)], tag=f"T-Q4-ram-p1-ncmoe{k}", cache="search")
    if k:
        log(f"P1 fit step: T-Q4-ram and T-Q4-lazy run at -ncmoe {k}")
        ARMS["T-Q4-ram"] = (CFG["q4"], ram_extra + ["-ncmoe", str(k)]); ARMS["T-Q4-lazy"] = (CFG["q4"], lazy_extra + ["-ncmoe", str(k)])
    record({"rig": RIG, "event": "p1_fit", "ncmoe_needed": k})
    for rep, order in enumerate([ORDER, ORDER[::-1], ORDER], start=1):
        for arm in order:
            warm_bench(arm, *ARMS[arm], tag=f"{arm}-rep{rep}")
    for rep, order in enumerate([COLD, COLD[::-1], COLD], start=1):
        for arm in order:
            cold_bench(arm, tag=f"{arm}-rep{rep}")
    log("tamanna bench done")


# ---------- Tamanna MTP server arm ----------
PORT = 8091; URL = f"http://127.0.0.1:{PORT}"
SHORT = "Write a long, detailed essay of at least 2000 words about the history of the bicycle, with many sections."
LONG_TAIL = "\n\nSummarize the text above in five bullet points."


def start_server(args, tag):
    lp = os.path.join(OUT, f"server-{tag}.log"); lf = open(lp, "w")
    p = subprocess.Popen([f"{BIN}/llama-server"] + args + ["--host", "127.0.0.1", "--port", str(PORT)], stdout=lf, stderr=subprocess.STDOUT, env=ENV)
    for _ in range(2400):
        try:
            if urllib.request.urlopen(URL + "/health", timeout=2).status == 200:
                return p, lp
        except Exception:
            pass
        if p.poll() is not None:
            return None, lp
        time.sleep(0.5)
    p.kill(); return None, lp


def stop_server(p):
    p.terminate()
    try: p.wait(30)
    except subprocess.TimeoutExpired: p.kill(); p.wait()


def chat(content, n, log_path):
    body = {"messages": [{"role": "user", "content": content}], "max_tokens": n, "temperature": 0, "seed": 42,
            "stream": True, "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    nlines = len(open(log_path, errors="replace").read().splitlines())
    t0 = time.perf_counter(); ttft = None; timings = None; text = []
    with urllib.request.urlopen(req, timeout=1800) as r:
        for raw in r:
            line = raw.decode().strip()
            if not line.startswith("data: ") or line == "data: [DONE]":
                continue
            d = json.loads(line[6:])
            ch = d.get("choices") or [{}]
            c = (ch[0].get("delta") or {}).get("content")
            if c:
                if ttft is None: ttft = time.perf_counter() - t0
                text.append(c)
            if "timings" in d: timings = d["timings"]
    time.sleep(0.5)
    acc = [l for l in open(log_path, errors="replace").read().splitlines()[nlines:] if "accept" in l.lower()]
    t = timings or {}
    return {"ttft_s": ttft, "prompt_n": t.get("prompt_n"), "cache_n": t.get("cache_n"), "pp_tps": t.get("prompt_per_second"),
            "predicted_n": t.get("predicted_n"), "tg_tps": t.get("predicted_per_second"), "draft_n": t.get("draft_n"),
            "draft_n_accepted": t.get("draft_n_accepted"), "acceptance_log": acc[-1] if acc else None, "text200": "".join(text)[:200]}


def tamanna_mtp():
    long_ctx = open(os.path.join(ROOT, "long-context.txt")).read()
    base = ["-m", CFG["q4"], "-c", "32768", "-np", "1", "-fa", "on", "--cache-ram", "0", "-lzm", "off"]
    mtp_builtin = ["--spec-type", "draft-mtp", "--spec-draft-n-max", "3"]          # MTP layer inside the main GGUF (L3)
    mtp = mtp_builtin + ["-md", CFG["mtp"]]                                         # separate Q8_0 head (L3); larger, so it sets k
    MODES = {"off": [], "builtin": mtp_builtin, "md": mtp}
    k = None
    for cand in range(0, 42, 2):
        args = base + (["-ncmoe", str(cand)] if cand else []) + mtp
        p, lp = start_server(args, f"ksearch-ncmoe{cand}")
        if p is None:
            log(f"MTP k search: -ncmoe {cand} failed to start"); continue
        try:
            chat("Say hello.", 16, lp); k = cand
        except Exception as e:
            log(f"MTP k search: -ncmoe {cand} request failed {e}")
        finally:
            stop_server(p); wait_idle()
        if k is not None:
            break
    record({"rig": RIG, "event": "mtp_k", "ncmoe": k}); log(f"MTP k = {k}")
    if k is None:
        return
    nc = ["-ncmoe", str(k)] if k else []
    rot = ["off", "builtin", "md"]
    for rnd in (1, 2, 3):
        modes = rot[rnd - 1:] + rot[:rnd - 1]   # r1 off,builtin,md  r2 builtin,md,off  r3 md,off,builtin
        for mode in modes:
            check_guard(f"mtp-r{rnd}-{mode}"); wait_idle()
            args = base + nc + MODES[mode]
            tag = f"mtp-r{rnd}-{mode}"
            st = evict(arm_files(CFG["q4"], MODES[mode])); record({"rig": RIG, "event": "evict", "tag": tag, "resident_after_evict": st})
            p, lp = start_server(args, tag)
            if p is None:
                log(f"{tag} server failed"); record({"rig": RIG, "event": "server_fail", "tag": tag}); continue
            s = Sampler(p.pid); s.start()
            try:
                chat("Say hello.", 32, lp)  # warm-up, discarded
                for kind, n in (("short", 512), ("long", 256)):
                    for role in ("prime", "measured"):
                        content = f"Request id {secrets.token_hex(4)}.\n" + (SHORT if kind == "short" else long_ctx + LONG_TAIL)
                        r = chat(content, n, lp)
                        record({"rig": RIG, "arm": "T-MTP", "mode": mode, "round": rnd, "prompt": kind, "role": role, "ncmoe": k, "cache": "warm",
                                "argv": args, "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **r})
                        log(f"{tag} {kind} {role} tg={r['tg_tps']:.2f} pp={r['pp_tps']:.1f} prompt_n={r['prompt_n']} cache_n={r['cache_n']} draft {r['draft_n_accepted']}/{r['draft_n']}")
            finally:
                s.halt.set(); s.join(); stop_server(p)
                record({"rig": RIG, "event": "mtp_server_mem", "tag": tag, **s.summary()})
    log("tamanna mtp done")


# ---------- Rushuna bench (G5, G7, P7 fit search) ----------
def rushuna_bench():
    log(f"start rushuna bench; machine idle {wait_idle()} MiB; mem {meminfo()['MemAvailable']} MiB avail")
    fit = None
    for n in range(36, 0, -2):
        r = bench("R-Q4-fit-search", ARMS["R-Q4-fit"][0], ARMS["R-Q4-fit"][1] + ["-ncmoe", str(n)], tag=f"R-Q4-fitsearch-ncmoe{n}",
                  base=["-ngl", "99", "-fa", "1", "-p", "0", "-n", "128", "-d", "4096", "-r", "1", "-t", "4", "-lm", "mmap"], cache="search")
        if r["rc"] != 0:
            break
        fit = n
    record({"rig": RIG, "event": "p7_fit", "ncmoe": fit}); log(f"P7 fit point -ncmoe {fit}")
    ARMS["R-Q4-fit"] = (ARMS["R-Q4-fit"][0], ARMS["R-Q4-fit"][1] + ["-ncmoe", str(fit)])
    for rep, order in enumerate([ORDER, ORDER[::-1], ORDER], start=1):
        for arm in order:
            warm_bench(arm, *ARMS[arm], tag=f"{arm}-rep{rep}")
    for rep, order in enumerate([COLD, COLD[::-1], COLD], start=1):
        for arm in order:
            cold_bench(arm, tag=f"{arm}-rep{rep}")
    warm_bench("R-Q4-c40-ram", *ARMS["R-Q4-c40-ram"], tag="R-Q4-c40-ram-rep1")
    log("rushuna bench done")


# ---------- Rushuna server (2,343-token prompt) ----------
def completion(prompt, n):
    body = json.dumps({"prompt": prompt, "n_predict": n, "temperature": 0, "cache_prompt": False, "stream": True}).encode()
    req = urllib.request.Request(URL + "/completion", data=body, headers={"Content-Type": "application/json"})
    final = None
    with urllib.request.urlopen(req, timeout=7200) as r:
        for raw in r:
            line = raw.decode(errors="replace").strip()
            if line.startswith("data: "):
                j = json.loads(line[6:])
                if j.get("stop"): final = j
    t = final["timings"]
    return {"prompt_n": t["prompt_n"], "prefill_tps": t["prompt_per_second"], "predicted_n": t["predicted_n"], "decode_tps": t["predicted_per_second"]}


def rushuna_server():
    fit = [json.loads(l) for l in open(RESULTS) if '"p7_fit"' in l][-1]["ncmoe"]
    prompt = open(os.path.join(ROOT, "prompt-2k.txt")).read()
    for arm, model, extra in (("R-Q4-fit", CFG["q4_nv"], ["-lzm", "on", "-ncmoe", str(fit)]), ("R-C36-c24", CFG["c36"], ["-ncmoe", "24"])):
        check_guard(f"srv-{arm}"); wait_idle()
        st = evict(arm_files(model)); record({"rig": RIG, "event": "evict", "tag": f"srv-{arm}", "resident_after_evict": st})
        args = ["-m", model, "-ngl", "99", "-fa", "on", "-c", "4096", "-t", "4", "-np", "1", "--cache-ram", "0"] + extra
        p, lp = start_server(args, f"srv-{arm}")
        if p is None:
            log(f"srv-{arm} failed"); continue
        s = Sampler(p.pid); s.start()
        try:
            completion("hi", 1)
            for rep in (1, 2, 3):
                rd0 = disk_read_b(); r = completion(prompt, 128); rd1 = disk_read_b()
                record({"rig": RIG, "arm": f"srv-{arm}", "rep": rep, "argv": args, **r, "cache": "cold-start" if rep == 1 else "warm",
                        "disk_read_mib": {k2: round((rd1[k2] - rd0.get(k2, 0)) / 1048576, 1) for k2 in rd1}})
                log(f"srv-{arm} rep{rep} prefill {r['prompt_n']} tok {r['prefill_tps']:.1f} tok/s decode {r['decode_tps']:.2f}")
        finally:
            s.halt.set(); s.join(); stop_server(p)
            record({"rig": RIG, "event": "server_mem", "arm": arm, **s.summary()})
    log("rushuna server done")


if __name__ == "__main__":
    if MODE == "load":
        arm = sys.argv[3]; model, extra = ARMS[arm]
        extra = extra + sys.argv[4:]
        b = ["-ngl", "99", "-fa", "1", "-p", "0", "-n", "16", "-r", "1"] + (["-t", "4"] if RIG == "rushuna" else [])
        st = evict(arm_files(model, extra))
        bench(arm, model, extra, tag=f"load-{arm}-{int(time.time())}", base=b, cache="cold-loadtest", pre_state=st)
    elif MODE == "cachecheck":   # eviction / residency self-test, no GPU: <rig> cachecheck <file>
        f = os.path.realpath(sys.argv[3]); print("before", resident_frac(f))
        with open(f, "rb") as fh:
            fh.read(256 * 1024**2)
        print("after reading 256 MiB", resident_frac(f)); print("after evict", evict([f]))
    elif RIG == "tamanna" and MODE == "bench": tamanna_bench()
    elif RIG == "tamanna" and MODE == "mtp": tamanna_mtp()
    elif RIG == "rushuna" and MODE == "bench": rushuna_bench()
    elif RIG == "rushuna" and MODE == "server": rushuna_server()
    else: raise SystemExit("unknown mode")
