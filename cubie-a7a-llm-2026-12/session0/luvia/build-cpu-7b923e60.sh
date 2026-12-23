#!/bin/bash
# llama.cpp v1.2.0 (commit 7b923e60), CPU only, on luvia / uncho (G4). Worktree of ~/bench/llama.cpp, cubie-a7a-llm-2026-12 baseline.
set -euo pipefail
cd $HOME/bench/llama.cpp-7b923e60; WANT=7b923e60af99239b876f33c192b736623ab573cf
h=$(git rev-parse HEAD); echo "$(hostname) HEAD $h describe $(git describe --tags) count $(git rev-list --count HEAD) dirty $(git status --short | wc -l)"
[ "$h" = "$WANT" ] || { echo UNEXPECTED_COMMIT; exit 3; }
export PATH=$HOME/bench/.venv/bin:$PATH
cmake -B build -DGGML_CUDA=OFF -DGGML_NATIVE=ON -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF -DLLAMA_USE_PREBUILT_UI=OFF > cmake.log 2>&1
cmake --build build --config Release -j 8 --target llama-bench > build.log 2>&1
sha256sum build/bin/llama-bench $(readlink -f build/bin/libggml-cpu.so) $(readlink -f build/bin/libllama.so)
gcc --version | head -1; cmake --version | head -1; df -h / | tail -1
echo BUILT $(date -Is)
