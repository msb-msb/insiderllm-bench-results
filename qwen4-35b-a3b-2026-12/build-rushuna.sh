#!/bin/bash
# llama.cpp v1.1.1 (commit 1579b025) for sm_86 on Rushuna, user-space CUDA 12.8, gcc 13.3. Source and build on the HDD (/ is 92% full).
set -euo pipefail
export PATH=$HOME/cmake/bin:$HOME/cuda-12.8/bin:$PATH LD_LIBRARY_PATH=$HOME/cuda-12.8/lib64:${LD_LIBRARY_PATH:-}
B=/mnt/llmdata/qwen4-2026-12-04; WANT=1579b02545274244eb159d204218d8dfab37baf0
export TMPDIR=$B/tmp; mkdir -p $TMPDIR
[ -d $B/llama.cpp ] || git clone -q https://github.com/ggml-org/llama.cpp $B/llama.cpp
cd $B/llama.cpp && git fetch -q --tags && git checkout -q v1.1.1
h=$(git rev-parse HEAD); echo "HEAD $h describe $(git describe --tags) count $(git rev-list --count HEAD)"
[ "$h" = "$WANT" ] || { echo UNEXPECTED_COMMIT; exit 3; }
cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=86 -DGGML_NATIVE=OFF -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF -DLLAMA_USE_PREBUILT_UI=OFF \
  -DCMAKE_CUDA_COMPILER=$HOME/cuda-12.8/bin/nvcc -DCMAKE_C_COMPILER=gcc-13 -DCMAKE_CXX_COMPILER=g++-13 -DCMAKE_CUDA_HOST_COMPILER=g++-13 > $B/cmake.log 2>&1
nice -n 10 cmake --build build --config Release -j 6 --target llama-server llama-bench llama-cli > $B/build.log 2>&1
./build/bin/llama-server --version 2>&1 | tail -2
sha256sum build/bin/llama-server build/bin/llama-bench $(readlink -f build/bin/libggml-cuda.so)
echo BUILT $(date -Is)
