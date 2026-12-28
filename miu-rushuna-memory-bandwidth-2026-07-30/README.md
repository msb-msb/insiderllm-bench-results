# Memory bandwidth of Miu and Rushuna, 2026-07-30

**Written up on the day. The raw output and the benchmark's source weren't kept.** This is the record behind the bandwidth
figures on `/guides/best-way-run-qwen-3-6-35b-moe-locally/` and the measured column on `/guides/why-local-llm-slow/`.
The figures below are copied from the rig document written that evening (file dated 2026-07-30 21:43, committed 2026-08-04
in `9ce65e39`).

STREAM-style kernels, the same source compiled on both machines, 320 MB arrays, best of 8 runs.

| | Miu | Rushuna |
|---|---|---|
| CPU | i7-8086K, 6 cores | i7-7700, 4 cores |
| RAM | 4 x 16 GB DDR4-2667, dual channel | 4 x 8 GB DDR4-2133, dual channel |
| GPU at the time | RTX 3090 | RTX 3060 12GB |

Read bandwidth, GB/s:

| Threads | Miu | Rushuna |
|---|---:|---:|
| 1 | 8.30 | 7.96 |
| 2 | 16.10 | 15.43 |
| 4 | 29.67 | 26.60 |
| 6 | 32.02 | not run |
| 8 / 12 | **33.32** | **27.32** |

Triad, GB/s:

| Threads | Miu | Rushuna |
|---|---:|---:|
| 1 | 22.01 | 19.77 |
| 2 | 24.50 | 21.14 |
| 4 | 24.47 | 20.77 |
| 6 | 24.02 | not run |
| 8 / 12 | 23.00 | 20.08 |

What the page works out from these, for Qwen 3.6-35B-A3B at `-ncmoe 40` (19.569 GB of routed experts, 8 of 256 used, so
611.5 MB read per token):

| | Speed | Bandwidth used | Measured read | Share |
|---|---:|---:|---:|---:|
| Miu | 36.11 tok/s | 22.08 GB/s | 33.32 GB/s | 66.3% |
| Rushuna | 28.10 tok/s | 17.18 GB/s | 27.32 GB/s | 62.9% |

Miu can't be measured again in this state: the RTX 3090 has moved to another machine. Rushuna's bandwidth was measured again
on 2026-11-25 with a different program, in `rushuna-inkling2-mini-2026-11`.
