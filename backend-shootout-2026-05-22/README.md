# llama.cpp, ik_llama.cpp and BeeLlama on Qwen 3.6-27B, RTX 3090, 2026-05-22

The original result files, copied into the repo on 2026-12-31 from the Desktop on Miu. Nothing was edited. Nine prompts from am17an's script, one run each, `n_predict=192`, temperature 0, seed 42.

| File | Mean tok/s | Total time |
|---|---:|---:|
| 2026-05-22 mainline | 40.16 | 37.22 s |
| 2026-05-22 ik_llama (MTP) | 74.07 | 22.38 s |
| 2026-05-22 beellama (DFlash) | 73.31 | 23.00 s |
| 2026-05-25 beellama v0.2.0 (DFlash) | 75.43 | 23.82 s |

The ik_llama file has no draft counts: its server didn't report them in the reply. That run's server log, kept on Miu and not copied here, adds up to 868 accepted of 976 drafted. The article says 868 of 981; the difference of 5 is unexplained.
