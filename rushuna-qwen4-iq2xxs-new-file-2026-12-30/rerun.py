#!/usr/bin/env python3
"""Rerun of the published 3060 IQ2_XXS setup on Unsloth's 2026-12-28 file, using the locked kit's own code, prompts, order and scoring.
Order: published setting (-ncmoe 5, 32K). If it fails, the kit's search for the lowest that works. Fit gate, then the eight drafting-off cells.
Then the lowest at 4K context. Last, a control: the old file at its published setting, 4,096-token cells only."""
import json, os, shutil, sys, time
KIT = "/home/user/qwen4-bench-2026-12/kit"; sys.path.insert(0, KIT)
import run_bench as R, client
ROOT = "/home/user/qwen4-iq2xxs-new-2026-12-30"; R.ROOT = ROOT; R.OUT = f"{ROOT}/out"
F = "Qwen4-35B-A3B-UD-IQ2_XXS-0000%d-of-00002.gguf"; NEW = "/mnt/llmdata/LLM_repo/unsloth-Qwen4-35B-A3B-GGUF-e1bd2361/" + F % 1
R.HASH[NEW] = "ec9685f94d5e0340e5a13c1064d6aaaf0b595fc7720ac4c2bc808fc5a5d5fa80"
os.makedirs(R.OUT + "/logs", exist_ok=True)
R.PROMPTS = json.load(open(f"{KIT}/prompts.json")); x = json.load(open(f"{KIT}/extra_prompts.json")); R.SANITY, R.SWEEP = x["sanity"], x["sweep-512"]
def stage(name, src):
    d = f"{ROOT}/stage/{name}"; os.makedirs(d, exist_ok=True)
    if name == "old": 
        if not os.path.exists(f"{d}/{F % 2}"): os.link(f"{ROOT}/stage/new/{F % 2}", f"{d}/{F % 2}")
    for p, s in ((f"{d}/{F % 1}", src),) + (((f"{d}/{F % 2}", R.TABLE),) if name == "new" else ()):
        if R.free() - os.path.getsize(s) < R.FLOOR: raise R.Stop("under 30 GiB")
        if not os.path.exists(p): shutil.copyfile(s, p + ".part"); os.rename(p + ".part", p)
        g = R.sha(p); R.rec("hashes", path=p, sha256=g, ok=g == R.want(s))
        if g != R.want(s): raise R.Stop("hash " + p)
    return {"name": name, "dir": d, "copies": [f"{d}/{F % 1}", f"{d}/{F % 2}"], "k": {}}
def published(st):
    """The published command: -ncmoe 5 at 32K, then the search's own two test prompts (4K and 16K)."""
    R.SAMP.label = "published-5"; R.SAMP.peak = {}
    try:
        R.start_llama(st, "published-ncmoe5", 32768, 5, False)
        for n in (4096, 16384): client.ask("llamacpp", R.CUR["url"], "x", R.text(n, "prose", "published", 5), 16, "off")
        r = dict(ok=True)
    except R.Stop: raise
    except Exception as e: r = dict(ok=False, error=repr(e)[:300])
    finally: R.stop_engine()
    R.rec("published", ncmoe=5, ctx=32768, peak=dict(R.SAMP.peak), **r); R.log("published -ncmoe 5:", r); return r["ok"]
R.SAMP = R.Sampler(); R.SAMP.start(); time.sleep(3)
try:
    R.clear_to_start("start"); new = stage("new", NEW); R.log("new file staged")
    ok = published(new); k = R.lowest(new, "F2", 32768, False)
    new["k"][("F2", False)] = 5 if ok and k <= 5 else k
    R.gate(new, "F2"); R.cells(new, "F2", False); R.lowest(new, "F2", 4096, False)
    main = R.OUT; R.OUT = f"{ROOT}/control-old"; os.makedirs(R.OUT + "/logs", exist_ok=True)
    old = stage("old", f"{R.UF}/{F % 1}"); old["k"][("F2", False)] = 5
    o = client.order; client.order = lambda *a: [c for c in o(*a) if c[0] == 4096]
    R.cells(old, "F2", False); R.log("ALL DONE")
except R.Stop as e: R.log("STOPPED", e)
finally: R.stop_engine(); R.SAMP.smi.terminate()
