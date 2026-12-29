# Ollama with `num_batch 4096`: results

Run on Rushuna 2026-12-28, 20:56 to 22:22 PT (raw times are UTC), by `PLAN.md`, committed before the first timed run (89281da6; scorer 99b0e0e8). A follow-up to the main bench, planned after its results were known.

| Arm | Read 4K | Read 16K | Write 4K | Write 16K | `-b` / `-ub` | Drafting | Picture reader | In system RAM |
|---|---:|---:|---:|---:|---|---|---|---:|
| R0 as installed | 370 | 364 | 27.1 | 24.8 | 512 / 512 | on | loaded | 13.0 GB |
| R1 drafting off | 405 | 403 | 35.4 | 35.2 | 512 / 512 | off | loaded | 12.3 GB |
| R2 the Modelfile | 1,335 | 1,343 | 34.0 | 33.5 | 4096 / 4096 | off | loaded | 13.4 GB |
| R3 UD-Q4_K_M, `num_batch 4096` | 1,324 | 1,327 | 30.5 | 30.2 | 4096 / 4096 | off | none | 14.0 GB |
| A2c, the check | 390 | | 31.7 | | 512 / 512 | off | none | 13.0 GB |

Tokens a second, median of five, geometric mean of prose and code. The lookup table isn't counted in system RAM. Full output with ranges: `score.txt`.

- **Drafting (R0 to R1):** turning it off writes 1.31x as fast at 4K and 1.42x at 16K. Reading is 1.10x (just under the rule) and 1.11x (counts).
- **Batch size (R1 to R2):** reads 3.30x as fast at 4K and 3.33x at 16K. Writing is 0.96x and 0.95x, about the same by the 10% rule.
- **R3 against A2:** reads 3.39x and 3.44x, writes 0.96x. **Against tuned llama.cpp (C):** reads 1.06x and 1.02x, writes 0.94x, all about the same.
- **4096 never ran out of memory,** so 2048 wasn't needed. Swap didn't grow in any fit check.
- **The two evenings agree:** A2c is 1.000x and 0.993x of A2, and R0 is 1.002x and 0.999x of the bench's A with drafting on.
- **All six predictions held.** 4 pairs, 16 comparisons, Holm over all: every gap that counts passes (corrected p 0.0005).
- **Reruns:** R0 at 16K prose and 4K code, both over 10% spread. The first runs are scored, as planned. Every cell settled.
- **An unscored smoke test** ran after the plan was committed and before the timed run: one 16-token answer each from R0, R1 and R2, to check the settings.
- **Limits:** one card, one PC, one Ollama version. A2 and C are from the night before. No quality test, since the files are the same.
