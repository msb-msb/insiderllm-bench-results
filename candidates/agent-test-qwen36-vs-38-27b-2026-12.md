# Qwen 3.6 27B against 3.8 27B in our agent test: the rule, written before any run (2026-12-28)

Question: does Qwen 3.6 27B do as well as 3.8 27B in the six agent tasks of `tamanna-coding-agents-2026-12-16`? There, 3.8 passed
12 of 12 runs and 3.6 27B wasn't tested. Approved by Mark, 2026-12-28.

## The rule
- **Runs:** six tasks, two runs each, for each model: 24 runs. A pair is the same task and the same run number.
- **A difference counts only if the exact paired test (two-sided McNemar) gives p under 0.05.** Otherwise the result is
  "no difference found".
- **Pairs of models compared: one.** So nothing to correct for here. If another model is added later, it gets corrected.
- **What this test can show:** if 3.8 passes all 12 again, 3.6 has to fail at least 6 to reach p under 0.05 (six gives 0.031, five gives
  0.063). It can only find a large gap. "No difference found" doesn't mean the two are equal. Two runs of one task also aren't fully
  independent, so p comes out a little too small.
- **Which numbers count:** today's 24 runs. The 3.8 result of 2026-12-16 is shown beside them and not pooled.
- Pass, time limit (900 s, a timeout is a fail) and faults follow the December protocol. A harness or server fault is rerun and logged.
  No retries of a scored failure. No changes after the first scored run.
- Times are reported, but no speed claim is made from them.

## Why 3.8 runs again
The harness files, OpenCode 2.5.1, llama.cpp b13012 (4066b9d40), NVIDIA driver 580.196.07 and kernel are unchanged since the December run.
Tamanna took system updates in between, among them glibc 2.43-2ubuntu2.8 to 2.9 (2026-12-24). So both models run today, like for like.

## Setup, the same for both
- Tamanna, RTX 3090 at 420 W. Order: 3.6 run 1, 3.8 run 1, 3.8 run 2, 3.6 run 2, so neither model gets only the early or late slots.
- Server: `-c 65536 -np 1 -ngl 99 -fa on --jinja --metrics --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0`.
  These are the December settings for 3.8. In December each model ran at its own card's settings, and Qwen 3.6 35B-A3B ran at temperature
  0.6. Here 3.6 27B gets 3.8's settings because the comparison has to be like for like. That could be a handicap for 3.6.
- Reasoning is left at each model's own default. 3.8's chat template sets an effort level and 3.6's has none.
- Files, both Unsloth UD-Q4_K_XL, copied to the boot NVMe and checked before and after:
  - Qwen3.6-27B `ff6941ded525b34eb159496762c29dd0ec6e71dc31b74d57e75d871a03eec259`
  - Qwen3.8-27B `bee238bbeb3dc0a34bde4d0dedbaee1f98c009e8bb4226f03070054c12fb1372`
- Harness: December's `run_agents.py` (`ba3b7937...`) with four lines changed or added: 3.8's path, an entry for 3.6, and the logs'
  folder, so December's logs aren't touched. `run_agents_27b.diff` shows them.
- Rule (ai): at least 30 GB free on the boot drive. The copies are removed only after the canonical files are re-hashed.

Scripts (sha256): `mk.py` `60fd0685e3fc57a90801f5e6fe1495a38c0aa65c6aa11ab82d3f8d10b9705874`, `run.sh` `6cc627249261fd1650c52b49d4ea9dee9e07bff49aeaa5f69ec959e49fc8b4b3`, `score.py` `dd9e1aebe54010ffd86a99ff29a21616ae5fa91f09fc4513dcdbe6c40194f515`.
