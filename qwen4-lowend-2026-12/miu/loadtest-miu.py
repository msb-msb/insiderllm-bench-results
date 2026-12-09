#!/usr/bin/env python3
"""G11 item 5 load tests on Miu (GTX 1650), pre-lock. Pre-reg: docs/candidates/qwen4-35b-a3b-lowend-2026-12.md (DRAFT).

One invocation per load arm at the G5 Miu placement, -p 0 -n 16 -r 1 (G11), on the pinned build (1579b025, sm_75).
Not scored; nothing here moves a band. The desktop stays up (G3): idle VRAM and MemAvailable are recorded before
every invocation, not required to be zero. Files are evicted (posix_fadvise DONTNEED) before each invocation, as G6.
RAM gates (G5) apply to load tests too, so a -ram arm that misses its gate is logged "not run (RAM gate)".
Sampled at 0.5 s: VRAM peak, child VmHWM / RssAnon / RssFile, MemAvailable min, Cached max, pswpout delta,
nvme0n1 read bytes. The lazy line is checked in stderr (-v so the loader log reaches stderr).

Usage: loadtest-miu.py [arm ...]   (default: all, in the G7 order)
"""
import ctypes, ctypes.util, json, mmap, os, subprocess, sys, threading, time

M = os.path.expanduser("~/bench-models/qwen4-lowend-2026-12")
BIN = os.path.expanduser("~/qwen4-lowend-2026-12/llama.cpp/build/bin")
OUT = os.path.expanduser("~/qwen4-lowend-2026-12/loadtest"); os.makedirs(OUT, exist_ok=True)
REC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "loadtest")
os.makedirs(REC, exist_ok=True)
C36 = f"{M}/Qwen3.6-35B-A3B-UD-Q4_K_M.gguf"
Q4 = f"{M}/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf"
IQ1 = f"{M}/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf"
LAZY = "lazy read enabled"
BASE = ["-ngl", "99", "-fa", "1", "-p", "0", "-n", "16", "-d", "0", "-r", "1", "-t", "6", "-lm", "mmap"]
# arm: (model, extra, RAM gate GiB, lazy line expected: True / False / None = not checked)
ARMS = {
    "M-C36-c40":      (C36, ["-ncmoe", "40"], 26, None),
    "M-C36-c38":      (C36, ["-ncmoe", "38"], 26, None),
    "M-Q4-c40-lazy":  (Q4,  ["-ncmoe", "40", "-lzm", "on"], 26, True),
    "M-Q4-c40-ram":   (Q4,  ["-ncmoe", "40", "-lzm", "off"], 38, False),
    "M-IQ1-c40-lazy": (IQ1, ["-ncmoe", "40", "-lzm", "on"], 14, True),
    "M-IQ1-c40-ram":  (IQ1, ["-ncmoe", "40", "-lzm", "off"], 24, False),
}
DISK = "nvme0n1"


def files_of(model):
    fs = [model]
    if "-00001-of-00002" in model:
        fs.append(model.replace("-00001-of-00002", "-00002-of-00002"))
    return [os.path.realpath(f) for f in fs]


_libc = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)
_libc.mmap.restype = ctypes.c_void_p
_libc.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]
_libc.munmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
_libc.mincore.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]


def resident_frac(path):
    size = os.path.getsize(path); npg = (size + mmap.PAGESIZE - 1) // mmap.PAGESIZE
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


def evict(fs):
    os.sync()
    for f in fs:
        fd = os.open(f, os.O_RDONLY)
        try:
            os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
        finally:
            os.close(fd)
    return {os.path.basename(f): resident_frac(f) for f in fs}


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


def disk_read():
    for l in open("/proc/diskstats"):
        f = l.split()
        if f[2] == DISK:
            return int(f[5]) * 512


def free_gib():
    s = os.statvfs("/"); return s.f_bavail * s.f_frsize / 2**30


class Sampler(threading.Thread):
    def __init__(self, pid):
        super().__init__(daemon=True)
        self.pid = pid; self.halt = threading.Event(); self.vram = 0; self.hwm = self.anon = self.file = 0
        self.avail_min = 10**9; self.cached_max = 0; self.guard = None

    def run(self):
        while not self.halt.is_set():
            if free_gib() < 3:
                self.guard = round(free_gib(), 2)
                try: os.kill(self.pid, 9)
                except Exception: pass
            try: self.vram = max(self.vram, int(smi("memory.used")))
            except Exception: pass
            m = meminfo(); self.avail_min = min(self.avail_min, m["MemAvailable"]); self.cached_max = max(self.cached_max, m["Cached"])
            try:
                for l in open(f"/proc/{self.pid}/status"):
                    k = l.split(":")[0]
                    v = int(l.split()[1]) // 1024 if k in ("VmHWM", "RssAnon", "RssFile") else None
                    if k == "VmHWM": self.hwm = max(self.hwm, v)
                    elif k == "RssAnon": self.anon = max(self.anon, v)
                    elif k == "RssFile": self.file = max(self.file, v)
            except Exception: pass
            time.sleep(0.5)


def gpu_clients():
    return subprocess.run(["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory", "--format=csv,noheader"],
                          capture_output=True, text=True).stdout.strip()


def log(s):
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {s}"
    print(line, flush=True)
    with open(os.path.join(REC, "run.log"), "a") as f:
        f.write(line + "\n")


def run(arm):
    model, extra, gate, lazy_exp = ARMS[arm]
    fs = files_of(model)
    res = evict(fs); time.sleep(2)
    m0 = meminfo(); idle = int(smi("memory.used"))
    rec = {"arm": arm, "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "mem_available_gib_before": round(m0["MemAvailable"] / 1024, 2),
           "ram_gate_gib": gate, "vram_idle_mib_before": idle, "gpu_compute_clients": gpu_clients(),
           "swap_used_mib_before": m0["SwapTotal"] - m0["SwapFree"], "resident_before": res}
    if m0["MemAvailable"] / 1024 < gate:
        rec["result"] = "not run (RAM gate)"
        log(f"{arm} NOT RUN (RAM gate): MemAvailable {rec['mem_available_gib_before']} GiB < {gate}")
        return rec
    cmd = [f"{BIN}/llama-bench", "-m", model] + BASE + extra + ["-v", "-o", "json"]
    sw0, rd0, t0 = pswpout(), disk_read(), time.time()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    s = Sampler(p.pid); s.start()
    try:
        out, err = p.communicate(timeout=3600)
    except subprocess.TimeoutExpired:
        p.kill(); out, err = p.communicate(); rec["rc_timeout"] = True
    s.halt.set(); s.join()
    m1 = meminfo()
    with open(os.path.join(OUT, f"{arm}.stderr"), "w") as f: f.write(err)
    with open(os.path.join(OUT, f"{arm}.stdout"), "w") as f: f.write(out)
    lazy_lines = [l.strip() for l in err.splitlines() if LAZY in l]
    rec.update({"cmd": cmd, "rc": p.returncode, "elapsed_s": round(time.time() - t0, 1),
                "vram_peak_mib": s.vram, "vram_own_mib": s.vram - idle, "proc_vmhwm_mib": s.hwm,
                "proc_rssanon_max_mib": s.anon, "proc_rssfile_max_mib": s.file,
                "sys_memavailable_min_mib": s.avail_min, "sys_cached_max_mib": s.cached_max,
                "swap_out_mib": (pswpout() - sw0) * 4 // 1024, "swap_used_mib_after": m1["SwapTotal"] - m1["SwapFree"],
                "nvme_read_mib": round((disk_read() - rd0) / 2**20, 1), "lazy_lines": lazy_lines,
                "offload_lines": [l.strip() for l in err.splitlines() if "offloaded" in l or "CUDA0 model buffer" in l
                                  or "CPU_Mapped model buffer" in l or "KV buffer" in l or "compute buffer" in l][:20],
                "build_line": next((l for l in err.splitlines() if l.startswith("build:")), None)})
    if s.guard: rec["disk_guard_abort_gib"] = s.guard
    if lazy_exp is not None:
        rec["lazy_check"] = "pass" if bool(lazy_lines) == lazy_exp else "FAIL"
    if p.returncode == 0:
        try:
            rec["rows"] = [{"n_gen": r["n_gen"], "avg_ts": round(r["avg_ts"], 2)} for r in json.loads(out)]
        except Exception as e:
            rec["parse_error"] = str(e)
    else:
        rec["oom"] = any(k in err for k in ("out of memory", "cudaMalloc", "failed to allocate", "CUDA_ERROR_OUT_OF_MEMORY"))
        rec["stderr_tail"] = err[-1500:]
    tg = rec.get("rows", [{}])[0].get("avg_ts")
    log(f"{arm} rc={p.returncode} {rec['elapsed_s']}s idle {idle} peak {s.vram} own {s.vram - idle} MiB | "
        f"MemAvail {rec['mem_available_gib_before']}→min {s.avail_min/1024:.1f} GiB hwm {s.hwm} anon {s.anon} file {s.file} MiB | "
        f"swap_out {rec['swap_out_mib']} MiB read {rec['nvme_read_mib']} MiB | lazy {len(lazy_lines)} {rec.get('lazy_check', '-')} | "
        f"tg16 {tg} {'OOM' if rec.get('oom') else ''}")
    return rec


if __name__ == "__main__":
    arms = sys.argv[1:] or list(ARMS)
    gpu = smi("name,uuid,driver_version")
    log(f"START {gpu} kernel {os.uname().release} free / {free_gib():.0f} GiB")
    for a in arms:
        r = run(a)
        with open(os.path.join(REC, "results.jsonl"), "a") as f:
            f.write(json.dumps(r) + "\n")
    log("DONE")
