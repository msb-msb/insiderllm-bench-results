# Run log

## 2026-12-16 09:18 to 09:33 PT: block 1, then paused

Paused so the pre-registered uncensored Qwen 4 session can have the 3090 to itself.
The run in progress was allowed to finish. **14 scored runs completed, all 14 passed**, all Qwen4-35B-A3B
(UD-Q4_K_M, llama.cpp b13012, 64K context), all run 1 of 2. Rows are in `agents.jsonl`.

| Harness | Completed (run 1) | Not yet run |
|---|---|---|
| OpenCode | T1 to T6, 6 of 6 passed | run 2 |
| Claude Code | T1 to T6, 6 of 6 passed | run 2 |
| Codex | T1, T2 passed | T3 to T6, run 2 |
| Qwen Code, Pi, Aider | none | all |

Codex T3 run 1 had just started when the runner was stopped. It was killed within about a second, wrote no row
and isn't counted; it runs from the start on resume. No other model has a scored run yet.

**All 14 runs: timing invalid: concurrent download.** A model download (network, disk and hashing) ran alongside the
whole block. These rows count for pass/fail only. Their `sec` values, and any speed worked out from them, must not be
published. Every time or tok/s figure has to come from a clean rerun with nothing else on the rig.

| Run (all Qwen4-35B-A3B, run 1) | Result | Timing |
|---|---|---|
| OpenCode T1 | pass | timing invalid: concurrent download |
| OpenCode T2 | pass | timing invalid: concurrent download |
| OpenCode T3 | pass | timing invalid: concurrent download |
| OpenCode T4 | pass | timing invalid: concurrent download |
| OpenCode T5 | pass | timing invalid: concurrent download |
| OpenCode T6 | pass | timing invalid: concurrent download |
| Claude Code T1 | pass | timing invalid: concurrent download |
| Claude Code T2 | pass | timing invalid: concurrent download |
| Claude Code T3 | pass | timing invalid: concurrent download |
| Claude Code T4 | pass | timing invalid: concurrent download |
| Claude Code T5 | pass | timing invalid: concurrent download |
| Claude Code T6 | pass | timing invalid: concurrent download |
| Codex T1 | pass | timing invalid: concurrent download |
| Codex T2 | pass | timing invalid: concurrent download |

The earlier smoke runs (Ornith 1.5 9B, T1 in each harness, unscored) also overlapped downloads. Same rule: no timings.

To resume: finish the downloads first, with no runs going (Bonsai 2.5 PTQ1_0 is partial, Ornith 1.5 35B not started).
Then start `harness/queue.sh`, which skips any run already in `agents.jsonl`, with nothing else on the rig. Timings for the
14 tasks above come from a separate clean rerun, written to its own file so the pass/fail rows stay as they are.

## 2026-12-16, amendment A1: an eighth build, before it ran

Added **Qwen3.6-35B-A3B**, UD-Q4_K_M (22,134,528,992 bytes, sha256
`ac0e2c1189e055faa36eff361580e79c5bd6f8e76bffb4ce547f167d53e31a61`): OpenCode, the same six tasks, two runs each.
It's Qwen 4's closest rival and was missing from the original list. It runs last, after Ornith 1.5 35B. None of the seven
other builds had a scored run when this was written; only the 14 Qwen 4 rows above existed.

- **Superseded by A2 (10:00 PT, before this build ran): it runs at temperature 0.6, see `PROTOCOL.md`.** As first written:
  server flags identical to Qwen 4's, including temperature 1.0 and `-lzm off`. The protocol says each vendor's
  recommended sampling. Qwen's card for this model suggests temperature 0.6 for precise coding and 1.0 for general tasks,
  so this is a deliberate exception that keeps the pair like for like.
- **What it decides:** the page advises Qwen 3.6 over Qwen 4 on a PC with no GPU, on speed alone. If Qwen 3.6 passes fewer
  of the 12 runs than Qwen 4 does in OpenCode, the page says the speed comes at a cost. Both counts get printed. A gap of
  one or two runs is described as small enough to be chance.
- These runs are on the 3090. They test the model at this quant, not how it feels on a slow machine.

`harness/resume.sh` runs everything in order once the rig is free: downloads, hash check, the queue, then the clean timing
rerun of the 14 tasks into its own results file and log folder.

## 2026-12-16 10:00 PT, amendment A2: sampling, before any comparison build was scored

Each build now runs at its own model card's recommended coding settings instead of Qwen 4's. The full table is in
`PROTOCOL.md`. Compared with the harness as it stood, three builds changed: Qwen3.6-35B-A3B (temperature 1.0 to 0.6),
Ornith 1.5 35B (min_p 0 to the 0.05 default, because its card gives none) and gpt-oss-20b (to llama.cpp defaults, because
its card gives no settings; the harness had temperature 1.0, top_p 1.0, top_k 0, min_p 0).

## 2026-12-16 10:27 PT, amendment A3: gpt-oss-20b, before any comparison build was scored

gpt-oss-20b moves from llama.cpp defaults to OpenAI's recommended temperature 1.0 and top_p 1.0, with top_k and min_p off and
reasoning effort set to high. Sources, values and the check that the effort setting works are in `PROTOCOL.md`.

## 2026-12-16 11:28 PT: part B (autocomplete) generated on Rushuna, not yet scored

All eight models have answered the 1,033 HumanEval-Infilling single-line problems on the RTX 3060, llama.cpp b12977 (1579b0254).
Nothing has been scored: scoring runs model-written code in a sandbox that only works on Tamanna. Changes from the protocol,
written down before any score exists:

- **Seed-Coder 8B used `/completion`, not `/infill`.** Its GGUF carries no FIM token metadata, so `/infill` returns 501. The
  prompt follows its model card: `<[fim-suffix]>` suffix `<[fim-prefix]>` prefix `<[fim-middle]>`. Each marker tokenized as one token.
- **Qwen 4 first failed to load** (a dead link to its n-gram table). The rerun read the table from a hard disk. Its answers count;
  **timing invalid: table on hard disk**.
- **Qwen2.5-Coder 3B, first run: timing invalid: a download speed test overlapped it.** A clean rerun gave the same 1,033 answers.
  Use the rerun's timing.
- Qwen3-Coder-30B ran with `-ncmoe 30` and Qwen 4 with `-ncmoe 24`; the rest were fully on the card.

Time per completion on the 3060, nothing else running (median / 95th percentile, ms): Qwen2.5-Coder 1.5B 69 / 136, 3B 125 / 255
(rerun), 7B 245 / 509; Ornith 1.5 9B 265 / 477; Seed-Coder 8B 302 / 583; Granite 4.2 8B 331 / 671; Qwen3-Coder-30B 1,230 / 1,658.

sha256 of the unscored answers:

```
c6c0887b460820e361a2f8c9f96fe8fa918e7d5a1d8a29dca37a1b47356c095d  granite-4.2-8b.gen.json
40ffa41a1973e3da6eee6f4601bf3fd4fdeb7ed4c90475dffee0b58234ab9b92  ornith-1.5-9b.gen.json
6696f2ed574e177134150ae6c9c31088b63f6ec0ecb12d9413a2822bff108bd3  qwen2.5-coder-1.5b.gen.json
0480f32b1f126bf259a8445d639e80cc87180d13500f76249d772ddd21d3b893  qwen2.5-coder-3b.gen.json
410627a65f9ba24f98244818b7b0816a08aecec5b6de99616fcf0074e15d515f  qwen2.5-coder-3b-rerun.gen.json
55a24486b6abf3fd470738602f1cf0fa94bf9d68a7e739d8cebe09114c8283fc  qwen2.5-coder-7b.gen.json
8e10b3701396b1ce6342b91609b7de4e21bacf5156cdd8b9e0233ac2f683b827  qwen3-coder-30b.gen.json
e43cbee5807c44be63afa4c4cf3defdb803952cf97927184b38da8624d918e90  qwen4-35b-a3b.gen.json
62bb108abe53a1933b5d23176aea7e041433d35a805aca1d249abbbac6b2a269  seed-coder-8b-base.gen.json
```

## 2026-12-16 11:28 PT: what fits on the 3060

Each setting had to load and then process a prompt that nearly filled the context (600 tokens short). Headless card, UD-Q4_K_M for
Qwen 4 and Q4_K_M for Ornith. VRAM only; no speeds are taken from these runs.

| Model | Context | Result |
|---|---:|---|
| Qwen4-35B-A3B | 32K | `-ncmoe 25` fits at 11,661 MiB; 24 fails |
| Qwen4-35B-A3B | 64K | `-ncmoe 27` fits at 11,541 MiB; 24, 25 and 26 fail |
| Ornith 1.5 9B | 32K | 6,167 MiB |
| Ornith 1.5 9B | 64K | 7,223 MiB |

## 2026-12-16 12:03 PT: part B scored

Tamanna was released at 11:57 PT. Answer files matched the checksums above. The reference solutions scored 1,033 of 1,033 first,
so the scorer is sound.

| Model | Passed of 1,033 | % | Median ms on the 3060 |
|---|---:|---:|---:|
| Qwen2.5-Coder 7B Q8 | 954 | 92.4 | 245 |
| Qwen3-Coder-30B UD-Q4_K_XL | 953 | 92.3 | 1,230 |
| Qwen2.5-Coder 3B Q8 | 934 | 90.4 | 125 |
| Qwen4-35B-A3B UD-Q4_K_M | 929 | 89.9 | invalid (table on hard disk) |
| Qwen2.5-Coder 1.5B Q8 | 890 | 86.2 | 69 |
| Seed-Coder 8B Base Q8 | 865 | 83.7 | 302 |
| Ornith 1.5 9B Q4_K_M | 825 | 79.9 | 265 |
| Granite 4.2 8B Q8 | 598 | 57.9 | 331 |

Then `harness/resume.sh` started the 3090 queue: downloads first, with no runs going.

## 2026-12-16 13:22 PT: Qwen 4 runs finished; Pi to be rerun

Qwen4-35B-A3B, six tasks twice in each tool: OpenCode 12/12, Claude Code 12/12, Codex 12/12, Qwen Code 12/12, Aider 12/12,
**Pi 0/12**. Pi never reached the model because of our config; see amendment A4. The comparison builds are running.

## 2026-12-16 15:33 PT: comparison builds and clean timing reruns finished

Six tasks twice each in OpenCode 2.5.1, llama.cpp b13012, 64K context, all on the RTX 3090. "Seconds" is the mean per task.
For Qwen 4 it uses the clean rerun for run 1 (the original overlapped a download) and the original run 2.

| Build | Passed | Seconds | VRAM after load, 64K |
|---|---:|---:|---:|
| Qwen4-35B-A3B UD-Q4_K_M | 12/12 | 49 | 23,824 MiB |
| Ornith 1.5 35B Q4_K_M | 12/12 | 36 | 21,736 MiB |
| Ternary Bonsai 2.5 27B Q2_0 | 12/12 | 96 | 11,762 MiB |
| Qwen3.8-27B UD-Q4_K_XL | 12/12 | 139 | 20,902 MiB |
| Qwen3.8-27B UD-IQ3_XXS | 12/12 | 154 | 14,458 MiB |
| Ornith 1.5 9B Q4_K_M | 11/12 | 62 | 7,394 MiB |
| Qwen3.6-35B-A3B UD-Q4_K_M | 10/12 | 25 | 22,416 MiB |
| MiniCPM5-15B Q4_K_M | 10/12 | 26 | 10,848 MiB |
| gpt-oss-20b UD-Q4_K_XL (effort high) | 10/12 | 67 | 12,744 MiB |

The A3 gate passed: the rendered gpt-oss prompt contained `Reasoning: high`.

All seven failures were read by hand (diff and agent log). Each is the model's, not the grader's:

- Ornith 9B T3 run 1: the CLI accepts `--priority` but never passes it on; its summary says it was checked.
- MiniCPM5 T2 run 2: reads a lone comma as a thousands separator, so `3,10` is wrong. T3 run 2: wrong output format.
- gpt-oss T5 run 1: printed the file-writing call as text, so no file was written. T4 run 2: the deprecated alias adds the namespace twice.
- Qwen3.6 T2 run 2: crashes on `($1,234.56)`. T4 run 2: docs not updated.

Clean timing rerun of the 14 first-block tasks: 14/14 passed, in `timing-rerun.jsonl`.

## 2026-12-16 15:47 PT: Pi rerun (amendment A4)

Pi with the corrected config: **12/12**, in `pi-rerun.jsonl`. The 12 rows from the first config stay in `agents.jsonl`.
Qwen 4 is now 12/12 in all six tools. Run 1 of T5 took 391 s with only 8,410 tokens generated; not investigated, and no Pi
times are published.

## 2026-12-16: Bonsai and Ornith 9B on the 3060

llama.cpp b12977, nothing else running. Fit test as before (near-full prompt); speeds are llama-bench, three runs each.

| Model | Context that fits | VRAM | tok/s empty | at 4K | at 32K |
|---|---|---:|---:|---:|---:|
| Ternary Bonsai 2.5 27B Q2_0 | 64K, all on the card | 11,605 MiB | 34.7 | 33.8 | 28.6 |
| Ornith 1.5 9B Q4_K_M | 64K | 7,223 MiB | 58.9 | 57.6 | 49.6 |

Bonsai's server used about 1.4 GB of system RAM after loading (7.9 GB peak while loading, mostly the mapped file).

## 2026-12-16 16:33 PT: the page's setup commands, run as printed

- **Tamanna (24 GB, b13012):** `hf download` of Qwen 4 (hashes match), server line (23,824 MiB), `npm install -g @opencode/cli`
  (2.5.1), the OpenCode config and the Claude Code variables. OpenCode and Claude Code each fixed T1. The agents ran
  non-interactively in a sandbox with no internet.
- **Rushuna (12 GB, b12977):** Qwen 4 with `-ncmoe 27` (11,513 MiB) and Bonsai (11,603 MiB) each returned a valid tool call.
  Qwen2.5-Coder 7B and 1.5B each completed a line through `/infill`. The llama.vscode extension itself wasn't tested.
- **Fixed before printing:** these builds listen on port 9931 by default, so the page sets `--port 8080`. The
  `--fim-qwen-*-default` shortcuts failed because our builds have no HTTPS support, so the page downloads the file first.

## 2026-12-17: checks before the page ships

- **Port 9931, confirmed.** In the first Rushuna setup run (b12977, no `--port` on the command line) the server logged
  `listening on http://127.0.0.1:9931`, and our check on 8080 got no answer. The rerun with `--port 8080` overwrote that log
  file; the line is quoted here from the session's output. `llama-server --help` on both builds used (b12977 on Rushuna,
  b13012 on Tamanna), read 2026-12-17: `port to listen (default: 9931)`.
- **Licences, read on the original model pages 2026-12-17:** Qwen/Qwen3.8-27B (revision 37561816) is Apache 2.0, with the
  full licence text in the repo. prism-ml/Ternary-Bonsai-2.5-27B-GGUF is Apache 2.0, and its NOTICE names Qwen3.8-27B as
  the base. openbmb/MiniCPM5-15B-A2.5B is Apache 2.0 by its licence field and model card; the repo has no LICENSE file.
- **Name:** "MiniCPM5-15B" in the tables above is openbmb/MiniCPM5-15B-A2.5B.
- **Model storage (invariant (ae)):** all 11 files downloaded for this test are in LLM_repo, on Rushuna (canonical) and on the
  Miu mirror. Each was hashed at both places against its download sha256 on 2026-12-17: 11 of 11 match.
- **Duplicate test copies deleted 2026-12-17.** Each was hashed first and matched its LLM_repo copy on Rushuna and Miu:

| Rig | Deleted file | sha256 | Kept in LLM_repo as |
|---|---|---|---|
| Tamanna | setup-test/UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf | d37d19099ff3c2eebc58c0bea9e0919fb4a1a4697d61e6081660762489b5f433 | unsloth-Qwen4-35B-A3B-GGUF-400b9113/ |
| Tamanna | setup-test/UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf | 419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4 | unsloth-Qwen4-35B-A3B-GGUF/ |
| Rushuna | setup-test/Ternary-Bonsai-2.5-27B-Q2_0.gguf | 84496171ca79d4d33fb45612a2afd8303ec494baf916281023b7dc9cb3b3b9fa | prism-ml-Ternary-Bonsai-2.5-27B-GGUF-28a7093c/ |
| Rushuna | setup-test/qwen2.5-coder-7b-q8_0.gguf | 0ef48dc94a3c551a6736ac2601de38413dc9aa9318534b16e8baee08290a4aaf | ggml-org-Qwen2.5-Coder-7B-Q8_0-GGUF-bca77e0a/ |
| Rushuna | setup-test/qwen2.5-coder-1.5b-q8_0.gguf | 29871c94d15727a6e243f79a37113d4ae625a6215b5e800bf41a23af2da32832 | ggml-org-Qwen2.5-Coder-1.5B-Q8_0-GGUF-8be1b8a8/ |
| luvia | oss-check/m.gguf (gpt-oss-20b UD-Q4_K_XL) | 10fe673de12c20b74b8d670a9fdf0fd36b43b0a86ffc04daeb175c0a2b98c4f9 | unsloth-gpt-oss-20b-GGUF-d449b42d/ |
