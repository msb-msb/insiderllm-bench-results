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
