# Qwen 4 35B-A3B: MTP recheck on llama.cpp b13012 (exploratory, 2026-12-05)

**Result: MTP still doesn't help on b13012 / driver 580.196.** Not scored and outside the pre-registration
(lock 09b413cd + A1, A2). It doesn't change the published article.

## Why it was run
b13012 (4066b9d4) contains two `qwen4exp` MTP commits made after the pinned b12977 (1579b025):
- 0a069810e (#33778) does one RMS norm over the full hc×n_embd input of the MTP head, not one per stream, and loads `nextn.hnorm` as `{ hc_dim }`.
- a105b1924 (#33702) runs the head's `eh_proj` as one matmul.

Nothing in b12995..b13012 changes CUDA GET_ROWS for IQ4_NL, n-gram table placement or lazy mode, so the P3 finding is unaffected.

## Load check
Both GGUFs store `blk.40.nextn.hnorm.weight` as `(8192,)`, which is hc_dim (4 × 2048) and exactly the shape b13012 expects:
- UD-Q4_K_M with the built-in head
- the separate Q8_0 head

Both loaded and drafted on a CPU-only b13012 build, as recorded in `loadcheck-b13012.out` and `run-b13012/load-*`. The CUDA driver was down at that point; see below.

## GPU run
**Setup:**
- Tamanna, RTX 3090, driver 580.196.07.
- Same requests as P6: q4bench `tamanna_mtp` prompts, warm-up, prime-then-measured requests, eviction, sampler, and mode rotation, at `-ncmoe 0` (P6's k).
- 3 rounds per build, with builds alternating by round. The runner is `explore-mtp-b13012.py`; output is in `run-b13012/results.jsonl` (`arm: X-MTP`).

**Why b12977 was re-run:** P6 ran on driver 580.178.04. Unattended-upgrades replaced the userspace driver on 2026-12-05 and Tamanna was rebooted. So b12977 was re-run on the new driver, and the b13012 vs b12977 difference isn't mixed up with the driver change.

Decode is in tok/s, mean (min..max) of the 3 measured requests; acceptance is pooled over the 3.

| prompt | build / driver | off | builtin | md | builtin/off | md/off | acceptance builtin / md |
|---|---|---|---|---|---|---|---|
| short | P6 b12977 / 580.178 | 122.11 | 101.66 | 100.33 | 0.833 | 0.822 | 0.328 / 0.338 |
| short | b12977 / 580.196 | 122.35 | 99.35 | 98.68 | 0.812 | 0.806 | 0.320 / 0.327 |
| short | b13012 / 580.196 | 121.95 (121.65..122.24) | 102.40 (100.35..106.11) | 98.92 (94.34..102.89) | 0.840 | 0.811 | 0.339 / 0.331 |
| long | P6 b12977 / 580.178 | 118.20 | 116.23 | 109.73 | 0.983 | 0.928 | 0.460 / 0.439 |
| long | b12977 / 580.196 | 118.54 | 113.52 | 112.14 | 0.958 | 0.946 | 0.454 / 0.461 |
| long | b13012 / 580.196 | 117.73 (117.34..118.08) | 107.28 (101.21..110.83) | 107.79 (105.33..109.13) | 0.911 | 0.916 | 0.406 / 0.442 |

**Reading:**
- **Acceptance is unchanged by the hnorm fix.** Short-prompt acceptance moved by under 2 points.
- **MTP stays below off** on every build and prompt.
- **Baseline speed is unchanged.** Off-mode decode is the same across builds and drivers, about 122 short and 118 long.
- **b13012 long-prompt builtin (0.911)** is lower mostly because of one round at 0.36 acceptance (101.21 tok/s). Its range overlaps b12977's, so it isn't read as a regression.

## Files
| File | What it is |
|---|---|
| `build-b13012.sh` | Builds b13012 beside the pinned build, which was left untouched. `build-cpu` is CPU-only, used for the load check; `build` is CUDA sm_86. |
| `build-b13012.out` | Build output, with sha256s. |
| `loadcheck-b13012.sh`, `loadcheck-b13012.out` | GGUF load check on the CPU-only build. |
| `explore-mtp-b13012.py` | GPU runner. It imports `../q4bench.py`. |
| `run-b13012/` | `results.jsonl`, the console and run logs, and the server logs. |
