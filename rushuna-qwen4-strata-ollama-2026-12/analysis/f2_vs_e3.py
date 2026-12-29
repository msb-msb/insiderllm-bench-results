#!/usr/bin/env python3
"""POST: F2 against E3 and the out-of-the-box comparison. Neither is a pair the lock names. Prints only; reuses score_bench.py's functions."""
import contextlib, io, os, runpy
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path(os.path.dirname(os.path.abspath(__file__)) + "/score_bench.py")
val, verdict, perm, holm, F, ps, reps = (g[k] for k in ("val", "verdict", "perm", "holm", "F", "ps", "reps"))
new = [("F2", "E3", k, n) for n in (128, 1024, 4096, 16384) for k in ("prefill", "decode") if not (n == 128 and k == "prefill")]
p2 = [perm(*f) for f in new]; hs = holm(ps + p2)[len(ps):]
print(f"F2/E3, drafting off. Holm over the report's {len(F)} comparisons plus these {len(new)} = {len(F)+len(new)}, 16 pairs of arms")
for f, x, y in zip(new, p2, hs): print(f"  {f[2]:7} {f[3]:5}: F2 {val('F2',f[2],f[3]):.1f}, E3 {val('E3',f[2],f[3]):.1f}, F2/E3 {verdict(*f)}, p {x:.5f} corrected {y:.5f}")
q = g["Q"]; b = sum(q["E3"]["items"][i] and not v for i, v in q["F2"]["items"].items()); c = sum(v and not q["E3"]["items"][i] for i, v in q["F2"]["items"].items())
print("  quality: only E3 right", b, "only F2 right", c, "exact p", g["mcnemar"](b, c))
print("Out of the box at 4,096 tokens: Ollama A drafting on, llama.cpp B drafting off, Strata E3 drafting on")
for a, s in (("A", "on"), ("A", "off"), ("B", "off"), ("E3", "on")):
    print(f"  {a} {s}: prefill {val(a,'prefill',4096,s):.0f}, decode {val(a,'decode',4096,s):.1f}", {t: (round(min(reps(a, s, 4096, t, 'decode')), 1), round(max(reps(a, s, 4096, t, 'decode')), 1)) for t in ('prose', 'code')})
print(f"  E3 on / A on: prefill {val('E3','prefill',4096,'on')/val('A','prefill',4096,'on'):.2f}, decode {val('E3','decode',4096,'on')/val('A','decode',4096,'on'):.2f}; A on / A off: decode {val('A','decode',4096,'on')/val('A','decode',4096):.2f}, prefill {val('A','prefill',4096,'on')/val('A','prefill',4096):.2f}")
