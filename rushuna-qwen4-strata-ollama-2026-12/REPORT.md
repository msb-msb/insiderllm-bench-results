# Qwen 4 35B-A3B on an RTX 3060: Ollama, llama.cpp and Strata, scored

**HELD: not public until Mark says.** Scored on Miu on 2026-12-28 from a copy of Rushuna's raw results, by the locked rules (`bbc924f7`).
Part 1 is the lock. Part 2 lists every choice made after the data were opened.

**Checks before scoring:** the pre-registration still has its locked sha256 (`3049bab6...`). The kit matches the lock commit in git, and its
files match on Rushuna and Miu. All 862 raw files have the same sha256 on both machines (`SHA256SUMS-rushuna`).

**When it ran:** 2026-12-27 19:29:29 PT to 2026-12-28 04:22:08 PT, 8 h 53 min. Rushuna's clock and `run.log` are in UTC, so "12:22" in the log is 04:22 in
the morning, Pacific. The lock's estimate was 21 to 22 hours.

# Part 1: by the locked rules

## Every arm

Speeds are tokens per second at the headline cell: 4,096-token prompt, median of 5, geometric mean of prose and code. "First" is the first request on a fresh server.

| Arm | Engine and file | Prefill, drafting off (first) | Decode, drafting off (first) | Prefill, on | Decode, on | Quality of 60 | Fits cleanly? |
|---|---|---:|---:|---:|---:|---:|---|
| A | Ollama, its default file | 429 (403) | 37.0 (36.5) | 369 | 27.1 | 58 | yes |
| A2 | Ollama, UD-Q4_K_M | 390 (374) | 31.9 (31.7) | no such run | no such run | not planned | yes |
| B | llama.cpp defaults, UD-Q4_K_M | 383 (379) | 32.3 (32.4) | 346 | 34.2 | not planned | yes |
| C | llama.cpp tuned, UD-Q4_K_M | 1,251 (1,189) | 32.4 (32.2) | 1,181 | 34.1 | 59 | yes |
| C, last | the drift check | 1,250 (1,193) | 32.0 (31.8) | not planned | not planned | not planned | yes |
| D | Strata, UD-Q4_K_M | 1,399 (1,332) | 68.9 (63.4) | 1,889 | 75.6 | 58 | **no** |
| E3 | Strata, Compact v3 | 1,484 (1,368) | 59.9 (55.0) | 2,003 | 83.6 | 59 | yes |
| E2 | Strata, Compact v2 | 1,441 (1,341) | 62.5 (61.6) | 1,908 | 89.9 | 54 | yes |
| F3 | llama.cpp tuned, UD-IQ2_M | 1,637 (1,521) | 35.5 (35.2) | 1,525 | 32.7 | 58 | yes |
| F2 | llama.cpp tuned, UD-IQ2_XXS | 1,986 (1,817) | 55.8 (55.0) | **crashed** | **crashed** | 58 | yes |

- **Drafting off is the comparison.** K/V is 16-bit in every arm and no picture reader is loaded.
- **Drafting on is each project's own setup, not like for like.** Strata uses 8-bit K/V there. E3, E2 and A load a picture reader. D only guesses from repeated text.
- **D is labelled "doesn't fit cleanly":** swap grew by 407 MiB in its fit gate, against a limit of 256.

**Other lengths, drafting off, prefill / decode.** The 128-token prefill is shown but supports no claim.

| Arm | 128 | 1,024 | 4,096 | 16,384 |
|---|---:|---:|---:|---:|
| A | 141 / 37.1 | 409 / 37.1 | 429 / 37.0 | 424 / 36.6 |
| A2 | 130 / 32.0 | 378 / 32.2 | 390 / 31.9 | 386 / 31.6 |
| B | 113 / 32.7 | 356 / 32.6 | 383 / 32.3 | 384 / 32.0 |
| C | 113 / 32.3 | 530 / 32.6 | 1,251 / 32.4 | 1,307 / 32.0 |
| D | 301 / 69.1 | 992 / 70.1 | 1,399 / 68.9 | 1,344 / 67.5 |
| E3 | 420 / 61.3 | 1,179 / 60.1 | 1,484 / 59.9 | 1,450 / 59.2 |
| E2 | 441 / 63.2 | 1,356 / 63.1 | 1,441 / 62.5 | 1,405 / 61.9 |
| F3 | 195 / 35.3 | 855 / 35.4 | 1,637 / 35.5 | 1,737 / 34.9 |
| F2 | 373 / 56.2 | 1,345 / 56.0 | 1,986 / 55.8 | 2,026 / 54.0 |

Drafting-on figures at every length, and the range of every cell, come from `analysis/score_bench.py`; its output is in `analysis/score.txt`.

## Where the difference comes from

One step, A2/A, is below 0.95 on both measures, so the lock allows **plain ratios and no percentages**.

| Step | Prefill | Decode |
|---|---:|---:|
| **E3/A: Strata with v3 against Ollama's default** | **3.46x** | **1.62x** |
| A2/A: Ollama's own file | 0.91x | 0.86x |
| C/A2: Ollama to tuned llama.cpp | **3.21x** | 1.01x |
| D/C: Strata's engine, on the same file | 1.12x | **2.13x** |
| E3/D: the smaller file, on Strata | 1.06x | 0.87x |

- **Largest cause:** for prefill, tuning llama.cpp. For decode, Strata's engine. Neither is within 10% of the next one.
- **The smaller file didn't speed up Strata's decode.** With v3 it was 0.87 times as fast as with the bigger UD-Q4_K_M.
- **What the flags are worth (C/B):** 3.27x on prefill at 4K, 3.41x at 16K, nothing on decode (1.00x).
- **E2/A, the second line:** 3.36x prefill, 1.69x decode.

**Claim 1 (Strata is much faster than Ollama on a 12 GB card):** measured at 3.46x for prefill and 1.62x for decode at 4K. Both count at every length.

**Claim 2 (the lead comes from the engine): the lock's answer is "engine and file size interact".** The two routes differ by more than 15%:

| | Route 1, on the big file | Route 2, on the small file (E3 and F3) | Apart |
|---|---:|---:|---:|
| Prefill: Ollama to Strata | 3.59x (D/A2) | 2.91x | 23% |
| Prefill: Strata's engine alone | 1.12x (D/C) | 0.91x (E3/F3) | |
| Decode: Ollama to Strata | 2.16x (D/A2) | 1.71x | 26% |
| Decode: Strata's engine alone | 2.13x (D/C) | 1.69x (E3/F3) | |
| Smaller file, prefill | 1.06x (E3/D) | 1.31x (F3/C) | 23% |
| Smaller file, decode | 0.87x (E3/D) | 1.10x (F3/C) | 26% |

- The claim's own inequality is met on both routes, for both measures, with v3. The cross-check still says the lead can't be split cleanly.
- With v2 (E2 and F2) the routes are 54% apart on prefill and 90% on decode, and the inequality fails on route 2 for decode.
- F3 is 4.4% smaller than v3 without the draft layer, which slightly favours llama.cpp. F2 is 1.0% smaller than v2.

**v3 against v2:** decode is about the same at all four lengths (v2 3% to 5% faster). Prefill is about the same at 4K and 16K. At 1,024 tokens v2 is 15% faster, which counts. There's no flip.

## Predictions

| # | Result | Measured | Needed |
|---|---|---|---|
| P1 | **Held** | C decodes at 32.2 tok/s (`-ncmoe 27`, 32K context) | 30 to 37 |
| P2 | **Held** | C prefills 16K 3.41x as fast as B | 1.5x |
| P3 | **Missed** | D prefills 4K 1.12x as fast as C | 1.5x |
| P4 | **Missed** | decode: smaller file 0.87x, engine 2.13x | file above engine |
| P5 | **Held** | prefill: engine 1.12x, smaller file 1.06x | engine above file |
| P6 | **Held** | F2 loads at 4K context with `-ncmoe 1` | 4 or less |
| P7 | **Missed** | C 59; E3 59, E2 54, F3 58, F2 58 | all four below C |
| P8 | **Missed** | v2/v3 decode 1.03, 1.05, 1.04, 1.05 | 1.10 at every length |

Four held, four missed. No prediction came out "can't tell" under its own rule. P5 is the weak one: see Part 2.

## The two C runs agree

The limit was 5%. Prefill differs by 0.1% and decode by 1.0% (1.4% on prose, 0.7% on code). The widest gap in any cell is 2.9%. **No rerun is called for.**

## D's sanity check

**D passed with 5 of 6, the minimum, so it stays in.** The one mismatch: C answered a question in a full sentence ("The capital of Australia is Canberra") and D in one word. D keeps its "doesn't fit cleanly" label.

## Quality: 60 items, one paired test per pair

| Pair | Only C right | Only the other right | Exact p | Corrected over 6 pairs |
|---|---:|---:|---:|---:|
| C and E2 | 5 | 0 | 0.063 | 0.375 |
| C and E3 | 0 | 0 | 1.0 | 1.0 |
| C and F3, C and F2, C and D, C and A | 1 each | 0 each | 1.0 | 1.0 |

**No quality loss can be claimed for any file.** v2 (E2) has the lowest score, but five items could be chance. One of its misses (P12) was cut off at the 1,024-token limit.

## Errors, reruns and departures

- **Two cells crashed:** F2 with drafting on, 4,096 tokens, prose and code. Both ran out of VRAM (`CUDA error: out of memory`, card at 11,907 MiB) at `-ncmoe 8`. The search had
  passed 4K and 16K prompts at that setting with 16 tokens out. By the lock, a crash is a result. It wasn't retried, so F2 has no drafting-on headline.
- **No timeouts, no stops, no skipped arms.** Loads that failed during the `-ncmoe` searches are part of the search.
- **Drafting off:** 80 of 80 cells ran and all settled. One was rerun for spread (D, 128 tokens, code; one reply had stopped at 77 tokens). The rerun was clean. No headline cell was rerun.
- **Drafting on:** 62 of 64 cells ran, 36 were rerun, and 33 reruns were still over 10% spread. The spread comes from how well guesses fit each text, so read those figures as rough.
- **Didn't settle after 5 warm-ups, all with drafting on:** C 4,096 code (a headline cell), D 1,024 code, A 1,024 code, E3 128 code, F3 128 code, E2 1,024 prose. Also three reruns: D, A and E2 at 1,024 code.
- **Drafting off made 0 guesses in every cell.** Prompt counts were exact everywhere, no prompt cache was used, and no reply contained thinking.
- **One departure from the plan:** the lock says each arm's row records K/V precision and the picture reader. The rows don't. Both are in the engine logs and start commands. I checked all 179 rows there, and they match the plan.
- **Disk:** never under 47.1 GiB free. All 26 copies matched their hashes. **Heat:** the card peaked at 64 C.

## Exact versions

| Engine | Version |
|---|---|
| llama.cpp | v1.2.0, commit `7b923e60` (start log), CUDA 12.8 |
| Strata app | v0.2.44 (`strata-control-0.1.96`), source `464a7bde8c67` |
| Strata engine | 0.1.94, CUDA 13; program sha256 `fbff104dc36a5ece...` at all 70 starts, the same for D, E3 and E2 |
| Ollama | v0.40.26 (`e26e8ad74e54`), its own bundled llama-server |
| System | driver 580.196.07, kernel 6.8.0-155, 170 W, PCIe 3.0 x16 |

| File | Used by | Repo and commit | sha256 |
|---|---|---|---|
| UD-Q4_K_M, shard 1 | A2, B, C, D | `unsloth/Qwen4-35B-A3B-GGUF`, downloaded at `400b9113`; same file at `3260a77d` | `d37d19099ff3c2ee...` |
| Lookup table, shard 2 | A2, B, C, D, F3, F2 | same repo, same file at `3260a77d` | `419b93856e79a6f2...` |
| UD-IQ2_M, shard 1 | F3 | same repo at `3260a77d` | `8d1e8959bfc6d831...` |
| UD-IQ2_XXS, shard 1 | F2 | same repo at `3260a77d`; **replaced since** | `a3279790ac5ed524...` |
| Compact v3 | E3 | Strata's repo at `7075570a` | `8719b8a8062958b2...` |
| Compact v2 | E2 | same | `57bd0ebba1813cbb...` |
| Table PLE-Q4, MTP, picture reader | E3, E2 | same | `2d98fe1c307fa804...`, `33251c4b0d37c7f1...`, `950cf1924f70cc70...` |
| `qwen4:35b-a3b` model, picture reader | A | Ollama's library, manifest `2590105c1e3f` | `daea797ee6a0390b...`, `fa3362663e3f003b...` |

Unsloth pushed its replacements at 06:15 PT on 12-28, **about two hours after this run ended**, not during it.

# Part 2: decided after seeing the data

1. **Correction for speed pairs.** The lock corrects nothing for speed: it asks for 10% or more and ranges that don't overlap. To follow rule (ak) I added an exact permutation test on the five repeats per text, with Holm over
   **15 pairs of arms and 40 comparisons**. Every gap that counts under the lock also passes (corrected p 0.0013). This only rules out noise between repeats: each cell's five repeats share one server start, on one PC.
2. **What "10% or more" means.** I divide the larger by the smaller. Measured against the larger instead, two gaps that count here would drop to "about the same": E3/F3 prefill (0.907) and E2/D decode (0.908). None that miss would be added.
3. **"Ranges don't overlap"** for a prose-and-code mean: I require it in both texts, in the same direction.
4. **Claim 2 has two rules that point different ways.** The inequality says "holds" (v3, both routes), the cross-check says "interact". The lock says that when the routes disagree, "the answer is" interact, so I report that.
5. **P5 held, but only just.** 1.12x against 1.06x, and the lock sets no margin. On the small-file route the order reverses (engine 0.91x, file 1.31x). I wouldn't build anything on it.
6. **Quality correction** covers six pairs: the four small files, plus D and A. The lock asks for an exact test and doesn't say how many pairs to correct for. With only the four small files, E2's corrected p is 0.25.
7. **D's fit label.** Its swap grew while the engine loaded, right after its one-time preparation, and fell back within a minute. In the scored cells swap never passed 175 MiB, about where it stood before them. The label stays, because the rule is the rule.
8. **F2 against E3 isn't a pair in the lock.** It was noticed afterwards (Mark, 2026-12-28). Drafting off at 4K, F2 writes 0.93x as fast (about the same) and reads 1.34x as fast (counts). The files differ
   in size, 11.88 GB against 15.26. Scores are 58 and 59 (p = 1.0). Added to the 40 comparisons above, both speed gaps still pass (corrected p 0.0015 over 47). Script and output: `analysis/f2_vs_e3.py`, `.txt`.
9. **Out of the box, also not in the lock's scoring:** Ollama's default file with drafting on writes at 0.73x its own drafting-off speed. The drafting-off run also had no picture reader, so
   drafting may not be the only cause. **Settled the same evening** in `followup-ollama-batch/RESULTS.md`: with the reader loaded both times, drafting off writes 1.31x as fast. `num_batch 4096` then reads 3.3x as fast.
10. **Quality scores** are the ones the locked scorer produced on Rushuna at the end of the run. On Miu I rechecked the maths half, which agrees. I didn't rerun the Python half, because that means running model-written code on Mark's workspace.
