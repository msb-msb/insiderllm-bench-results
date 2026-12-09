#!/bin/bash
# llama.cpp v1.1.1 (commit 1579b025), CPU only, on luvia / uncho (G4). Source tree rsynced from Miu's clone (no build dir).
set -euo pipefail
cd $HOME/bench/llama.cpp-1579b025; WANT=1579b02545274244eb159d204218d8dfab37baf0
h=$(git rev-parse HEAD); echo "$(hostname) HEAD $h describe $(git describe --tags) count $(git rev-list --count HEAD) dirty $(git status --short | wc -l)"
[ "$h" = "$WANT" ] || { echo UNEXPECTED_COMMIT; exit 3; }
export PATH=$HOME/bench/.venv/bin:$PATH
cmake -B build -DGGML_CUDA=OFF -DGGML_NATIVE=ON -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF -DLLAMA_USE_PREBUILT_UI=OFF > cmake.log 2>&1
cmake --build build --config Release -j 8 --target llama-bench > build.log 2>&1
sha256sum build/bin/llama-bench $(readlink -f build/bin/libggml-cpu.so) $(readlink -f build/bin/libllama.so)
gcc --version | head -1; cmake --version | head -1; df -h / | tail -1
echo BUILT $(date -Is)
