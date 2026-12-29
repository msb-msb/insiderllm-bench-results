#!/usr/bin/env python3
"""Scores the copy in ../raw/out by the locked G8 rules. Standard library only, runs no model output. Prints the results; --json writes score.json.
Part 1 is the lock. Part 2 (marked POST) was chosen after the data were opened."""
import json, math, os, statistics as st, sys
from itertools import combinations, product
H = os.path.dirname(os.path.abspath(__file__)); O = H + "/../raw/out/"
L = lambda n: [json.loads(l) for l in open(O + n + ".jsonl")]
C = {(c["arm"], c["set"], c["length"], c["text"], c["rerun"]): c for c in L("cells")}
gm = lambda *x: math.exp(st.mean(map(math.log, x)))
def cell(a, s, n, t): return C.get((a, s, n, t, False))
def reps(a, s, n, t, k): return [x[k] for x in cell(a, s, n, t)["scored"]]
def val(a, k, n=4096, s="off"):
    if not cell(a, s, n, "prose") or not cell(a, s, n, "code"): return None
    return gm(st.median(reps(a, s, n, "prose", k)), st.median(reps(a, s, n, "code", k)))
def apart(a, b, k, n=4096, s="off"):
    """Ranges don't overlap, in prose and in code, in the same direction."""
    d = set()
    for t in ("prose", "code"):
        x, y = reps(a, s, n, t, k), reps(b, s, n, t, k); d.add(1 if min(x) > max(y) else -1 if max(x) < min(y) else 0)
    return len(d) == 1 and 0 not in d
def ratio(a, b, k, n=4096, s="off"): return val(a, k, n, s) / val(b, k, n, s)
def counts(a, b, k, n=4096, s="off"):
    r = ratio(a, b, k, n, s); return max(r, 1 / r) >= 1.10 and apart(a, b, k, n, s)
def verdict(a, b, k, n=4096, s="off"): return f"{ratio(a,b,k,n,s):.3f} {'counts' if counts(a,b,k,n,s) else 'about the same'}"
ARMS = ["A", "A2", "B", "C", "C-last", "D", "E3", "E2", "F3", "F2"]; J = {}
print("== PART 1: THE LOCK ==\nHeadline, 4,096 tokens, median of 5, geometric mean of prose and code; first request in brackets")
for s in ("off", "on"):
    for a in ARMS:
        v = {}
        for k in ("prefill", "decode"):
            if val(a, k, 4096, s): v[k] = (val(a, k, 4096, s), gm(*(cell(a, s, 4096, t)["first"][k] for t in ("prose", "code"))))
        if v: print(f"  {s:3} {a:6} prefill {v['prefill'][0]:7.0f} ({v['prefill'][1]:.0f})  decode {v['decode'][0]:5.1f} ({v['decode'][1]:.1f})"); J[f"{a}-{s}"] = v
print("All lengths, geometric mean of prose and code")
for s in ("off", "on"):
    for a in ARMS:
        r = [(n, val(a, "prefill", n, s), val(a, "decode", n, s)) for n in (128, 1024, 4096, 16384)]
        if any(x[1] for x in r): print(f"  {s:3} {a:6}", "  ".join(f"{n}: {p:.0f}/{d:.1f}" if p else f"{n}: crashed" for n, p, d in r)); J[f"lengths-{a}-{s}"] = r
print("C against C-last (within 5% on every headline figure)")
for k in ("prefill", "decode"):
    print(f"  {k}: geomean {ratio('C-last','C',k):.4f};", {t: round(st.median(reps("C-last", "off", 4096, t, k)) / st.median(reps("C", "off", 4096, t, k)), 4) for t in ("prose", "code")})
print("  every length and text, widest:", max(((abs(st.median(reps("C-last", "off", n, t, k)) / st.median(reps("C", "off", n, t, k)) - 1), k, n, t) for n in (128, 1024, 4096, 16384) for t in ("prose", "code") for k in ("prefill", "decode"))))
for k in ("prefill", "decode"):
    R = lambda a, b: ratio(a, b, k)
    for e, f in (("E3", "F3"), ("E2", "F2")):
        steps = {"A2/A": R("A2", "A"), "C/A2": R("C", "A2"), "D/C": R("D", "C"), f"{e}/D": R(e, "D")}; tot = R(e, "A")
        print(f"Split, {k}, {e}/A = {tot:.3f};", {x: f"{y:.3f}" for x, y in steps.items()}, "lowest step", f"{min(steps.values()):.3f}", "-> plain ratios, no percentages" if min(steps.values()) < .95 else "-> percentages")
        r1, r2, f1, f2 = R("D", "A2"), R("C", "A2") * R(e, f), R(e, "D"), R(f, "C")
        off = lambda x, y: max(x / y, y / x) - 1
        print(f"  engine for claim 2: route 1 D/A2 {r1:.3f}, route 2 (C/A2)x({e}/{f}) {r2:.3f}, apart {off(r1,r2):.1%}; file: {e}/D {f1:.3f}, {f}/C {f2:.3f}, apart {off(f1,f2):.1%}; Strata engine alone D/C {R('D','C'):.3f}, {e}/{f} {R(e,f):.3f}")
        print(f"  cross-check: {'INTERACT' if max(off(r1,r2), off(f1,f2)) > .15 else 'agrees'}; claim 2 test: route 1 {r1:.3f} > (A2/A)x({e}/D) {R('A2','A')*f1:.3f} {r1 > R('A2','A')*f1}; route 2 {r2:.3f} > (A2/A)x({f}/C) {R('A2','A')*f2:.3f} {r2 > R('A2','A')*f2}")
        t = sorted(steps.items(), key=lambda x: -x[1]); print(f"  largest cause {t[0][0]} {t[0][1]:.3f}, next {t[1][0]} {t[1][1]:.3f}, within 10%: {t[0][1]/t[1][1] < 1.10}")
        J[f"split-{k}-{e}"] = dict(steps=steps, total=tot, route1=r1, route2=r2, file1=f1, file2=f2)
    print(f"  C/B {verdict('C','B',k)}; 16K C/B {verdict('C','B',k,16384)}")
print("E3/A by length:", {k: {n: verdict("E3", "A", k, n) for n in (128, 1024, 4096, 16384)} for k in ("prefill", "decode")})
print("E2/E3 by length:", {k: {n: verdict("E2", "E3", k, n) for n in (128, 1024, 4096, 16384)} for k in ("prefill", "decode")})
print("F2/F3 by length:", {k: {n: verdict("F2", "F3", k, n) for n in (128, 1024, 4096, 16384)} for k in ("prefill", "decode")})
sw = L("sweep"); low = next(r for r in sw if r["arm"] == "C" and r["ctx"] == 32768 and r["lowest"]); p1 = st.median(x["decode"] for x in low["runs"]); kF2 = next(r["k"] for r in L("ncmoe") if r["key"] == "k-F2-4096-off")
def mcnemar(b, c): n = b + c; return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2**n) if n else 1.0
def holm(ps):
    o = sorted(range(len(ps)), key=lambda i: ps[i]); adj = [0] * len(ps); m = 0
    for r, i in enumerate(o): m = max(m, min(1, ps[i] * (len(ps) - r))); adj[i] = m
    return adj
Q = {json.loads(l)["file"][8:-6]: json.loads(json.loads(l)["out"]) for l in open(O + "scores.jsonl")}; T = {a: q["total"] for a, q in Q.items()}
D, K = (lambda a, b, n=4096: ratio(a, b, "decode", n)), (lambda a, b, n=4096: ratio(a, b, "prefill", n))
print("Predictions")
for n, x, ok in (("P1", f"{p1:.1f} tok/s at -ncmoe {low['ncmoe']}, band 30-37", 30 <= p1 <= 37), ("P2", f"C/B prefill 16K {K('C','B',16384):.3f}, needs 1.5", K("C", "B", 16384) >= 1.5), ("P3", f"D/C prefill 4K {K('D','C'):.3f}, needs 1.5", K("D", "C") >= 1.5),
    ("P4", f"decode E3/D {D('E3','D'):.3f} > D/C {D('D','C'):.3f}", D("E3", "D") > D("D", "C")), ("P5", f"prefill D/C {K('D','C'):.3f} > E3/D {K('E3','D'):.3f}", K("D", "C") > K("E3", "D")), ("P6", f"F2 lowest -ncmoe at 4K = {kF2}, needs 4 or less", kF2 <= 4),
    ("P7", f"C {T['C']}, E3 {T['E3']}, E2 {T['E2']}, F3 {T['F3']}, F2 {T['F2']}", all(T[a] < T["C"] for a in ("E3", "E2", "F3", "F2"))), ("P8", f"decode E2/E3 {[round(D('E2','E3',n),3) for n in (128,1024,4096,16384)]}, needs 1.10 at all four", all(D("E2", "E3", n) >= 1.1 for n in (128, 1024, 4096, 16384)))):
    print(f"  {n} {'HELD' if ok else 'MISSED'}: {x}"); J[n] = [ok, x]
print("Quality out of 60 (maths, Python):", {a: (q["total"], q["maths"], q["python"]) for a, q in Q.items()}, "missed:", {a: [i for i, v in q["items"].items() if not v] for a, q in Q.items()})
qp = ["D", "E3", "E2", "F3", "F2", "A"]; bc = [(sum(Q["C"]["items"][i] and not v for i, v in Q[a]["items"].items()), sum(v and not Q["C"]["items"][i] for i, v in Q[a]["items"].items())) for a in qp]
p = [mcnemar(*x) for x in bc]
for a, x, y, z in zip(qp, bc, p, holm(p)): print(f"  C against {a}: only C right {x[0]}, only {a} right {x[1]}, exact p {y:.4f}, Holm over {len(qp)} pairs {z:.4f}")
print("\n== PART 2: POST, chosen after seeing the data ==")
print("Speed pairs with a correction: exact permutation test on log speed, repeats swapped within prose and within code, 252 x 252 ways; Holm over all of them")
S = list(combinations(range(10), 5))
def perm(a, b, k, n):
    sums = []
    for t in ("prose", "code"):
        x = [math.log(v) for v in reps(a, "off", n, t, k) + reps(b, "off", n, t, k)]; tot = sum(x); sums.append([2 * sum(x[i] for i in s) - tot for s in S])
    ob = abs(sums[0][0] + sums[1][0]) - 1e-9; return sum(abs(u + v) >= ob for u, v in product(*sums)) / len(S)**2
P = [("E3", "A"), ("E2", "A"), ("A2", "A"), ("C", "A2"), ("D", "C"), ("E3", "D"), ("E2", "D"), ("D", "A2"), ("F3", "C"), ("F2", "C"), ("E3", "F3"), ("E2", "F2"), ("C", "B")]
F = [(a, b, k, 4096) for a, b in P for k in ("prefill", "decode")] + [(a, b, k, n) for a, b in (("E2", "E3"), ("F2", "F3")) for n in (128, 1024, 4096, 16384) for k in ("prefill", "decode") if not (n == 128 and k == "prefill")]
ps = [perm(*f) for f in F]; hs = holm(ps); print(f"  {len({f[:2] for f in F})} pairs of arms, {len(F)} comparisons")
for f, x, y in zip(F, ps, hs): print(f"  {f[0]:>2}/{f[1]:2} {f[2]:7} {f[3]:5}: {verdict(*f):26} p {x:.5f} corrected {y:.5f}"); J.setdefault("speed_pairs", []).append([*f, ratio(*f), counts(*f), x, y])
print("  counts under the lock but not after correction:", [f for f, y in zip(F, hs) if counts(*f) and y >= .05])
if "--json" in sys.argv: json.dump(J, open(H + "/score.json", "w"), indent=1)
