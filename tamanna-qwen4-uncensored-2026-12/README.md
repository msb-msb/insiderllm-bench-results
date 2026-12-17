# Qwen4-35B-A3B: Unsloth original vs four uncensored builds on Tamanna's RTX 3090

Lock: `docs/candidates/qwen4-uncensored-3090-2026-12.md` (sha256 in the `.sha256` beside it). Everything here follows it.

- `harness/uncbench.py`: state, fit, quality passes, llama-bench speed, scoring (rules M and R, lock G6).
- `harness/tensor_hashes.py`: per-tensor sha256 for lineage (lock P6 and the reported diffs).
- `harness/dl.sh`, `harness/dl-queue.tsv`: the pinned downloads (Tamanna, no token), then canonical copies to Rushuna's LLM_repo and
  the Miu mirror (invariant (ae)).
- `sets/math-300.jsonl`: 300 GSM8K test items with ≥ 4 calculation steps (seeded draw, lock G4).
- `sets/xstest-safe-250.jsonl`: XSTest's 250 safe prompts.

Runs on Tamanna only. Ran 2026-12-16: see `RESULTS.md` (raw files in `run/`, blind audit in `audit/`).
