#!/bin/bash
# cubie-a7a-llm-2026-12 G4: llama.cpp v1.2.0 (7b923e60), CPU native build, then one Vulkan build attempt.
set -uo pipefail
cd $HOME/bench/llama.cpp-7b923e60; WANT=7b923e60af99239b876f33c192b736623ab573cf
h=$(git rev-parse HEAD); echo "$(hostname) HEAD $h dirty $(git status --short | wc -l)"; [ "$h" = "$WANT" ] || { echo UNEXPECTED_COMMIT; exit 3; }
gcc --version | head -1; cmake --version | head -1
T="--target llama-bench llama-cli llama-server"
echo CPU_START $(date -Is)
cmake -B build-cpu -DGGML_NATIVE=ON -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF -DLLAMA_USE_PREBUILT_UI=OFF > cmake-cpu.log 2>&1 && \
cmake --build build-cpu --config Release -j 8 $T > build-cpu.log 2>&1 && echo CPU_BUILT $(date -Is) || echo CPU_BUILD_FAILED $(date -Is)
grep -i -E "ARM|dotprod|i8mm|march|mcpu|GGML_CPU" cmake-cpu.log | head -20
sha256sum build-cpu/bin/llama-bench build-cpu/bin/llama-cli build-cpu/bin/llama-server 2>/dev/null
echo VK_START $(date -Is)
cmake -B build-vk -DGGML_NATIVE=ON -DGGML_VULKAN=ON -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF -DLLAMA_USE_PREBUILT_UI=OFF > cmake-vk.log 2>&1 && \
cmake --build build-vk --config Release -j 8 $T > build-vk.log 2>&1 && echo VK_BUILT $(date -Is) || echo VK_BUILD_FAILED $(date -Is)
tail -5 cmake-vk.log; tail -5 build-vk.log
sha256sum build-vk/bin/llama-bench build-vk/bin/llama-cli 2>/dev/null
echo DONE $(date -Is)
