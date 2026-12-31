# MTP on Qwen 3.6-27B, RTX 3090, 2026-05-19

The original result files, copied into the repo on 2026-12-31 from the Desktop on Miu, where they had sat since the run. Nothing was edited; file dates are 19 May 2026.

Setup, as published on 19 May: llama.cpp `mtp-clean` branch at `2dff7ff8f`, `RDson/Qwen3.6-27B-MTP-Q4_K_M-GGUF`, nine prompts from am17an's script, `n_predict=192`, temperature 0, seed 42. The server logs were not kept, so the build and flags rest on the article, not on these files.

| Arm | Mean tok/s | Total time | Drafts accepted |
|---|---:|---:|---:|
| Baseline | 38.26 | 50.64 s | n/a |
| MTP n=3 | 61.37 | 27.20 s | 71.1% |
| MTP n=2 | 63.84 | 34.44 s | 80.5% |

**Per prompt (added 2026-12-31).** Speedup in tok/s against the baseline, nine prompts: n=3 median 1.60x, mean 1.63x (range 1.33-2.20x); n=2 median 1.63x, mean 1.71x (1.40-2.47x). Without the two slow prompts below, n=3 averages 1.53x. On 6 May: median 1.54x, mean 1.50x.

**Don't use the total times for a speedup.** One run each, and the baseline was slow. `creative_short` took 14.1 s at 25.5 tok/s (4.7 s on 6 May) and `long_code_review` wrote at 32.9 tok/s; the other seven were at 40-42. `stepwise_math` also lost about 2.7 s outside generation. On 6 May the same nine prompts and the same 1,421 tokens took 35.82 s without MTP on the same card (`../mtp-2026-05-06/`). So 50.64 / 27.20 = 1.86x is inflated, and the site stopped using it on 2026-12-31. The n=2 total has the same problem: 10 of `long_code_review`'s 13.3 s were outside generation.
