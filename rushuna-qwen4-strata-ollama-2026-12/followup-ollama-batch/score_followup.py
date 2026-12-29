#!/usr/bin/env python3
"""Scores ./out by PLAN.md, with ../analysis/score_bench.py's own functions. Prints only."""
import contextlib, glob, io, json, os, re, runpy, statistics as st
H = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path(H + "/../analysis/score_bench.py")
C, val, verdict, perm, holm, counts, ratio, reps = (g[k] for k in ("C", "val", "verdict", "perm", "holm", "counts", "ratio", "reps"))
rows = [json.loads(l) for l in open(H + "/out/cells.jsonl")]
for c in rows: C[(c["arm"], "off", c["length"], c["text"], c["rerun"])] = c      # R0 has drafting on; its key says off only so the shared functions find it
arms = [a for a in ("R0", "R1", "R2", "R2-2048", "A2c", "R3", "R3-2048") if any(c["arm"] == a for c in rows)]
print("Read / write, tokens a second: median of 5, geometric mean of prose and code; [slowest-fastest repeat, prose | code]")
rng = lambda a, n, k: " | ".join(f"{min(reps(a,'off',n,t,k)):.1f}-{max(reps(a,'off',n,t,k)):.1f}" for t in ("prose", "code"))
for a in arms + ["A2", "C"]:
    for n in (4096, 16384):
        if (a, "off", n, "prose", False) in C and (a, "off", n, "code", False) in C: print(f"  {a:8} {n:5}: read {val(a,'prefill',n):6.0f} [{rng(a,n,'prefill')}]  write {val(a,'decode',n):5.1f} [{rng(a,n,'decode')}]")
print("Reruns:", [(c["arm"], c["length"], c["text"]) for c in rows if c["rerun"]], " never settled:", [(c["arm"], c["length"], c["text"], c["rerun"]) for c in rows if not c["settled"]], " under 256 tokens:", [(c["arm"], c["length"], c["text"]) for c in rows if c["short"]])
fin = lambda a: a if a in arms else a + "-2048"; r2, r3 = fin("R2"), fin("R3")
chk = {k: ratio("A2c", "A2", k) for k in ("prefill", "decode")}; print("A2c / A2 at 4,096:", {k: round(v, 3) for k, v in chk.items()}, "within 5%:", all(max(v, 1 / v) <= 1.05 for v in chk.values()))
F = [(a, b, k, n) for a, b in (("R1", "R0"), (r2, "R1"), (r3, "A2"), (r3, "C")) for n in (4096, 16384) for k in ("prefill", "decode")]; ps = [perm(*f) for f in F]
print(f"Pairs: 4, comparisons: {len(F)}, Holm over all")
for f, p, h in zip(F, ps, holm(ps)): print(f"  {f[0]}/{f[1]} {f[2]:7} {f[3]:5}: {verdict(*f):24} p {p:.5f} corrected {h:.5f}")
print("Not in the plan's pairs: R0 against the bench's A drafting on:", {k: round(val("R0", k) / val("A", k, 4096, "on"), 3) for k in ("prefill", "decode")}, " R1 against A drafting off, no reader:", {k: round(ratio("R1", "A", k), 3) for k in ("prefill", "decode")})
P = [("Q1", ratio("R1", "R0", "decode") >= 1.15), ("Q2", r2 == "R2" and r3 == "R3"), ("Q3", ratio(r2, "R1", "prefill") >= 2 and ratio(r2, "R1", "prefill", 16384) > ratio(r2, "R1", "prefill")),
     ("Q4", .9 <= ratio(r2, "R1", "decode") < 1), ("Q5", ratio(r3, "C", "prefill") >= .85 and ratio(r3, "C", "prefill") <= 1 / .85), ("Q6", max(ratio(r3, "A2", "decode"), 1 / ratio(r3, "A2", "decode")) < 1.10)]
print("Predictions:", {n: "HELD" if ok else "MISSED" for n, ok in P})
print("From each arm's logs")
for a in arms:
    seen = set()
    for f in sorted(glob.glob(f"{H}/out/logs/{a}-o*-*/engine.log")):
        t = open(f, errors="replace").read(); cmd = re.search(r'msg="starting llama-server" cmd="([^"]+)', t)[1]; m = [float(x) for x in re.findall(r"CPU_Mapped model buffer size = +([\d.]+)", t)]; gp = [float(x) for x in re.findall(r"CUDA0 model buffer size = +([\d.]+)", t)]
        big = max(m); ram = sum(m) - big; b = re.search(r"-b (\d+) -ub (\d+)", cmd); cb = max(float(x) for x in re.findall(r"CUDA0 compute buffer size = +([\d.]+)", t))
        seen.add((f"-b {b[1]} -ub {b[2]}", "drafting " + ("on" if "--spec-type" in cmd else "off"), "reader " + ("loaded" if "--mmproj" in cmd else "none"), f"card {sum(gp):.0f} MiB", f"system RAM {ram*1048576/1e9:.1f} GB", f"table {big:.0f} MiB", f"buffer {cb:.0f} MiB", f"starts {t.count('starting llama-server')}"))
    for s in sorted(seen): print(f"  {a:8}", ", ".join(s))
sv = [json.loads(l) for l in open(H + "/out/servers.jsonl")]
for a in arms: print(f"  {a:8} peak VRAM {max(x['peak']['vram_mib'] for x in sv if x['arm']==a):.0f} MiB, swap used at most {max(x['peak']['swap_used_mib'] for x in sv if x['arm']==a)} MiB, PCIe {max(x['peak']['pcie'] for x in sv if x['arm']==a)}")
for n in ("gate", "errors"):
    if os.path.exists(f"{H}/out/{n}.jsonl"): print(n, [{k: v for k, v in json.loads(l).items() if k != "time"} for l in open(f"{H}/out/{n}.jsonl")])
