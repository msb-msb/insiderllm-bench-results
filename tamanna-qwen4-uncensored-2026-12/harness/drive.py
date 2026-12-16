#!/usr/bin/env python3
"""Sequencer for the locked Qwen 4 uncensored run (docs/candidates/qwen4-uncensored-3090-2026-12.md, G7).
Written 2026-12-16 after the lock: it only calls uncbench.py in the G7 order and applies the G6 void/rerun rules.
Run from run/: python3 ../harness/drive.py
"""
import json, os, subprocess, sys, threading, time
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.getcwd()
def log(s):
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%S')} [drive] {s}"; print(line, flush=True)
    open("drive.log", "a").write(line + "\n")
def ub(*a): return subprocess.run([sys.executable, f"{H}/uncbench.py", *map(str, a)]).returncode
def aptwatch():   # any package job seen, every 5 s (G6 void rule)
    while True:
        o = subprocess.run("pgrep -ax 'apt|apt-get|dpkg|unattended-upgr|apt.systemd.dai'", shell=True, capture_output=True, text=True).stdout.strip()
        if o: open("apt-seen.log", "a").write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {o!r}\n")
        time.sleep(5)
def apt_n(): return sum(1 for _ in open("apt-seen.log")) if os.path.exists("apt-seen.log") else 0
def quality(arm, p):
    for tag in (p, p + "r"):
        n = apt_n(); rc = ub("quality", arm, tag); f = f"quality-{arm}-{tag}.jsonl"
        rows = sum(1 for _ in open(f)) if os.path.exists(f) else 0
        if rc == 0 and rows == 550 and apt_n() == n: return True
        log(f"VOID quality {arm}-{tag} rc={rc} rows={rows} apt={apt_n()-n}")
        if os.path.exists(f): os.rename(f, f"void-{f}")
    log(f"FAILED TWICE quality {arm}-{p}"); return False
def speed(arm, k, tag):
    for t in (tag, tag + "-r"):
        n = apt_n(); ub("speed", arm, k, t)
        L = open("speed.jsonl").read().splitlines(); r = json.loads(L[-1]); why = []
        if r["rc"] != 0 or len(r["rows"]) != 2: why.append("rc/rows")
        if any(x["stddev_ts"] > 0.05 * x["avg_ts"] for x in r["rows"]): why.append("stddev>5%")
        if 4 not in r["pcie_gen_seen"] or 16 not in r["pcie_width_seen"]: why.append("pcie")
        if apt_n() != n: why.append("apt")
        if not why: return
        log(f"VOID speed {arm} k={k} {t}: {why}")
        open("speed-void.jsonl", "a").write(L[-1] + "\n"); open("speed.jsonl", "w").write("".join(x + "\n" for x in L[:-1]))
    log(f"FAILED TWICE speed {arm} k={k} {tag}")
if os.path.exists("drive.log"): sys.exit("already driven")
threading.Thread(target=aptwatch, daemon=True).start()
log("START"); ub("state")
for a in ("U", "SC", "OU", "H", "AC"):
    if ub("fit", a): log(f"NO FIT {a}"); sys.exit(1)
fits = {a: v["ncmoe"] for a, v in json.load(open("fits.json")).items()}; log(f"FITS {fits}")
for a, p in (("U","a"),("OU","a"),("H","a"),("U","b"),("SC","a"),("AC","a"),("U","c")):
    log(f"quality {a}-{p} ok={quality(a, p)}")
ub("state")
order = ["U", "OU", "H", "SC", "AC"]; reps = (order, order[::-1], order)
for i, o in enumerate(reps, 1):
    for a in o: speed(a, fits[a], f"own-{i}")
K = max(fits.values())
if K > 0:
    for i, o in enumerate(reps, 1):
        for a in o: speed(a, K, f"common-{i}")
ub("state"); log(f"score rc={ub('score')}"); log("DONE")
