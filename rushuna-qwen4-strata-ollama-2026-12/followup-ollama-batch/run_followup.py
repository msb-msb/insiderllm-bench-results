#!/usr/bin/env python3
"""Runs PLAN.md on Rushuna with the bench's own run_bench.py and client.py (imported, unchanged). Standard library only.
  run_followup.py copy | smoke | run       copy and check A's files and make the models; one unscored 16-token answer per arm (no speeds printed); the timed run
Deletes nothing. Finished NVMe copies are moved to the hard drive."""
import json, os, re, shutil, subprocess, sys, time, urllib.request
sys.path.insert(0, "/home/user/qwen4-bench-2026-12/kit")
import client, run_bench as rb
ROOT = "/home/user/qwen4-followup-2026-12-28"; HOLD = "/mnt/llmdata/qwen4-followup-2026-12-28"; NV = f"{ROOT}/stage"; URL = "http://127.0.0.1:11500"
FAST = "FROM {}\nPARAMETER num_ctx 32768\nPARAMETER num_batch {}\nPARAMETER draft_num_predict 0\n"
MODEL = {"R0": "qwen4:35b-a3b", "R1": "qwen4:35b-a3b", "R2": "qwen4-fast", "R3": "ud-fast", "A2c": "a2", "R2-2048": "qwen4-fast-2048", "R3-2048": "ud-fast-2048"}
BASE = {"4-A": ("qwen4:35b-a3b", "qwen4-fast"), "3-A2": ("a2", "ud-fast")}
old_body = client.body
def body(engine, model, text, n, set_):                   # Modelfile arms: the request carries no context, batch or drafting option
    p, b = old_body(engine, model, text, n, set_)
    if "fast" in model: b["options"] = {"temperature": 0, "num_predict": n}
    return p, b
client.body = body
def serve(stage, d):
    os.makedirs(f"{ROOT}/ollama-home", exist_ok=True)
    env = {"PATH": "/usr/bin:/bin", "HOME": f"{ROOT}/ollama-home", "OLLAMA_HOST": "127.0.0.1:11500", "OLLAMA_MODELS": f"{stage['dir']}/models", "OLLAMA_DEBUG": "1", "OLLAMA_KEEP_ALIVE": "2h", "OLLAMA_NUM_PARALLEL": "1", "OLLAMA_NOPRUNE": "1"}
    p = subprocess.Popen([rb.OLLAMA, "serve"], stdout=open(f"{d}/engine.log", "w"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env)
    rb.CUR.update(kind="ollama", proc=p, dir=d, log=f"{d}/engine.log", url=URL, cmd=[rb.OLLAMA, "serve"]); rb.SAMP.pid = p.pid
    for _ in range(60):
        try: rb.get(URL + "/api/version"); return p, env
        except Exception: time.sleep(1)
    rb.stop_engine(); raise RuntimeError("Ollama didn't start")
def start(stage, arm, on, tag):
    p, _ = serve(stage, rb.newdir(tag)); m = rb.CUR["model"] = MODEL[arm]; opt = {}
    if "fast" not in m: opt = {"num_ctx": client.CTX, **({} if on else {"draft_num_predict": 0})}
    try: json.load(urllib.request.urlopen(urllib.request.Request(URL + "/api/chat", json.dumps({"model": m, "messages": [], "stream": False, "think": False, "options": opt}).encode(), {"Content-Type": "application/json"}), timeout=1200))
    except Exception as e: rb.stop_engine(); raise RuntimeError(f"load failed: {e!r}")
    rb.check_paths(p.pid)
rb.start = start
def prepare(name):
    """Copy one stage to the NVMe, check every hash, add the names, make the two Modelfile models."""
    rb.clear_to_start(name); d = f"{NV}/{name}"; files = dict(next(s for s in rb.STAGES if s[0] == name)[1]()); st = {"name": name, "dir": d, "copies": [f"{d}/{n}" for n in files], "k": {}}
    if rb.done(f"prep-{name}"): return st
    need = sum(os.path.getsize(s) for n, s in files.items() if not os.path.exists(f"{d}/{n}"))
    if rb.free() - need < rb.FLOOR: raise rb.Stop(f"{name} would leave under 30 GiB")
    for n, s in files.items():
        p = f"{d}/{n}"; os.makedirs(os.path.dirname(p), exist_ok=True)
        if not os.path.exists(p): shutil.copyfile(s, p + ".part"); os.rename(p + ".part", p)
        got = rb.sha(p); rb.rec("hashes", stage=name, path=p, sha256=got, ok=got == rb.want(s))
        if got != rb.want(s): raise rb.Stop(f"hash wrong: {p}")
    if name == "4-A":
        q = f"{d}/models/manifests/registry.ollama.ai/library/qwen4/35b-a3b"; os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copyfile(f"{rb.OA}/manifest.json", q)
    else: rb.extras(name, d)
    base, fast = BASE[name]; _, env = serve(st, rb.newdir(f"create-{name}"))
    try:
        for b, m in ((4096, fast), (2048, fast + "-2048")):
            mf = f"{ROOT}/Modelfile.{m}"; open(mf, "w").write(FAST.format(base, b))
            for a in (["create", m, "-f", mf], ["show", "--modelfile", m], ["show", "--parameters", m]):
                r = subprocess.run([rb.OLLAMA, *a], env=env, capture_output=True, text=True, timeout=1800); rb.rec("create", model=m, cmd=a, code=r.returncode, out="\n".join(l for l in r.stdout.splitlines() if not l.startswith(("LICENSE", " ")))[:1500], err=r.stderr[-300:])
                if r.returncode: raise rb.Stop(f"{a} failed: {r.stderr[-200:]}")
    finally: rb.stop_engine()
    rb.mark(f"prep-{name}"); rb.log(name, "ready,", round(rb.free() / rb.GIB, 1), "GiB free"); return st
def oom(tag):
    import glob
    return any(re.search(r"out of memory|failed to allocate|unable to allocate", open(f, errors="replace").read(), re.I) for f in glob.glob(f"{rb.OUT}/logs/{tag}-[0-9]*/engine.log"))
def arm(stage, a, lengths):
    on = a == "R0"; s = "on" if on else "off"; bad = False
    if a not in ("R0", "A2c"):
        try: rb.gate(stage, a)
        except (rb.Stop, rb.Skip): raise
        except Exception as e: rb.log("ERROR gate", a, repr(e)[:300]); rb.rec("errors", tag=f"{a}-gate", error=repr(e)[:600], oom=oom(f"{a}-gate")); bad = True
    for n, t in [c for c in client.order(a, s) if c[0] in lengths]:
        if bad: break
        for rerun in (False, True):
            tag = f"{a}-{s}-{n}-{t}" + ("-rerun" if rerun else "")
            if rb.done(tag): continue
            try: r = rb.with_server(stage, a, on, tag, lambda: client.cell("ollama", rb.CUR["url"], rb.CUR["model"], a, s, n, t, None))
            except (rb.Stop, rb.Skip): raise
            except Exception as e:
                o = oom(tag); rb.log("ERROR", tag, repr(e)[:300], "out of memory" if o else ""); rb.rec("errors", tag=tag, error=repr(e)[:600], oom=o); rb.mark(tag, error=True); bad = bad or o; break
            rb.rec("cells", rerun=rerun, **{k: v for k, v in r.items() if k != "time"}); rb.mark(tag)
            sp = max(max(x[k] for x in r["scored"]) / min(x[k] for x in r["scored"]) for k in ("decode", "prefill")); rb.log(tag, "done, warm-ups", r["warmups"], "settled", r["settled"], "short", r["short"])
            if sp <= 1.10: break
    if bad and a in ("R2", "R3"): rb.log(a, "ran out of memory at 4096: the arm runs at 2048"); arm(stage, a + "-2048", lengths)
def park(name):
    os.makedirs(HOLD, exist_ok=True); shutil.move(f"{NV}/{name}", f"{HOLD}/{name}"); rb.log("moved", name, "to the hard drive")
def main(w):
    rb.OUT = f"{ROOT}/{'smoke' if w in ('smoke', 'copy') else 'out'}"; os.makedirs(f"{rb.OUT}/logs", exist_ok=True); rb.PROMPTS = json.load(open(f"{rb.HERE}/prompts.json"))
    rb.SAMP = rb.Sampler(); rb.SAMP.start(); time.sleep(3)
    try:
        if w == "copy": prepare("4-A")
        elif w == "smoke":
            st = prepare("4-A")
            for a in ("R0", "R1", "R2"):
                r = rb.with_server(st, a, a == "R0", f"smoke-{a}", lambda: client.ask("ollama", URL, MODEL[a], rb.text(4096, "prose", "smoke", a), 16, "on" if a == "R0" else "off")); rb.log("smoke", a, "answered, prompt tokens", r["usage"]["prompt_tokens"])
        else:
            if not rb.done("prep-4-A"): shutil.copyfile(f"{ROOT}/smoke/done.jsonl", f"{rb.OUT}/done.jsonl")
            rb.log("RUN START"); rb.rec("rig", state=rb.state(), kernel=os.uname().release, smi=subprocess.check_output(["nvidia-smi", "--query-gpu=name,driver_version,power.limit", "--format=csv,noheader"], text=True).strip())
            st = prepare("4-A"); [arm(st, a, (4096, 16384)) for a in ("R0", "R1", "R2")]; park("4-A")
            st = prepare("3-A2"); arm(st, "A2c", (4096,)); arm(st, "R3", (4096, 16384)); park("3-A2"); rb.log("RUN COMPLETE")
    except (rb.Stop, rb.Skip) as e: rb.log("STOPPED:", e); open(f"{rb.OUT}/STOPPED", "a").write(str(e) + "\n")
    finally: rb.stop_engine(); rb.SAMP.smi.terminate()
if __name__ == "__main__": main(sys.argv[1])
