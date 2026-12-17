# Protocol, written before any model ran (2026-12-16)

Purpose: evidence for the rewrite of /guides/best-local-coding-models-2026/. Small functional test, not a leaderboard.

Rig: Tamanna (RTX 3090 24 GB, DDR4-3000). llama.cpp b13012 (4066b9d40) for every stock GGUF.

## A. Agent tasks
Six small Python repos (`tasks.py`). The agent gets the prompt and the repo. Grading runs hidden tests afterwards, outside
the agent's sandbox copy; the visible tests are restored from the originals first, so editing tests can't pass a task.
 - T1 fix a bug shown by a failing visible test
 - T2 fix a bug described only by a user report (no failing test given)
 - T3 add a feature that touches three files
 - T4 rename an API across a package and keep a deprecated alias that warns
 - T5 write tests: must pass on the correct module and catch 4 of 4 planted mutants
 - T6 make a slow function fast (hidden time limit) with identical output
A1: OpenCode, every model, 6 tasks x 2 runs = 12. A2: Qwen4-35B-A3B in each harness, 6 tasks x 2 runs = 12.
Pass = all hidden tests pass. Time limit 15 minutes a run; a timeout is a fail. No retries, no prompt edits after the first
scored run. Harness or server faults (not model faults) are rerun and logged here.
Server: -c 65536 -np 1 -ngl 99 -fa on --jinja, the vendor's recommended sampling set on the server. Qwen4 adds -lzm off
(house setting from the 12-04 runs). Reasoning left at each model's default.
Sandbox: bwrap, no network namespace except loopback; the server is reached through a unix socket. Home is a temp dir.
What 12 runs can say: whether a pairing works at all, and large gaps. It can't rank models a few passes apart.

## B. Autocomplete (FIM)
HumanEval-Infilling single-line (1,033 tasks, OpenAI's harness data), /infill endpoint, temperature 0, 128 tokens max,
completion cut at the first newline. Pass = the HumanEval tests pass. Same cut for all models.

---

Everything above this line is the protocol as written before any model ran: the first 1910 bytes of this file, sha256
`0b1c4f12aa5a1055be530cc2cd23bab35f743a0a8b62efe6dca9ab9fcc2f7256`. Amendment A1 (the eighth build) is in `RUN-LOG.md`.

## Amendment A2, 2026-12-16 10:00 PT: sampling for each build

**Pre-scoring.** Made before any of the eight comparison builds had a scored run. Only the 14 Qwen 4 rows existed, and
Qwen 4's settings don't change, so those rows stand.

Each build runs at the settings its own model card recommends for coding. If the card has no separate coding set, it gets
the card's recommended set for thinking mode or general use. A value the card doesn't give is llama.cpp's default, marked *.
This replaces A1's "identical to Qwen 4's, including temperature 1.0" for Qwen3.6-35B-A3B.

| Build | temp | top_p | top_k | min_p | presence | repeat | Card's label for the set |
|---|---:|---:|---:|---:|---:|---:|---|
| Qwen4-35B-A3B (reference) | 1.0 | 0.95 | 20 | 0 | 0 | 1.0 | Thinking mode (no coding set) |
| Qwen3.6-35B-A3B | 0.6 | 0.95 | 20 | 0 | 0 | 1.0 | Thinking mode, precise coding |
| Qwen3.8-27B UD-Q4_K_XL | 1.0 | 0.95 | 20 | 0 | 0 | 1.0 | Thinking mode (no coding set) |
| Qwen3.8-27B UD-IQ3_XXS | 1.0 | 0.95 | 20 | 0 | 0 | 1.0 | Thinking mode (no coding set) |
| Ornith 1.5 9B | 0.6 | 0.95 | 20 | 0 | 0 | 1.0 | Precise coding |
| Ornith 1.5 35B | 0.6 | 0.95 | 20 | 0.05* | 0* | 1.0* | General tasks (no coding set) |
| Ternary Bonsai 2.5 27B | 1.0 | 0.95 | 20 | 0 | 0 | 1.0 | Thinking mode (no coding set) |
| MiniCPM5-15B-A2.5B | 1.0 | 0.95 | 40* | 0 | 0* | 1.0* | General tasks, thinking mode (no coding set) |
| gpt-oss-20b (**superseded by A3**) | 0.8* | 0.95* | 40* | 0.05* | 0* | 1.0* | None given: all llama.cpp defaults |

Cards read 2026-12-16 on Hugging Face. Defaults are from `llama-server --help` in b13012.

- All six values are passed on the command line for every build, defaults included, so sampling settings stored in a GGUF
  can't replace them.
- OpenCode 2.5.1 doesn't override them. Checked the same day against a dummy server with all nine model names: its requests
  carry no temperature, top_p, top_k, min_p or penalty fields.
- Other server flags are the same for every build: `-c 65536 -np 1 -ngl 99 -fa on --jinja`, no expert offload. `-lzm off`
  stays on Qwen 4 only. It places Qwen 4's n-gram table, which the other builds don't have.

## Amendment A3, 2026-12-16 10:27 PT: gpt-oss-20b sampling and reasoning effort

**Pre-scoring.** Made before any of the eight comparison builds had a scored run. It replaces the gpt-oss-20b row in A2; the
other rows stand. The model card gives no sampling settings, but OpenAI's repository does.

| Setting | Value | Source |
|---|---|---|
| temp | 1.0 | openai/gpt-oss README, "Recommended Sampling Parameters": "We recommend sampling with `temperature=1.0` and `top_p=1.0`." |
| top_p | 1.0 | same |
| top_k | 0 (off) | not given by OpenAI; our choice, see below |
| min_p | 0 (off) | not given by OpenAI; our choice, see below |
| presence / repeat penalty | 0 / 1.0 (off) | not given; llama.cpp defaults |
| Reasoning effort | high | OpenAI's harmony guide sets it as a `Reasoning: high` line in the system message. Levels: high, medium, low |

Sources read 2026-12-16: <https://github.com/openai/gpt-oss> (README last changed 2026-06-09) and
<https://github.com/openai/openai-cookbook/blob/main/articles/openai-harmony.md> (last changed 2025-08-18).

- **top_k and min_p are an exception to A2's rule** that missing values take llama.cpp's defaults. Those defaults (40 and 0.05)
  drop low-probability tokens, which would undo a recommended top_p of 1.0.
- **Effort is set with** `--chat-template-kwargs '{"reasoning_effort":"high"}'`. Without it the model's template says medium.
  High is our choice for coding. The other builds stay at their own default effort, so gpt-oss-20b is the only one raised.

### Check that the effort setting takes effect

Run on luvia (CPU only) with the same GGUF (sha256 `10fe673d...8c4f9`), llama.cpp b12977 (1579b0254), `--jinja` and the
sampling above. One small coding prompt, seeds 1 to 3, no harness:

| Effort flag | Line in the rendered prompt | Reasoning length, characters | Completion tokens |
|---|---|---|---|
| none | `Reasoning: medium` | 2,164 / 880 / 1,387 | 727 / 426 / 535 |
| high | `Reasoning: high` | 2,084 / 4,134 / 3,659 | 712 / 1,116 / 1,184 |
| low | `Reasoning: low` | 72 / 128 / 99 | 235 / 213 / 378 |

Through OpenCode 2.5.1 (one reply per setting, tools denied): both of its requests rendered `Reasoning: high` with the flag
and `Reasoning: medium` without it. The replies were 423 and 328 tokens. One reply each shows the setting gets through
OpenCode. It doesn't measure how much longer the model thinks.

That build is slightly older than the scored one (b13012), so the harness has a gate: on Tamanna, with the scored build and
flags, it prints the rendered prompt and stops before any scored run if `Reasoning: high` isn't in it.

## Amendment A4, 2026-12-16 13:22 PT: Pi rerun with a corrected config

Made after Pi's 12 scored runs failed and before any rerun. All 12 ended in under a second with no tokens generated. llama.cpp
returned 400: `reasoning_effort "medium" is not supported by the chat template, supported levels: low, high, xhigh`.

The cause is our Pi config. It marked the model as a reasoning model, so Pi sent its default thinking level, medium, which Qwen 4's
template rejects. The smoke test used Ornith 1.5 9B, which accepted it.

- **Change:** `"compat": {"supportsReasoningEffort": false}` on the model in Pi's `models.json` (documented in Pi 1.10.0's
  `docs/models-configuration.md`). Pi then sends no effort level, as OpenCode does, and the template's default applies.
  Nothing else changes: same tasks, two runs each, same server flags.
- **Reporting:** the 12 failed rows stay in `agents.jsonl`. The rerun goes to `pi-rerun.jsonl`. The page uses the rerun for Pi's
  score and says the first config failed.
- **Order:** after the comparison builds and the clean timing reruns.
