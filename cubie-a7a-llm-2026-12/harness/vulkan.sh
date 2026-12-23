#!/bin/bash
# cubie-a7a-llm-2026-12 G5 Vulkan arm, one attempt: M1 Q4_K_M -ngl 99 on device 0 (PowerVR), four tests, then a
# greedy text comparison Vulkan vs CPU. Each step has a 600 s cap (hang = failure mode).
set -uo pipefail
cd $HOME/bench; OUT=$HOME/bench/cells/vulkan; mkdir -p $OUT; V=$HOME/bench/llama.cpp-7b923e60/build-vk/bin; C=$HOME/bench/llama.cpp-7b923e60/build-cpu/bin
M=models/Qwen_Qwen3.5-0.8B-Q4_K_M.gguf; export GGML_VK_VISIBLE_DEVICES=0
PROMPT="Explain in three short paragraphs how a refrigerator keeps food cold."
step() { local n=$1; shift; echo "== $n $(date -Is)" >> $OUT/events.txt; timeout 600 "$@" > $OUT/$n.out 2> $OUT/$n.err; echo "$n rc=$? $(date -Is)" >> $OUT/events.txt; }
step vk-prefill $V/llama-bench -m $M -ngl 99 -t 8 -p 512,4096 -n 0 -d 0 -r 3 -o jsonl
step vk-decode $V/llama-bench -m $M -ngl 99 -t 8 -p 0 -n 128 -d 512,4096 -r 3 -o jsonl
step vk-text $V/${CLI:-llama-cli} -m $M -ngl 99 -t 8 -p "$PROMPT" -n 64 --temp 0 -s 42 ${CLIFLAGS:--st --simple-io}
step cpu-text $C/${CLI:-llama-cli} -m $M -ngl 0 -t 8 -p "$PROMPT" -n 64 --temp 0 -s 42 ${CLIFLAGS:--st --simple-io}
dmesg 2>/dev/null | tail -20 > $OUT/dmesg-tail.txt
echo VK_DONE $(date -Is) >> $OUT/events.txt
