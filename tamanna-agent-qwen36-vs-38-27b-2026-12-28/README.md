# Tamanna (RTX 3090): Qwen 3.6 27B against 3.8 27B in the agent test, 2026-12-28

**Result: no difference found.** 3.6 passed 11 of 12 runs and 3.8 passed 12 of 12. One pair of models compared, exact two-sided
McNemar p = 1.0. The rule was committed before any run: `docs/candidates/agent-test-qwen36-vs-38-27b-2026-12.md`, commit `9dd66dc5`.

| | Passed | Only this one passed | Mean time | Mean tokens generated |
|---|---:|---:|---:|---:|
| Qwen 3.6 27B UD-Q4_K_XL | 11 of 12 | 0 | 100 s | 3,912 |
| Qwen 3.8 27B UD-Q4_K_XL | 12 of 12 | 1 | 161 s | 6,361 |
| 3.8 in the 2026-12-16 run, not pooled | 12 of 12 | | 139 s | |

- **What it can't show:** with 3.8 at 12 of 12, 3.6 had to fail at least six runs to reach p under 0.05. Only a large gap would have shown,
  so this doesn't say the two are equal.
- **The one failure:** 3.6, task T4 (rename a method), run 2. The code was right. The task also asked for the docs to be updated, and the
  README still named the old method. 3.6 passed T4 in run 1.
- **Times** are from single small tasks. 3.6 wrote fewer tokens. The rule made no prediction about time, so that's a lead, not a result.
- **Settings:** identical for both, 3.8's from December (temperature 1.0). See the lock for why that may not favour 3.6.
- No faults, no timeouts, no reruns. Both files matched their sha256 before and after (`hash-before.txt`, `hash-after.txt`).

Times: 12:32:30 to 13:25:30 PST, order 3.6, 3.8, 3.8, 3.6, six tasks each.

Files: `agents-27b.jsonl` (one row per run), `logs/` (agent output and diff per run, server logs), `queue.log`, `STATUS`, `environment.txt`,
`score.txt`, `run_agents_27b.py` and its diff from December's harness, `harness/` (the scripts locked with the rule).
