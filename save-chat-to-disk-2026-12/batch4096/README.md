# Follow-up: saving to disk with the 4096 batch, Qwen 4 35B-A3B on Rushuna (2026-12-29)

Plan: `candidates/save-long-chats-batch4096-prereg-2026-12.md`, locked before the runs in `scored/`. Addition A1 was locked after those and before the runs in `warm/`.
A1's text says 19:35; it was committed at 19:31. 19 of 19 sessions clean, no reruns, every answer right.

**The original 49.0 s run used batch 2048, micro-batch 512** (llama.cpp's defaults, from its log), with `-ncmoe 28` and 17,408 context. These runs: `-c 32768 -ncmoe 27 -b 4096 -ub 4096 -fa on`.

Wait for the first word, seconds, 16,000-token document, new question after a restart. Median (range), three runs. c includes the restore call. Server start isn't included.

| Arm | Cold: model file read from SSD | Model file still in RAM (A1) | Reused of 15,964 | Saved file |
|---|---:|---:|---:|---:|
| a, `--cache-ram` default, nothing saved | 20.24 (20.08..20.32) | 11.99 (11.97..12.02) | 0 | none |
| b, plus `--cache-disk` | 10.48 (10.39..10.75) | 4.06 (4.06..4.06) | 11,904 (74.6%) | 677 MB |
| c, plus `--slot-save-path` | 10.42 (10.22..10.65) | 4.08 (4.05..4.13) | 11,904 (74.6%) | 677 MB |
| d, b with `--cache-ram 0`, one run | 20.41 | not run | 0 | **none** |

2 pairs (b against a, c against a) in each set. In both, every saved run beat every unsaved run. No significance claim.

**d:** nothing saved. The server prints `--cache-disk needs the prompt cache, it is ignored` once at start, at the default log level, among about 40 lines, and then runs normally.

**Memory:** available RAM never fell below 29,051 MiB. Swap in use was 131 to 146 MiB throughout, the server itself had none in swap, and its own memory peaked at 1,038 MiB with
`--cache-disk` against 810 without. Card: 11,579 MiB of 12,288.

**Why cold is slower:** with `-ncmoe 27`, 27 layers' expert weights stay in system RAM and are read from the file when first used. In a-r1's log, the first 4,109 tokens took 9.7 s and each later batch about 3.2.

## Predictions
| # | Prediction | Result |
|---|---|---|
| 1 | a 12 to 19 s | **Failed**: 20.24. We hadn't allowed for the model file being cold |
| 2 | b, c reuse exactly 11,900 | **Failed** by 4 tokens: 11,904. The cause was right |
| 3 | b, c 7 to 13 s, all faster than a | Held |
| 4 | File within 5% of 677 MB | Held |
| 5 | Swap grows under 256 MiB, no memory failure | Held (at most 2 MiB in a run) |
| 6 | d saves nothing, reuses 0, prints the warning | Held |
| 7 | All answers right | Held |
| A1 | a 12 to 14 s | **Failed**, just: 11.99 |
| A1 | b, c 3 to 6 s, 11,904 reused, all faster than a | Held |
