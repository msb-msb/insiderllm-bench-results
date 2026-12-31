# MTP on Qwen 3.6-27B, RTX 3090, 2026-05-19

The original result files, copied into the repo on 2026-12-31 from the Desktop on Miu, where they had sat since the run. Nothing was edited; file dates are 19 May 2026.

Setup, as published on 19 May: llama.cpp `mtp-clean` branch at `2dff7ff8f`, `RDson/Qwen3.6-27B-MTP-Q4_K_M-GGUF`, nine prompts from am17an's script, `n_predict=192`, temperature 0, seed 42. The server logs were not kept, so the build and flags rest on the article, not on these files.

| Arm | Mean tok/s | Total time | Drafts accepted |
|---|---:|---:|---:|
| Baseline | 38.26 | 50.64 s | n/a |
| MTP n=3 | 61.37 | 27.20 s | 71.1% |
| MTP n=2 | 63.84 | 34.44 s | 80.5% |

**Read the total times with care.** One run each. Two baseline prompts ran slow: `creative_short` took 14.1 s at 25.5 tok/s and `long_code_review` ran at 32.9, while the other seven were at 40-42. On 6 May the same nine prompts and the same 1,421 tokens took 35.82 s without MTP on the same card (`../mtp-2026-05-06/`). So the 1.86x total-time figure (50.64 / 27.20) is inflated by a slow baseline. The mean, 1.60x, is less affected.
