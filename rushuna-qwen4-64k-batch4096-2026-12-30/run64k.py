#!/usr/bin/env python3
"""See PLAN.md. Uses the published kit's paths, sampler and hashes; its own server start, because the flags differ."""
import json, os, shutil, subprocess, sys, time, urllib.request, statistics as st
KIT = "/home/user/qwen4-bench-2026-12/kit"; sys.path.insert(0, KIT)
import run_bench as R
ROOT = "/home/user/qwen4-64k-2026-12-30"; R.ROOT = ROOT; R.OUT = f"{ROOT}/out"; os.makedirs(R.OUT + "/logs", exist_ok=True)
R.SAMP = R.Sampler(); R.SAMP.start(); U = "http://127.0.0.1:8090"; FULL = 64680
def post(p, d, t=1200): return json.load(urllib.request.urlopen(urllib.request.Request(U + p, json.dumps(d).encode(), {"Content-Type": "application/json"}), timeout=t))
def start(tag, n, big):
    d = R.newdir(tag); m = f"{ROOT}/stage/{R.G}-UD-Q4_K_M-00001-of-00002.gguf"
    a = [R.LLAMA, "-m", m, "-c", "65536", "-np", "1", "-ngl", "99", "-ncmoe", str(n), "-fa", "on", "--jinja", "--host", "127.0.0.1", "--port", "8090"] + (["-b", "4096", "-ub", "4096"] if big else [])
    p = subprocess.Popen(a, stdout=open(f"{d}/engine.log", "w"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env={**os.environ, "LD_LIBRARY_PATH": R.CUDA})
    R.CUR.update(kind="llamacpp", proc=p, dir=d, cmd=a); R.SAMP.pid = p.pid; R.SAMP.label = tag; R.SAMP.peak = {}
    for _ in range(600):
        if p.poll() is not None: raise RuntimeError(f"server exited {p.returncode}")
        try: R.get(U + "/health"); R.check_paths(p.pid); return
        except R.Stop: raise
        except Exception: time.sleep(1)
    raise RuntimeError("no answer")
TOK = None; NR = [0]
def ask(n, tag):
    global TOK
    if TOK is None: TOK = post("/tokenize", {"content": open(KIT + "/source-code.txt").read() + "\n" + open(KIT + "/source-prose.txt").read()})["tokens"]; assert len(TOK) > FULL, len(TOK)
    NR[0] += 1; h = post("/tokenize", {"content": f"Request {time.time_ns()} {NR[0]}.\n"})["tokens"]; b = R.state()
    r = post("/completion", {"prompt": h + TOK[:n - len(h)], "n_predict": 256, "ignore_eos": True, "temperature": 0, "cache_prompt": False})["timings"]; e = R.state()
    k = dict(tag=tag, n=n, read=round(r["prompt_per_second"], 1), write=round(r["predicted_per_second"], 2), prompt_n=r["prompt_n"], predicted_n=r["predicted_n"], swap_mib=e["swap"], swap_out_pages=e["out"] - b["out"], avail_mib=e["avail"], peak=dict(R.SAMP.peak))
    R.rec("requests", **k); R.log(k); return k
def stage():
    d = f"{ROOT}/stage"; os.makedirs(d, exist_ok=True)
    for n, s in R.SHARED.items():
        if R.free() - os.path.getsize(s) < R.FLOOR: raise SystemExit("STOP under 30 GiB")
        p = f"{d}/{n}"
        if not os.path.exists(p): shutil.copyfile(s, p + ".part"); os.rename(p + ".part", p)
        g = R.sha(p); R.rec("hashes", path=p, sha256=g, ok=g == R.want(s)); R.log("hash", n, g == R.want(s))
        if g != R.want(s): raise SystemExit("STOP hash")
def main():
    R.clear_to_start("start"); stage(); best = None
    for n in range(27, 41):
        s0 = R.state()["swap"]
        try: start(f"fit-B-{n}", n, True); k = ask(FULL, f"fit-B-{n}"); ok = k["swap_mib"] - s0 <= 256 and k["predicted_n"] == 256; why = f"swap +{k['swap_mib'] - s0} MiB"
        except R.Stop: raise
        except Exception as e: ok = False; why = repr(e)[:160]
        if ok:
            t = post("/v1/chat/completions", {"messages": [{"role": "user", "content": "List the files in the src folder. Use the tool."}], "max_tokens": 2000, "tools": [{"type": "function", "function": {"name": "list_files", "description": "List files in a folder", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}}]})["choices"][0]
            c = t["message"].get("tool_calls") or []; R.rec("tool", ncmoe=n, finish=t["finish_reason"], calls=c); R.log("tool call", t["finish_reason"], [x["function"] for x in c])
        pk = dict(R.SAMP.peak); R.stop_engine(); R.rec("fit", ncmoe=n, ok=ok, why=why, peak=pk); R.log("FIT", n, ok, why, pk)
        if ok: best = n; break
    if best is None: raise SystemExit("B fits nowhere")
    for i, x in enumerate("ABBA"):
        tag = f"{x}-block{i+1}"
        try:
            start(tag, 27 if x == "A" else best, x == "B"); ask(4096, tag + "-discard")
            for n in (4096, 4096, 16384, 16384, FULL): ask(n, tag)
        except R.Stop: raise
        except Exception as e: R.rec("fault", tag=tag, why=repr(e)[:300]); R.log("FAULT", tag, repr(e)[:200])
        finally: R.stop_engine()
    rows = R.rows("requests")
    for n in (4096, 16384, FULL):
        for x in "AB":
            v = [r for r in rows if r["n"] == n and r["tag"].startswith(x + "-block") and "discard" not in r["tag"]]
            for k in ("read", "write"):
                y = [r[k] for r in v]
                if y: R.log("SUMMARY", x, n, k, "median", round(st.median(y), 2), "range", min(y), max(y), "n", len(y))
    R.log("DONE")
try: main()
finally: R.stop_engine(); R.SAMP.smi.terminate()
