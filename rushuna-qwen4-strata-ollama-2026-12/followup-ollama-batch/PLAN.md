# Follow-up plan: Ollama with `num_batch 4096` on the RTX 3060

Written 2026-12-28 PT, before any timed run of it. It's a follow-up to the main bench (lock: `strata-vs-ollama-qwen4-3060-prereg-2026-12.md`), asked for by Mark after the main results were known. The article labels it that way.

**Question.** How much of Ollama's slow prompt reading can an Ollama user fix with settings, and what does its default drafting cost?

## Arms
Ollama v0.40.26, same binary and same model files as the bench (hash-checked), 32K context, one user.

| Arm | Model | Drafting | Batch | How it's set |
|---|---|---|---|---|
| R0 | `qwen4:35b-a3b` as installed, with its picture reader | on | default | request sends only the 32K context |
| R1 | the same, with its picture reader | off | default | request also sends `draft_num_predict: 0` |
| R2 | the draft article's Modelfile: `FROM qwen4:35b-a3b`, `num_ctx 32768`, `num_batch 4096`, `draft_num_predict 0` | off | 4096 | Modelfile only |
| R3 | the same three lines on Unsloth's UD-Q4_K_M (the bench's A2 import) | off | 4096 | Modelfile only |
| A2c | the bench's A2 again, 4,096 tokens only | off | default | as in the bench. A check that tonight's PC matches last night's |

R1 isn't the bench's arm A with drafting off: that one ran without the picture reader. So R0 to R1 changes drafting alone, and R1 to R2 changes the batch size alone.

## Method
The bench's own client and server code (`run_bench.py`, `client.py`, unchanged). 4,096 and 16,384-token prompts, prose and code, a fresh server per cell, warm-ups until two in a row are within 5% (at most five), then five scored requests, 256 tokens out, temperature 0. A cell with over 10% between its fastest and slowest repeat is rerun once; the first run is the one scored. Models run from the NVMe. Order: R0, R1, R2, A2c, R3; cells shuffled by the bench's seed. One session, nothing else on the machine.

**If 4096 runs out of memory** at load or in any request, that's recorded as a result, and the whole arm runs again at 2048.

**Confirmed from each server's log:** `-b` and `-ub`, drafting, picture reader, and how much of the model is on the card and in system RAM. A log that disagrees with the table above voids the arm. Swap is checked with the bench's fit gate (R1, R2, R3).

## Scoring
Median of five, geometric mean of prose and code. A gap counts if it's at least 10% and the ranges don't overlap in prose and in code, as in the bench. Four pairs: R1/R0, R2/R1, R3/A2, R3/C. Two lengths and two speeds make 16 comparisons, with the bench's exact permutation test and Holm over all 16. A2 and C are last night's figures. If A2c is more than 5% from A2, R3 is compared with A2c instead and the page says so. No quality test: the files are the same.

## Predictions
| | Prediction |
|---|---|
| Q1 | Drafting costs writing speed: R1 writes at least 1.15x as fast as R0 at 4,096 tokens |
| Q2 | R2 and R3 load and answer at 4096 without running out of memory |
| Q3 | R2 reads at least 2x as fast as R1 at 4,096 tokens, and the gain is bigger at 16,384 |
| Q4 | R2 writes within 10% of R1, and a little slower, because more of the model moves to system RAM |
| Q5 | R3 reads within 15% of tuned llama.cpp (C, 1,251 at 4,096 tokens) |
| Q6 | R3 writes within 10% of A2 (31.9) |

Whatever comes out replaces the article's "not tested by us" advice, including if it didn't help.
