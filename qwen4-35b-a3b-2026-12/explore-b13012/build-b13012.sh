#!/bin/bash
# Exploratory follow-up (not scored): llama.cpp b13012 on Tamanna, beside the pinned b12977 build (untouched).
# build-cpu = CPU-only, for the GGUF load check while the NVIDIA driver/library mismatch blocks CUDA;
# build     = CUDA sm_86, same flags as ../build.sh.
set -euo pipefail
export TMPDIR=/mnt/models/tmp; mkdir -p $TMPDIR
B=/mnt/models/qwen4-2026-12-04; S=$B/llama.cpp-b13012; WANT=4066b9d406ec1dd4f82809cd735f515adca607ce
[ -d $S ] || git clone -q --reference $B/llama.cpp https://github.com/ggml-org/llama.cpp $S
cd $S && git fetch -q --tags && git checkout -q b13012
h=$(git rev-parse HEAD); echo "HEAD $h describe $(git describe --tags) count $(git rev-list --count HEAD)"
[ "$h" = "$WANT" ] || { echo UNEXPECTED_COMMIT; exit 3; }
CC=(-DCMAKE_C_COMPILER=gcc-13 -DCMAKE_CXX_COMPILER=g++-13 -DGGML_NATIVE=OFF -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF -DLLAMA_USE_PREBUILT_UI=OFF)
cmake -B build-cpu -DGGML_CUDA=OFF "${CC[@]}" > $S/cmake-cpu.log 2>&1
nice -n 10 cmake --build build-cpu --config Release -j 8 --target llama-server > $S/build-cpu.log 2>&1
echo BUILT_CPU $(date -Is)
cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=86 -DCMAKE_CUDA_HOST_COMPILER=g++-13 "${CC[@]}" > $S/cmake.log 2>&1
nice -n 10 cmake --build build --config Release -j 8 --target llama-server llama-bench > $S/build.log 2>&1
sha256sum build/bin/llama-server build/bin/llama-bench $(readlink -f build/bin/libggml-cuda.so) build-cpu/bin/llama-server
echo BUILT $(date -Is)
