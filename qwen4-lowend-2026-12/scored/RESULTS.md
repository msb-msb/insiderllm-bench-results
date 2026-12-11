# Low-end Qwen 4 scored results (2026-12-09)

Scored against `docs/candidates/qwen4-35b-a3b-lowend-2026-12.md`, commit `228d474e`, sha256 `9b53fc50…f2dc` (re-checked after the run).
Figures are llama-bench `avg_ts`, mean of 3 invocations (min..max), d=0 unless noted. Fit searches and the L-C36 load test are excluded.

## Arms (tok/s)

| Arm | tg128 | pp512 | tg128 at d=4096 |
|---|---|---|---|
| M-C36-c40 | 20.55 (20.44..20.64) | 120.07 | 19.91 |
| M-C36-c38 | does not fit (3 of 3 out of CUDA memory) | | |
| M-Q4-c40-lazy | 17.42 (17.38..17.45) | 113.55 | 16.82 |
| M-Q4-c40-ram | 17.50 (17.37..17.61) | 114.57 | 16.94 |
| M-IQ1-c40-lazy | 20.97 (19.67..21.71) | 114.93 | 19.58 |
| M-IQ1-c40-ram | 21.57 (20.18..22.45) | 116.10 | 21.32 |
| M-IQ1-fit (N=36; 34 failed) | 22.64 (22.32..23.04) | 116.83 | 21.07 |
| L-IQ1-lazy | 8.58 (8.54..8.61) | 33.88 | |
| L-IQ1-ram | 8.32 (8.28..8.35) | 32.33 | |
| L-Q4-lazy | 6.33 (6.28..6.36) | 27.55 | |
| L-C36 | 7.24 (7.09..7.52) | 33.56 | |
| U-IQ1-lazy | 5.75 (5.71..5.81) | 30.44 | |
| U-C36 | 2.31 (2.29..2.31) | 17.55 | |

## Predictions: 9 hit, 6 missed

| # | Measured | Band | Result |
|---|---|---|---|
| P-M1 | 20.55 tok/s | 19.5–24.5 | hit |
| P-M2 | 0.848 | 0.70–0.88 | hit |
| P-M3 | 1.203 | 1.45–2.20 | **miss, low** |
| P-M4 | 3,310–3,334 MiB; fits at `-ngl 99`, idle 295–331 MiB | 3,150–3,400 | hit |
| P-M5 | 2,364–2,382 MiB | 2,100–2,550 | hit |
| P-M6 | Q4 0.996, IQ1 0.972 | 0.95–1.03 | hit |
| P-M7 | Q4 0.991, IQ1 0.990 | 0.93–1.02 | hit |
| P-L1 | 8.58 tok/s | 8.0–13.5 | hit |
| P-L2 | 0.970 | 0.30–0.90 | **miss, high** |
| P-L3 | 7.24 tok/s | 0.8–4.0 | **miss, high** |
| P-L4 | 0.874 | 0.70–1.10 | hit |
| P-L5 | 1.185 | 2.5–15.0 | **miss, low** |
| P-U1 | 5.75 tok/s | 1.5–5.5 | **miss, high** |
| P-U2 | 2.31 tok/s | 0.3–2.0 | **miss, high** |
| P-U3 | 2.49 | 2.0–12.0 | hit |

## Notes

- No scored invocation was void. Lazy-line checks all passed. Watchdog and time box never fired.
- **Miu's swap** read 0 at the start gate and 418 MiB before the first scored invocation (after file hashing and warm-ups). Largest swap-out in a
  scored invocation: 10 MiB (void limit 1 GiB). Two warm-ups wrote 404 and 422 MiB; the gate doesn't cover warm-ups.
- **M-IQ1 c40 is noisy:** samples ran 18.80–22.51 within the pair, and the lazy and ram ranges overlap. P-M6's IQ1 ratio is a weak reading.
- luvia's control was copied while Miu had no invocation running (copy began 13:59:10; next Miu invocation 14:02:38 PST).
- L-C36's load test, from a cold page cache, read 2.81 tok/s (32 tokens, not scored).
