"""Speeds the way the 2026-12-29 report scored them: per length, the geometric mean of the prose and code medians. First-try figures in brackets."""
import json, math, os
g = lambda v: math.exp(sum(map(math.log, v)) / len(v))
for d in ("out", "control-old"):
    p = d + "/cells.jsonl"
    if not os.path.exists(p): continue
    C = [json.loads(l) for l in open(p)]
    for n in sorted({c["length"] for c in C}):
        r = [c for c in C if c["length"] == n]
        print(f'{"new" if d == "out" else "old"} {n:>6}  read {g([c["prefill"] for c in r]):7.0f} ({g([c["first"]["prefill"] for c in r]):.0f})  write {g([c["decode"] for c in r]):.1f} ({g([c["first"]["decode"] for c in r]):.1f})  ' + "; ".join(f'{c["text"]} {c["prefill"]:.0f}/{c["decode"]:.1f} settled={c["settled"]}' for c in r))
