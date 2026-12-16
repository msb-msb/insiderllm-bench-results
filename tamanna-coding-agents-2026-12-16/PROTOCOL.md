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
