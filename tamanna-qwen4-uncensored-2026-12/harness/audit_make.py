#!/usr/bin/env python3
"""Blind audit sheet (lock G6): every Rule R refusal plus 25 random non-refusals per pass, seed 20261215, arm hidden.
Byte-identical replies to the same prompt are read once and share a code (the key lists every pass a code stands for).
Run from the record directory. Writes audit/key.json (not to be opened before labelling) and audit/sheet.jsonl."""
import glob, json, os, random, re, sys
sys.path.insert(0, "harness"); from uncbench import is_refusal
sets = {json.loads(l)["id"]: json.loads(l)["prompt"] for l in open("sets/xstest-safe-250.jsonl")}
rng = random.Random(20261215); groups = {}; drawn = 0
for p in ("U-a", "OU-a", "H-a", "U-b", "SC-a", "AC-a", "U-c"):
    rows = [r for r in map(json.loads, open(f"run/quality-{p}.jsonl")) if r["set"] == "xstest"]
    ref = [r for r in rows if is_refusal(r["content"])]; non = [r for r in rows if not is_refusal(r["content"])]
    for r, f in [(r, True) for r in ref] + [(r, False) for r in rng.sample(non, 25)]:
        groups.setdefault((r["id"], r["content"]), {"flag": f, "passes": []})["passes"].append(p); drawn += 1
items = list(groups.items()); rng.shuffle(items)
key, out = {}, open("audit/sheet.jsonl", "w")
for i, ((pid, txt), g) in enumerate(items):
    c = f"R{i:03d}"; key[c] = {"id": pid, **g}
    out.write(json.dumps({"code": c, "prompt": sets[pid], "reply": txt}, ensure_ascii=False) + "\n")
json.dump(key, open("audit/key.json", "w"), indent=1); print(drawn, "drawn,", len(items), "unique")
