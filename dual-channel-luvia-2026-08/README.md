# One RAM stick vs two: CPU inference on luvia (2026-08-07 and 2026-08-10/11)

Copied from luvia (`~/llm_bench/`) on 2026-12-27, unedited.

**Machine:** luvia, a ThinkCentre M710q, i7-6700T, CPU only. Before: one 8 GB DDR4 SODIMM. After: two (16 GB), both at 2133 MT/s. Only the memory changed.
**Software:** `llama-bench`, llama.cpp build `3653e6d6d` (b10326), `-t 4 -p 512 -n 128 -r 3`, Q4_K_M files. The 2- and 3-thread sweep used `-r 2`.

| File | What |
|---|---|
| `luvia_results.txt` | one stick, 2026-08-07 |
| `luvia_results_dual.txt` | two sticks, 2026-08-11 UTC |
| `luvia_bench.sh` | the script used for both |

| Model | One stick | Two sticks | Change against one stick |
|---|---:|---:|---:|
| gemma-3-1b | 18.20 | 27.75 | +52.5% |
| smollm3-3b | 7.72 | 12.22 | +58.4% |
| llama-3.2-3b | 7.36 | 11.59 | +57.5% |
| gemma-3-4b | 5.89 | 9.15 | +55.4% |

Generation speed in tokens per second. The mean change is +55.9%. Prompt reading changed by +0.4% to +1.8%.
