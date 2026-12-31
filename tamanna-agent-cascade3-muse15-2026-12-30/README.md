# Cascade 3 and Muse Glimmer 1.5 in our six agent jobs (Tamanna, RTX 3090, 2026-12-30)

**Result: Muse Glimmer 1.5 passed 12 of 12. Cascade 3 passed 11 of 12.** Rule and settings committed before any run: `docs/candidates/agent-test-cascade3-muse15-2026-12.md`, commit `b695234b`. No settings were changed afterwards.

| | Passed | Mean time | Range | Mean tokens generated | VRAM after load, 64K |
|---|---:|---:|---:|---:|---:|
| Muse Glimmer 1.5 30B UD-Q4_K_XL | 12 of 12 | 106 s | 34 to 255 s | 4,812 | 15,712 MiB |
| Cascade 3 30B-A3B Q4_K_S | 11 of 12 | 322 s | 14 to 900 s | 27,220 | 22,088 MiB |

- **The run that didn't pass:** Cascade 3, T6, run 1, hit the 900 s limit. It had already written what looks like a correct fix, then called OpenCode's `execute` tool with `console.log("done")` 862 times in a row. Under the rule a timeout is a fail.
- **Three passing runs stalled the same way:** 410 (T2), 634 (T3) and 368 (T4) identical calls in a row, all in run 1. No run 2 repeated a call more than 4 times. In T6 run 2 it generated 68,936 tokens and OpenCode ended with "Response still truncated after two output token limit continuations", but the code it had written passed.
- **The cause isn't known.** It could be the file, the software or the model. The server logged no errors. The repeated calls were to `execute`, which only runs JavaScript. We tested one file, Q4_K_S, on one llama.cpp build, so another file or build may behave differently.
- **Prediction** (both pass at least 10 of 12): hit.
- **What it can't show:** 12 against 11 is no evidence of a difference. The stalls are a description of these runs, not a measured rate.
- **Picks under the rule:** no change. The all-day pick needed 12 of 12 and a mean under Ornith 1.5 35B's 36 s.
- No harness faults, no reruns. Both files matched their sha256 before and after. Unscored checks: `smoke-*.txt`.

Order: Cascade 1, Muse 1, Muse 2, Cascade 2. 15:29 to 16:55 PST. Logs and diffs: `logs/`.

One change to the logs: the local username in a file listing (`logs/cascade-3-30b/opencode/T4-1.log`) was replaced with `user`.
