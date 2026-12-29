#!/usr/bin/env python3
"""The unattended runner for the Qwen 4 bench on Rushuna. Standard library only. It follows the lock's G5 to G7 and decides nothing by speed.

  run_bench.py run              every stage in G7's order; safe to start again, finished work is skipped
  run_bench.py plan             print the stages, every file that will be copied and every path that will be deleted. Runs nothing.
  run_bench.py rehearse ARM [hdd] [N] unscored: one arm through the real code path on copies already staged; 128-token cells, 16 tokens out, no speeds printed.
                                "hdd" uses hard links on the hard drive instead of NVMe copies

Stops the whole run (writes out/STOPPED): under 30 GiB free, a hash mismatch, a model path on the hard drive, Ollama's service active, another GPU
process at a stage's start. Skips and reports: a cell that errors (a crash is a result), an arm after three errors in a row, a drafting-off arm that
makes a guess, D if it fails the sanity prompts, and stages 2, 3 and 7 if B or A2 fails the fit gate (a new file would need Mark's OK).
Deletes only the NVMe copies it made, one exact path at a time, after re-hashing the original. Strata's prepared files are moved to the hard drive."""
import ctypes, glob, hashlib, json, mmap, os, re, shutil, signal, subprocess, sys, threading, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import client
ROOT = "/home/user/qwen4-bench-2026-12"; OUT = f"{ROOT}/out"; NV = f"{ROOT}/stage"
HD = "/mnt/llmdata/qwen4-bench-2026-12"; REPO = "/mnt/llmdata/LLM_repo"; ENG = "/mnt/llmdata/engines-2026-12-27"
LLAMA = "/home/user/dory2-2026-12/main/build/bin/llama-server"; CUDA = "/home/user/cuda-12.8/lib64"
OLLAMA = f"{ENG}/ollama-0.40.26/app/bin/ollama"; STRATA = f"{ENG}/strata-app/bin/strata"; SHOME = "/home/user/qwen4-loadtest-2026-12-27/strata-home"
FLOOR = 30 * 2**30; GIB = 2**30
U7, U4, UF = f"{REPO}/unsloth-Qwen4-35B-A3B-GGUF-400b9113", f"{REPO}/unsloth-Qwen4-35B-A3B-GGUF", f"{REPO}/unsloth-Qwen4-35B-A3B-GGUF-3260a77d"
ST, OA = f"{REPO}/strata-engine-Qwen4-35B-A3B-Strata-7075570a", f"{REPO}/ollama-qwen4-35b-a3b-q4_K_M-2590105c1e3f"
G = "Qwen4-35B-A3B"; TABLE = f"{U4}/{G}-UD-Q4_K_M-00002-of-00002.gguf"
MD = "models/qwen4-35b-a3b"
HASH = json.load(open(f"{HERE}/hashes.json"))            # canonical path -> sha256
REHEARSE = HDD = False

def gguf(kind, src): return {f"{G}-UD-{kind}-00001-of-00002.gguf": src, f"{G}-UD-{kind}-00002-of-00002.gguf": TABLE}
def strata_files(compact):
    return {f"data/{MD}/{G}-Compact.strata": f"{ST}/{compact}", f"data/{MD}/{G}-PLE-Q4.gguf": f"{ST}/{G}-PLE-Q4.gguf",
            f"data/{MD}/{G}-MTP.strata": f"{ST}/{G}-MTP-ptq-e45bb9529f2e.strata", f"data/{MD}/{G}-Vision.strata": f"{ST}/{G}-Vision.strata"}
def blobs(root): return {f"models/blobs/{os.path.basename(p)}": p for p in sorted(glob.glob(f"{root}/sha256-*"))}
SHARED = gguf("Q4_K_M", f"{U7}/{G}-UD-Q4_K_M-00001-of-00002.gguf")
STAGES = [  # name, files to copy (name in the stage folder -> original), arms, bytes the engine may add
    ("1-shared", lambda: SHARED, ["C", "B"], 0),
    ("2-D", lambda: {f"{G}-UD-Q4_K_M-00002-of-00002.gguf": TABLE}, ["D"], 28e9),
    ("3-A2", lambda: blobs(f"{HD}/A2/blobs"), ["A2"], 0),
    ("4-A", lambda: blobs(OA), ["A"], 0),
    ("5-E3", lambda: strata_files(f"{G}-Compact-v3.strata"), ["E3"], 6.5e9),
    ("5-F3", lambda: gguf("IQ2_M", f"{UF}/{G}-UD-IQ2_M-00001-of-00002.gguf"), ["F3"], 0),
    ("6-E2", lambda: strata_files(f"{G}-Compact.strata"), ["E2"], 6.5e9),
    ("6-F2", lambda: gguf("IQ2_XXS", f"{UF}/{G}-UD-IQ2_XXS-00001-of-00002.gguf"), ["F2"], 0),
    ("7-shared", lambda: SHARED, ["C-last"], 0)]

class Stop(Exception): pass
class Skip(Exception): pass
def log(*a):
    s = time.strftime("%F %T ") + " ".join(map(str, a)); print(s, flush=True)
def rec(name, **k):
    with open(f"{OUT}/{name}.jsonl", "a") as f: f.write(json.dumps({"time": time.strftime("%FT%TZ", time.gmtime()), **k}) + "\n")
def rows(name):
    p = f"{OUT}/{name}.jsonl"; return [json.loads(l) for l in open(p)] if os.path.exists(p) else []
def done(key): return any(r["key"] == key for r in rows("done"))
def mark(key, **k): rec("done", key=key, **k)
def free(): s = os.statvfs("/home/user"); return s.f_bavail * s.f_frsize
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb", buffering=0) as f:
        while b := f.read(1 << 24): h.update(b)
    return h.hexdigest()
def want(p):
    m = re.search(r"/sha256-([0-9a-f]{64})$", p); return m.group(1) if m else HASH[p]

# ---- one-second sampler ----
class Sampler(threading.Thread):
    def __init__(s): super().__init__(daemon=True); s.pid = None; s.label = "idle"; s.last = {}; s.low = False; s.peak = {}
    def run(s):
        q = "memory.used,power.draw,clocks.sm,clocks.mem,pcie.link.gen.current,pcie.link.width.current,utilization.gpu,temperature.gpu"
        p = subprocess.Popen(["nvidia-smi", f"--query-gpu={q}", "--format=csv,noheader,nounits", "-l", "1"], stdout=subprocess.PIPE, text=True); s.smi = p
        f = open(f"{OUT}/samples.csv", "a")
        if f.tell() == 0: f.write("epoch,label,vram_mib,power_w,sm_mhz,mem_mhz,pcie_gen,pcie_width,gpu_util,temp_c,engine_rss_mib,cached_mib,available_mib,swap_used_mib,pswpin,pswpout,sda_read_mib,nvme_read_mib,free_gib\n")
        for line in p.stdout:
            g = [x.strip() for x in line.split(",")]; m = state(); m["rss"] = rss(s.pid); m["vram"] = g[0]; s.last = m
            try: s.peak = {"vram_mib": max(s.peak.get("vram_mib", 0), float(g[0])), "rss_mib": max(s.peak.get("rss_mib", 0), m["rss"]), "swap_used_mib": max(s.peak.get("swap_used_mib", 0), m["swap"]), "pcie": max(s.peak.get("pcie", ""), f"{g[4]}x{g[5]}")}
            except ValueError: pass
            f.write(",".join(map(str, [f"{time.time():.1f}", s.label, *g, m["rss"], m["cached"], m["avail"], m["swap"], m["in"], m["out"], m["sda"], m["nvme"], f"{free()/GIB:.1f}"])) + "\n"); f.flush()
            if free() < FLOOR and not s.low: s.low = True; log("under 30 GiB free: stopping"); stop_engine()
def state():
    mi = {l.split(":")[0]: int(l.split()[1]) // 1024 for l in open("/proc/meminfo") if "kB" in l}; vm = dict(l.split() for l in open("/proc/vmstat"))
    ds = {l.split()[2]: int(l.split()[5]) // 2048 for l in open("/proc/diskstats")}
    return {"cached": mi["Cached"], "avail": mi["MemAvailable"], "swap": mi["SwapTotal"] - mi["SwapFree"], "in": int(vm["pswpin"]), "out": int(vm["pswpout"]), "sda": ds.get("sda", 0), "nvme": ds.get("nvme0n1", 0)}
def tree(pid):
    if not pid: return []
    kids = {}
    for d in glob.glob("/proc/[0-9]*/stat"):
        try: t = open(d).read(); kids.setdefault(int(t.rsplit(")", 1)[1].split()[1]), []).append(int(d.split("/")[2]))
        except (OSError, IndexError): pass
    out, todo = [], [pid]
    while todo: p = todo.pop(); out.append(p); todo += kids.get(p, [])
    return out
def rss(pid):
    t = 0
    for p in tree(pid):
        try: t += int(open(f"/proc/{p}/statm").read().split()[1]) * 4096 // 2**20
        except OSError: pass
    return t
def cached_bytes(path):
    """How much of a file is in the page cache (mincore)."""
    n = os.path.getsize(path)
    if not n: return 0
    libc = ctypes.CDLL(None, use_errno=True); libc.mmap.restype = ctypes.c_void_p; libc.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]
    fd = os.open(path, os.O_RDONLY); a = libc.mmap(None, n, mmap.PROT_READ, mmap.MAP_SHARED, fd, 0); v = (ctypes.c_ubyte * ((n + 4095) // 4096))()
    libc.mincore(ctypes.c_void_p(a), ctypes.c_size_t(n), v); libc.munmap(ctypes.c_void_p(a), ctypes.c_size_t(n)); os.close(fd)
    return bytes(v).translate(bytes(i & 1 for i in range(256))).count(1) * 4096
def held(stage): return {os.path.basename(p)[:60]: round(cached_bytes(p) / GIB, 2) for p in stage["copies"] if os.path.getsize(p) > 1e8}

# ---- engines. Each start is a new process with its own new log folder; nothing old is cleared ----
CUR = {}
def newdir(tag):
    n = 1
    while os.path.exists(d := f"{OUT}/logs/{tag}-{n}"): n += 1
    os.makedirs(d); return d
def get(url, t=5): return json.load(urllib.request.urlopen(url, timeout=t))
def stop_engine():
    c = dict(CUR); CUR.clear()
    if not c: return
    if c["kind"] == "strata":
        try: subprocess.run([STRATA, "launch", "--stop"], env=c["env"], stdout=open(c["dir"] + "/stop.txt", "w"), stderr=subprocess.STDOUT, timeout=120)
        except subprocess.TimeoutExpired: pass
        left = c["pids"]
    else:
        left = tree(c["proc"].pid); c["proc"].terminate()
        try: c["proc"].wait(60)
        except subprocess.TimeoutExpired: c["proc"].kill(); c["proc"].wait()
    for p in left:                                         # only processes this runner started
        for _ in range(60):
            if not os.path.exists(f"/proc/{p}") or open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[0] == "Z": break
            time.sleep(.5)
        else:
            try: os.kill(p, signal.SIGKILL)
            except ProcessLookupError: pass
    for _ in range(60):
        if int(subprocess.check_output(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"]).split()[0]) < 100: break
        time.sleep(1)
    SAMP.pid = None
def check_paths(pid):
    """Every file the engine has open or mapped, and every path in its command, must not be a model on the hard drive."""
    bad = set()
    for p in tree(pid):
        try:
            args = open(f"/proc/{p}/cmdline").read().split("\0"); fs = {os.path.realpath(a) for a in args if a.startswith("/") and os.path.exists(a)}
            fs |= {l.split(None, 5)[5].strip() for l in open(f"/proc/{p}/maps") if l.count("/") and len(l.split(None, 5)) > 5}; fs |= {os.path.realpath(f) for f in glob.glob(f"/proc/{p}/fd/*")}
            bad |= {f for f in fs if f.startswith("/mnt/llmdata") and not f.startswith(ENG)}
        except OSError: pass
    if bad and not HDD: stop_engine(); raise Stop(f"model path on the hard drive: {sorted(bad)[:3]}")
def start_llama(stage, tag, ctx, ncmoe, on, default=False):
    m = next(p for p in stage["copies"] if "00001-of-00002" in p); d = newdir(tag)
    a = [LLAMA, "-m", m, "-c", str(ctx), "-np", "1", "--jinja", "--host", "127.0.0.1", "--port", "8090", "-lv", "4"]
    if not default: a += ["-ngl", "99", "-ncmoe", str(ncmoe), "-b", "4096", "-ub", "4096", "-fa", "on", "--cache-ram", "0"]
    if on: a += ["--spec-type", "draft-mtp"]
    p = subprocess.Popen(a, stdout=open(f"{d}/engine.log", "w"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env={**os.environ, "LD_LIBRARY_PATH": CUDA})
    CUR.update(kind="llamacpp", proc=p, dir=d, log=f"{d}/engine.log", url="http://127.0.0.1:8090", model="x", cmd=a); SAMP.pid = p.pid
    for _ in range(900):
        if p.poll() is not None: stop_engine(); raise RuntimeError(f"server exited {p.returncode}, see {d}")
        try: get(CUR["url"] + "/health"); break
        except Exception: time.sleep(1)
    else: stop_engine(); raise RuntimeError("no answer in 15 minutes")
    check_paths(p.pid)
def start_ollama(stage, tag, model, on):
    d = newdir(tag); u = "http://127.0.0.1:11500"; os.makedirs(f"{ROOT}/ollama-home", exist_ok=True)
    env = {"PATH": "/usr/bin:/bin", "HOME": f"{ROOT}/ollama-home", "OLLAMA_HOST": "127.0.0.1:11500", "OLLAMA_MODELS": f"{stage['dir']}/models", "OLLAMA_DEBUG": "1", "OLLAMA_KEEP_ALIVE": "2h", "OLLAMA_NUM_PARALLEL": "1", "OLLAMA_NOPRUNE": "1"}
    p = subprocess.Popen([OLLAMA, "serve"], stdout=open(f"{d}/engine.log", "w"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env)
    CUR.update(kind="ollama", proc=p, dir=d, log=f"{d}/engine.log", url=u, model=model, cmd=[OLLAMA, "serve"]); SAMP.pid = p.pid
    for _ in range(60):
        try: get(u + "/api/version"); break
        except Exception: time.sleep(1)
    opt = {"num_ctx": client.CTX}
    if not on: opt["draft_num_predict"] = 0
    try: r = json.load(urllib.request.urlopen(urllib.request.Request(u + "/api/chat", json.dumps({"model": model, "messages": [], "stream": False, "think": False, "options": opt}).encode(), {"Content-Type": "application/json"}), timeout=1200))  # loads, writes nothing
    except Exception as e: stop_engine(); raise RuntimeError(f"load failed: {e!r}")
    check_paths(p.pid)
def start_strata(stage, tag, arm, on):
    d = newdir(tag); env = {k: v for k, v in os.environ.items() if k != "HF_TOKEN"}
    env.update(HOME=SHOME, XDG_CONFIG_HOME=SHOME + "/config", XDG_DATA_HOME=SHOME + "/data", XDG_STATE_HOME=d + "/state", HF_HUB_DISABLE_IMPLICIT_TOKEN="1"); os.makedirs(d + "/state")
    a = [STRATA, "launch", "--family", "qwen4-35b-a3b", "--context", "32k", "--tune", "skip", "--port", "8095", "--access", "local", "--yes", "--no-tui", "--data-dir", f"{stage['dir']}/data"]
    a += ["--model", "UD-Q4_K_M", "--model-path", stage["dir"]] if arm == "D" else ["--model", "Compact"]
    if not on: a += ["--kv", "fp16", "--vision", "off", "--mtp", "off", "--set", "suffix-draft=0"]
    CUR.update(kind="strata", env=env, dir=d, url="http://127.0.0.1:8095", cmd=a, pids=[])
    r = subprocess.run(a, env=env, stdout=open(f"{d}/launch.txt", "w"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=5400)
    eng = [int(p) for p in subprocess.run(["pgrep", "-f", "strata --serve"], capture_output=True, text=True).stdout.split() if stage["dir"] in open(f"/proc/{p}/cmdline").read()]
    logs = glob.glob(f"{d}/state/strata/launch/*.engine.log"); CUR.update(pids=eng, log=logs[0] if logs else None)
    if r.returncode or not eng or not logs: stop_engine(); raise RuntimeError(f"strata launch exit {r.returncode}, see {d}")
    SAMP.pid = eng[0]; CUR["model"] = get(CUR["url"] + "/v1/models", 30)["data"][0]["id"]; check_paths(eng[0])
    exe = os.path.realpath(f"/proc/{eng[0]}/exe"); CUR["route"] = {"exe": exe, "sha256": sha(exe), "cmd": open(f"/proc/{eng[0]}/cmdline").read().split("\0")}
    rec("routes", arm=arm, on=on, **CUR["route"])
def start(stage, arm, on, tag):
    a = arm.replace("-last", "")
    if a in ("D", "E3", "E2"): start_strata(stage, tag, a, on)
    elif a in ("A", "A2"): start_ollama(stage, tag, {"A": "qwen4:35b-a3b" if on else "qwen4:35b-a3b-noreader", "A2": "a2"}[a], on)
    else: start_llama(stage, tag, client.CTX, stage["k"].get((a, on)), on, default=(a == "B"))
def drafting(on):
    """What the engine's own log says about guessing. Off must be fully off."""
    t = open(CUR["log"], errors="replace").read()
    if CUR["kind"] == "strata": loaded = "draft layer loaded" in t; n = sum(int(x) for x in re.findall(r"drafts accepted \d+ of (\d+)", t))
    else:                                                  # llama.cpp's server and Ollama's copy of it write the same lines
        loaded = "adding speculative implementation" in t; n = sum(int(x) for x in re.findall(r"draft acceptance = .*?/\s*(\d+) generated", t))
        if not loaded and "no implementations specified for speculative decoding" not in t: raise RuntimeError("the log doesn't say whether drafting is on")
        if CUR["kind"] == "ollama" and t.count('msg="starting llama-server"') != 1: raise RuntimeError("Ollama started the model more than once")
    return {"draft_loaded": loaded, "guesses": n}

# ---- one arm ----
def text(length, kind, *n): return PROMPTS[f"{kind}-{length}"]["text"].replace("{NONCE}", client.nonce(*n))
def with_server(stage, arm, on, tag, fn):
    SAMP.label = tag; SAMP.peak = {}; b = state(); t0 = time.time(); start(stage, arm, on, tag); lt = time.time() - t0
    try:
        h0 = held(stage); out = fn(); dr = drafting(on); e = state()
        info = dict(tag=tag, arm=arm, on=on, start_s=round(lt, 1), dir=CUR["dir"], cmd=CUR["cmd"], cached_gib_start=h0, cached_gib_end=held(stage), peak=dict(SAMP.peak), swap_in_pages=e["in"] - b["in"], swap_out_pages=e["out"] - b["out"], nvme_read_mib=e["nvme"] - b["nvme"], **dr)
        rec("servers", **info)
    finally: stop_engine(); SAMP.label = "idle"
    if SAMP.low: raise Stop("under 30 GiB free")
    if not on and (dr["draft_loaded"] or dr["guesses"]): raise Skip(f"{tag}: drafting wasn't off ({dr})")
    return out
def guarded(key, fn, errs):
    """Runs one unit once. An error is recorded as a result; three in a row end this set."""
    if done(key): return
    try: r = fn(); mark(key); errs.clear(); return r
    except (Stop, Skip): raise
    except Exception as e:
        errs.append(key); log("ERROR", key, repr(e)[:300]); mark(key, error=repr(e)[:600])
        if len(errs) >= 3: raise Skip(f"three errors in a row, last {key}")
def cells(stage, arm, on):
    s = "on" if on else "off"; errs = []; order = client.order(arm, s)
    for n, t in (order[:1] if REHEARSE else order):
        if REHEARSE: n = 128
        def one(rerun):
            tag = f"{arm}-{s}-{n}-{t}" + ("-rerun" if rerun else "")
            r = with_server(stage, arm, on, tag, lambda: client.cell({"llamacpp": "llamacpp", "ollama": "ollama", "strata": "strata"}[CUR["kind"]], CUR["url"], CUR["model"], arm, s, n, t, None))
            rec("cells", rerun=rerun, **{k: v for k, v in r.items() if k != "time"})
            sp = lambda k: max(x[k] for x in r["scored"]) / min(x[k] for x in r["scored"])
            log(tag, "done: warm-ups", r["warmups"], "settled", r["settled"], "short", r["short"], "counts off", r["counts_off"]); return sp("decode") > 1.10 or (n > 128 and sp("prefill") > 1.10)
        def unit():
            if one(False) and not REHEARSE: log("spread over 10%: one rerun"); one(True)
        guarded(f"cell-{arm}-{s}-{n}-{t}", unit, errs)
def gate(stage, arm):
    if done(f"gate-{arm}"): return next(r for r in rows("gate") if r["arm"] == arm)["fits"]
    b = state()
    def two():
        for i in (1, 2):
            c = state(); client.ask(CUR["kind"], CUR["url"], CUR["model"], text(4096, "prose", "gate", arm, i), 256, "off")
        e = state(); return {"swap_growth_mib": e["swap"] - b["swap"], "second_pass_read_mib": e["nvme"] - c["nvme"] + e["sda"] - c["sda"], "of_that_hard_drive_mib": e["sda"] - c["sda"]}
    r = with_server(stage, arm, False, f"{arm}-gate", two); r["fits"] = r["swap_growth_mib"] <= 256 and r["second_pass_read_mib"] <= 1000
    rec("gate", arm=arm, **r); mark(f"gate-{arm}"); log("fit gate", arm, r); return r["fits"]
def sanity(stage, arm):
    norm = lambda s: re.sub(r"[^a-z0-9,]", "", s.lower())
    if not done(f"sanity-{arm}"):
        a = with_server(stage, arm, False, f"{arm}-sanity", lambda: [norm(client.ask(CUR["kind"], CUR["url"], CUR["model"], q, 32, "off")["reply"]) for q in SANITY]); rec("sanity", arm=arm, answers=a); mark(f"sanity-{arm}")
    if arm == "D":
        g = {r["arm"]: r["answers"] for r in rows("sanity")}; n = sum(x == y for x, y in zip(g["C"], g["D"])); log("D matches C on", n, "of 6 sanity prompts")
        if n < 5: raise Skip("D is not comparable: fewer than 5 of 6 sanity prompts match")
def quality(stage, arm):
    if REHEARSE or done(f"quality-{arm}"): return
    f = f"{OUT}/quality-{arm}.jsonl"
    def go():
        have = {r["id"] for r in rows(f"quality-{arm}")}
        for it in ITEMS:
            if it["id"] in have: continue
            r = client.ask(CUR["kind"], CUR["url"], CUR["model"], it["prompt"], 1024, "off"); rec(f"quality-{arm}", arm=arm, id=it["id"], reply=r["reply"], finish=r["finish"], thinking_chars=len(r["thinking"]))
    with_server(stage, arm, False, f"{arm}-quality", go); mark(f"quality-{arm}"); log(arm, "quality items done")
def lowest(stage, arm, ctx, on):
    """Lowest -ncmoe that loads and answers a 4K prompt (and a 16K one at 32K context). Binary search; each try is its own server."""
    key = f"k-{arm}-{ctx}-{'on' if on else 'off'}"; f = [r for r in rows("ncmoe") if r["key"] == key]
    if f: return f[0]["k"]
    def ok(k):
        tag = f"{key}-try{k}"; SAMP.label = tag
        try:
            start_llama(stage, tag, ctx, k, on)
            for n in ([1024] if ctx == 4096 else [4096, 16384]): client.ask("llamacpp", CUR["url"], "x", text(n, "prose", key, k), 16, "on" if on else "off")
            return True
        except Stop: raise
        except Exception as e: log(tag, "no:", repr(e)[:120]); return False
        finally: stop_engine()
    lo, hi = 0, 40
    while lo < hi: mid = (lo + hi) // 2; lo, hi = (lo, mid) if ok(mid) else (mid + 1, hi)
    rec("ncmoe", key=key, k=lo); log("lowest -ncmoe", key, "=", lo); return lo
def sweep(stage, arm):
    for ctx in (32768, 4096):
        k0 = lowest(stage, arm, ctx, False); errs = []
        for k in sorted({min(k0 + d, 40) for d in (0, 2, 4, 8)} | {40}):
            def one():
                tag = f"sweep-{arm}-{ctx}-{k}"; SAMP.label = tag; SAMP.peak = {}; start_llama(stage, tag, ctx, k, False)
                try:
                    r = [client.ask("llamacpp", CUR["url"], "x", SWEEP["text"].replace("{NONCE}", client.nonce(tag, i)), 256, "off") for i in range(4)]
                    rec("sweep", arm=arm, ctx=ctx, ncmoe=k, lowest=k == k0, peak=dict(SAMP.peak), rss_mib=rss(CUR["proc"].pid), cached_gib=held(stage), runs=[{**client.speeds(x, SWEEP["tokens"]), "usage": x["usage"], "own": x["own"]} for x in r[1:]], discarded=client.speeds(r[0], SWEEP["tokens"]))
                finally: stop_engine()
            guarded(f"sweep-{arm}-{ctx}-{k}", one, errs)
    log(arm, "sweep done")
def arm_run(stage, arm):
    base = arm.replace("-last", "")
    if base in ("C", "F3", "F2"):
        stage["k"][(base, False)] = lowest(stage, base, client.CTX, False)
        if arm != "C-last": stage["k"][(base, True)] = lowest(stage, base, client.CTX, True)
    fits = gate(stage, arm)
    if arm in ("B", "A2") and not fits: open(f"{OUT}/SHARED_FILE_DOESNT_FIT", "a").write(arm + "\n"); raise Skip(f"{arm} fails the fit gate: the shared file would have to change, which needs Mark")
    if arm in ("C", "D"): sanity(stage, arm)
    cells(stage, arm, False)
    if arm in ("A", "C", "D", "E3", "E2", "F3", "F2"): quality(stage, arm)
    if arm not in ("A2", "C-last") and (HDD or not REHEARSE or base in ("B", "C", "F3", "F2")): cells(stage, arm, True)

# ---- one stage: check, copy, verify, run, remove, confirm ----
def clear_to_start(when):
    if subprocess.run(["systemctl", "is-active", "ollama"], capture_output=True, text=True).stdout.strip() == "active": raise Stop(f"{when}: Ollama's service is running")
    g = subprocess.check_output(["nvidia-smi", "--query-compute-apps=pid,process_name", "--format=csv,noheader"], text=True).strip()
    if g: raise Stop(f"{when}: another GPU process: {g}")
def extras(name, d):
    """The small things beside the copies: Ollama's name entries, and D's link to shard 1, which is only read while Strata prepares its own copy."""
    if name == "2-D":
        l = f"{d}/{G}-UD-Q4_K_M-00001-of-00002.gguf"
        if not os.path.islink(l): os.symlink(SHARED[os.path.basename(l)], l)
    if name == "3-A2":                                     # Ollama 0.40.26 keeps a name as a link to its manifest among the blobs
        p = "manifests-v2/ollama.com/library/a2/latest"; q = f"{d}/models/{p}"; os.makedirs(os.path.dirname(q), exist_ok=True)
        if not os.path.islink(q): os.symlink(os.readlink(f"{HD}/A2/{p}"), q)
    if name == "4-A":                                      # the older layout, which it still reads: as shipped, and a second name without the picture reader
        q = f"{d}/models/manifests/registry.ollama.ai/library/qwen4/35b-a3b"; os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copyfile(f"{OA}/manifest.json", q)
        j = json.load(open(q)); j["layers"] = [x for x in j["layers"] if "projector" not in x["mediaType"]]; json.dump(j, open(q + "-noreader", "w"))
def stage_run(name, files, arms, extra):
    if done(f"stage-{name}"): return
    if name[0] in "237" and os.path.exists(f"{OUT}/SHARED_FILE_DOESNT_FIT"): log("skipping", name, ": the shared file doesn't fit"); return
    clear_to_start(name); d = f"{NV}/{name}"; files = files(); f0 = free()
    size = sum(os.path.getsize(s) for n, s in files.items() if not (os.path.exists(f"{d}/{n}") and os.path.getsize(f"{d}/{n}") == os.path.getsize(s)))
    log(f"STAGE {name}: {f0/GIB:.1f} GiB free, copying up to {size/1e9:.1f} GB, engine may add {extra/1e9:.1f} GB")
    if f0 - size - (0 if os.path.exists(f"{d}/data/packs") else extra) < FLOOR: raise Stop(f"{name} would leave under 30 GiB")
    if not rows("space") or rows("space")[-1]["stage"] != name: rec("space", stage=name, free_before=f0)
    rec("rig", stage=name, state=state(), smi=subprocess.check_output(["nvidia-smi", "--query-gpu=name,driver_version,power.limit,pcie.link.gen.max,pcie.link.width.max", "--format=csv,noheader"], text=True).strip(), kernel=os.uname().release)
    stage = {"name": name, "dir": d, "copies": [f"{d}/{n}" for n in files], "k": {}}
    for n, s in files.items():
        p = f"{d}/{n}"; os.makedirs(os.path.dirname(p), exist_ok=True)
        if not (os.path.exists(p) and os.path.getsize(p) == os.path.getsize(s)): shutil.copyfile(s, p + ".part"); os.rename(p + ".part", p)
        os.sync(); got = sha(p); rec("hashes", stage=name, path=os.path.realpath(p), sha256=got, ok=got == want(s))
        if got != want(s) or os.path.realpath(p) != p: raise Stop(f"hash or path wrong: {p}")
    extras(name, d)
    if name == "2-D" and sha(f"{d}/{G}-UD-Q4_K_M-00001-of-00002.gguf") != want(SHARED[f"{G}-UD-Q4_K_M-00001-of-00002.gguf"]): raise Stop("shared shard 1 hash wrong")
    log("copies verified")
    for a in arms:
        if done(f"arm-{a}"): continue
        try: arm_run(stage, a); mark(f"arm-{a}")
        except Skip as e: log("SKIP", e); rec("skips", arm=a, why=str(e)); mark(f"arm-{a}", skipped=str(e))
    if name in ("1-shared", "5-F3", "6-F2"):
        try: sweep(stage, arms[0])
        except Skip as e: log("SKIP sweep", e); rec("skips", arm=arms[0] + "-sweep", why=str(e))
    clear_to_start(name + " end")
    for n, s in files.items():
        if sha(s) != want(s): raise Stop(f"the original doesn't match its hash, so the copy stays: {s}")
        rec("deletes", path=f"{d}/{n}", original=s); log("delete", f"{d}/{n}"); os.remove(f"{d}/{n}")
    if name in ("2-D", "5-E3", "6-E2") and os.path.exists(f"{d}/data"):       # Strata's own prepared files: moved, not deleted
        os.makedirs(f"{HD}/kept", exist_ok=True); shutil.move(f"{d}/data", f"{HD}/kept/{name}-data"); log("moved", f"{d}/data", "to", f"{HD}/kept/{name}-data")
    os.sync(); time.sleep(5); b = rows("space")[-1]["free_before"]; rec("space_after", stage=name, free=free(), gap_gib=round((b - free()) / GIB, 2)); log(f"STAGE {name} DONE, {free()/GIB:.1f} GiB free (was {b/GIB:.1f})")
    if b - free() > 2 * GIB: raise Stop(f"{name}: free space didn't come back")
    mark(f"stage-{name}")
def main(a):
    global SAMP, PROMPTS, ITEMS, SANITY, SWEEP, OUT, NV, REHEARSE, HDD
    if a[0] == "plan":
        for n, f, arms, extra in STAGES:
            f = f(); print(f"{n}: {', '.join(arms)}: {sum(map(os.path.getsize, f.values()))/1e9:.2f} GB copied, up to {extra/1e9:.1f} GB prepared")
            for k, s in f.items(): print(f"   {s}\n     -> copied to, then deleted from: {NV}/{n}/{k}")
        return
    if a[0] == "rehearse": REHEARSE = True; OUT = f"{ROOT}/rehearsal-{'-'.join(a[1:])}"; HDD = "hdd" in a; NV = f"{HD}/rehearsal-stage" if HDD else NV; client.OUT_TOKENS = 16; client.SCORED = 1; client.MAX_WARM = 1
    elif a[0] != "run": sys.exit(__doc__)
    os.makedirs(f"{OUT}/logs", exist_ok=True); PROMPTS = json.load(open(f"{HERE}/prompts.json")); ITEMS = json.load(open(f"{HERE}/quality_items.json")); x = json.load(open(f"{HERE}/extra_prompts.json")); SANITY, SWEEP = x["sanity"], x["sweep-512"]
    SAMP = Sampler(); SAMP.start(); time.sleep(3)
    try:
        if REHEARSE:                                      # uses the stage's real copies, leaves them for the real run, deletes nothing
            n, f, arms, extra = next(s for s in STAGES if a[1] in s[2]); d = f"{NV}/{n}"; f = f(); stage = {"name": n, "dir": d, "copies": [f"{d}/{k}" for k in f], "k": {}}
            if HDD:
                for k, src in f.items():
                    os.makedirs(os.path.dirname(f"{d}/{k}"), exist_ok=True)
                    if not os.path.exists(f"{d}/{k}"): os.link(src, f"{d}/{k}")
                extras(n, d)
            clear_to_start("rehearsal"); 
            try: arm_run(stage, a[1])
            except Skip as e: log("SKIP", e)
            log("REHEARSAL DONE"); return
        log("RUN START"); [stage_run(*s) for s in STAGES]
        for f in glob.glob(f"{OUT}/quality-*.jsonl"):
            r = subprocess.run([sys.executable, f"{HERE}/score_quality.py", f], capture_output=True, text=True); rec("scores", file=os.path.basename(f), out=r.stdout.strip(), err=r.stderr[-400:])
        log("RUN COMPLETE")
    except Stop as e: open(f"{OUT}/STOPPED", "a").write(time.strftime("%F %T ") + str(e) + "\n"); log("STOPPED:", e)
    finally: stop_engine(); SAMP.smi.terminate()
if __name__ == "__main__": main(sys.argv[1:] or [""])
