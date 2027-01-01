# Qwen 3.6 27B on Tamanna's RTX 3090, 2026-12-31

Plan, written first: `PLAN.md`. llama.cpp v1.3.0 (build 13865), 420 W (our card's default), everything on the card. Ran 13:52 to 14:02. Raw output in `out/`. No reruns.

**Q1, no drafting, tok/s, mean of three**

| File | Write, empty | Write, 32K | Read, empty | Read, 32K |
|---|---:|---:|---:|---:|
| unsloth UD-Q4_K_XL (17.6 GB) | 44.25 | 39.82 | 1,683 | 1,172 |
| RDson MTP Q4_K_M (16.5 GB) | 47.97 | 42.93 | 1,661 | 1,165 |

**Q2, MTP on the RDson file, nine prompts, three rounds.** Speedup per prompt from the median of three rounds.

| | Mean tok/s | Median speedup | Mean speedup | Range | Drafts accepted | Total time, each round |
|---|---:|---:|---:|---|---:|---|
| No drafting | 47.9 | | | | | 31.59, 31.58, 31.58 s |
| 2 drafts | 91.8 | 1.93x | 1.92x | 1.78-2.00x | 81.3% | 17.65, 17.62, 17.65 s |
| 3 drafts | 102.7 | **2.19x** | 2.15x | 1.81-2.37x | 71.7% | 15.82, 15.83, 15.84 s |

3 drafts beat 2 on eight of nine prompts; translation was the exception (1.81x against 1.93x). No stalls: the three rounds agree within about 0.6%.

**Q3, context, UD-Q4_K_XL, 16-bit cache.** 131,072 does not load (out of memory allocating the cache). The largest that loads is **116,736**; it also survived a 116,136-token prompt, reading at 961 tok/s and writing at 31.5, with 9 MiB of VRAM free. That is a limit, not a setting to use.

Predictions: Q1 missed (44.25 against 34-42, high side; the slower-at-32K half held). Q2 missed (2.19x against 1.4-1.8x, high side). Q3 held.

May's 1.60x (19 May) and about 1.5x (6 May) came from another build on Miu. Both the build and the machine changed, so this record can't say which made the difference.
