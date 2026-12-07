#!/usr/bin/env python3
"""G4 / G11 3a: vet_gguf.py on the 11 canonical GGUFs on Rushuna, before any load.
Pass 1: vet_gguf.py --no-template --compare-hash <table sha256> <file>  (findings, trailing bytes, sha256)
Pass 2: vet_gguf.py --no-hash <file>                                    (template text, for the record)
Writes vet-gguf-<date>.jsonl (one line per file) and vet-gguf-<date>.txt (full output of both passes).
Run with the vet venv's python: /mnt/llmdata/transfer/vet-venv/bin/python vet_all.py
"""
import json, os, re, subprocess, sys, time
D = os.path.dirname(os.path.abspath(__file__))
CANON = "/mnt/llmdata/LLM_repo/video-gen-2026-12"
VET = "/mnt/llmdata/transfer/vet_gguf.py"
rows = [r for r in json.load(open(os.path.join(D, "manifest.json"))) if r["path"].endswith(".gguf")]
assert len(rows) == 11, len(rows)
day = time.strftime("%F")
jl = open(os.path.join(D, f"vet-gguf-{day}.jsonl"), "a"); tx = open(os.path.join(D, f"vet-gguf-{day}.txt"), "a")
bad = []
for r in rows:
    f = f"{CANON}/{r['repo']}/{r['path']}"
    out = {}
    for name, args in (("pass1", ["--no-template", "--compare-hash", r["sha256"], f]), ("pass2", ["--no-hash", f])):
        t0 = time.time()
        p = subprocess.run([sys.executable, VET] + args, capture_output=True, text=True)
        tx.write(f"===== #{r['row']} {name} exit={p.returncode} {' '.join(args)}\n{p.stdout}{p.stderr}\n"); tx.flush()
        out[name] = (p.returncode, p.stdout + p.stderr, round(time.time() - t0, 1))
    rc, text, secs = out["pass1"]
    shas = re.findall(r"\b[0-9a-f]{64}\b", text)
    rec = {"row": r["row"], "file": f"{r['repo']}/{r['path']}", "exit": rc, "pass2_exit": out["pass2"][0],
           "want_sha256": r["sha256"], "sha256_seen": sorted(set(shas)), "seconds": secs,
           "findings": [l.strip() for l in text.splitlines() if re.search(r"(?i)flag|warn|trailing|mismatch|suspicious", l)],
           "vet_gguf_sha256": "4a3b605d97a3c54c85b5cca8d3c92b3bc3e13535e632e7a746b7c6d62f606ef7",
           "host": os.uname().nodename, "time": time.strftime("%FT%T%z")}
    jl.write(json.dumps(rec) + "\n"); jl.flush()
    print(f"#{r['row']} exit={rc} pass2={out['pass2'][0]} {secs}s {rec['file']}", flush=True)
    if rc != 0:
        bad.append(r["row"])
print("DONE vet clean=", 11 - len(bad), "flagged_or_unparseable=", bad, flush=True)
sys.exit(1 if bad else 0)
