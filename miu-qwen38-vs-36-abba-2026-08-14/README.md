# Qwen 3.8 27B vs Qwen 3.6 27B on Miu's RTX 3090, A-B-B-A, 2026-08-14

The original log, copied into the repo on 2026-12-28 from `~/qwen38-vs-36-results/` on Miu. Nothing was edited.

- `raw.log`: four slots, both files Unsloth UD-Q4_K_XL, llama.cpp b10088 (`67b9b0e`),
  `llama-bench -ngl 99 -fa 1 -p 512 -n 128 -d 0,4096,8192 -r 5`.
- `qwen38-vs-36-abba-bench.sh`: the script.

3.8: 41.49 tok/s empty, 40.48 at 8K, peak 17,942 MiB. 3.6: 41.77 and 40.67, peak 17,688 MiB.

Coding scores for the same two files are in `../tamanna-qwen-coder-2026-11/` (HumanEval: 3.6 137/164, 3.8 130/164,
p = 0.27, a tie) and `../tamanna-qwen-coder-mbpp-2026-11/` (MBPP: 3.6 217/257, 3.8 204/257, p = 0.024, 3.6 ahead;
not predicted beforehand, so a lead).
