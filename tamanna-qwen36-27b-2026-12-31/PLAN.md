# Qwen 3.6 27B on Tamanna's RTX 3090: plan, written 2026-12-31 before any run

Replaces the June 10 figures (38, 35 and 48.9 tok/s, and "128K fails"), which had no saved record and came off the site on 2026-12-31. llama.cpp v1.3.0 (build 13865, f1abd29bc), RTX 3090 at its 420 W default, 64 GB DDR4-3000, everything on the card.

Files: X = unsloth `Qwen3.6-27B-UD-Q4_K_XL.gguf`, 17,612,564,704 B, sha256 `ff6941de...`. T = RDson `Qwen3.6-27B-MTP-Q4_K_M.gguf`, 16,492,945,696 B, sha256 `cf5634224deaea56c5c706d627111e6610c66f504c02680b95c861a6c6eeba6a`, the file used on 6 and 19 May. T is checked against that hash before the runs.

- **Q1 plain speed:** llama-bench on X and T, reading 2,048 and writing 128, empty context and 32K already in context, three runs each. No drafting.
- **Q2 MTP:** the same nine prompts and settings as May (192 tokens, temperature 0, seed 42, `-c 10000`), on T: no drafting, 2 drafts, 3 drafts. Three rounds each in a rotated order, so one stall can't decide it. A short warm-up request comes first each time. Reported: speedup per prompt from each prompt's median of three, then the median and mean over nine prompts. Total times are reported but not used for a speedup.
- **Q3 context:** does X load at 131,072 tokens with the default 16-bit cache? If not, the largest multiple of 1,024 that loads and then survives a prompt filling all but 600 tokens.

Predictions: Q1 X writes 34-42 tok/s with an empty context, and slower at 32K. Q2 the median speedup at 3 drafts is 1.4-1.8x. Q3 128K does not load.
May ran on Miu with the same 3090 and another build, so May against now is not a controlled comparison.
