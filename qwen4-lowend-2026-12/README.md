# Qwen4-35B-A3B on low-end hardware (GTX 1650 4 GB, luvia, uncho): preparation and load tests

Pre-registration **LOCKED 2026-12-09** (no scored invocation yet): `docs/candidates/qwen4-35b-a3b-lowend-2026-12.md`.

So far this holds:
- `miu-copy/`: the working copies on Miu's NVMe (`~/bench-models/qwen4-lowend-2026-12/`), copied 2026-12-07 from the LLM_repo mirror
  on Miu. They are sha256-checked against the repo's `SHA256SUMS` (`COPY_VERIFIED`), per invariant (ae). The IQ1_S shard 2 is a symlink
  to the byte-identical Q4 shard 2 (the n-gram table), as the repo README says.
- `active_bytes.py`, `active-bytes.txt`: per-token read bytes from the GGUF headers. Dense tensors are read every token; routed experts
  count at 8/256; `token_embd` and the n-gram table are row lookups; the MTP layer is excluded. These are the basis of the draft's speed
  bands.
- `miu/` (2026-12-08): the Miu build at `1579b025` for sm_75 (`build-miu.sh`, `build-miu.out`, cmake/build logs) and the G11 load tests
  (`loadtest-miu.py`, `loadtest/`: run.log, results.jsonl, stderr per arm). The tests are not scored.
- `cpu/` (2026-12-09): the CPU builds at `1579b025` and the G11 load tests on luvia and uncho (`loadtest-cpu.py`, results per rig). Not scored.
- `harness/` (2026-12-09): the scored-run harness (`lowbench.py`, runs on each rig), the Miu-side stager for luvia's control (G7 steps 3-4) and Miu's user services.
