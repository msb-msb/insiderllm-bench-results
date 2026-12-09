#!/bin/bash
# llama.cpp v1.1.1 (commit 1579b025) for sm_75 (GTX 1650) on Miu, CUDA 12.8, gcc 13.3. Recipe of the 12-04 build.sh, arch 75.
set -euo pipefail
export PATH=/usr/local/cuda-12.8/bin:$PATH
B=$HOME/qwen4-lowend-2026-12; WANT=1579b02545274244eb159d204218d8dfab37baf0
mkdir -p $B
[ -d $B/llama.cpp ] || git clone -q --reference-if-able $HOME/llama-bench-src --dissociate https://github.com/ggml-org/llama.cpp $B/llama.cpp
cd $B/llama.cpp && git fetch -q --tags && git checkout -q v1.1.1
h=$(git rev-parse HEAD); echo "HEAD $h describe $(git describe --tags) count $(git rev-list --count HEAD)"
[ "$h" = "$WANT" ] || { echo UNEXPECTED_COMMIT; exit 3; }
cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=75 -DGGML_NATIVE=OFF -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF -DLLAMA_USE_PREBUILT_UI=OFF \
  -DCMAKE_CUDA_COMPILER=/usr/local/cuda-12.8/bin/nvcc -DCMAKE_C_COMPILER=gcc-13 -DCMAKE_CXX_COMPILER=g++-13 -DCMAKE_CUDA_HOST_COMPILER=g++-13 > $B/cmake.log 2>&1
nice -n 10 cmake --build build --config Release -j 8 --target llama-server llama-bench llama-cli > $B/build.log 2>&1
./build/bin/llama-server --version 2>&1 | tail -2
sha256sum build/bin/llama-server build/bin/llama-bench $(readlink -f build/bin/libggml-cuda.so)
nvcc --version | tail -2; nvidia-smi --query-gpu=driver_version,uuid --format=csv,noheader
echo BUILT $(date -Is)
