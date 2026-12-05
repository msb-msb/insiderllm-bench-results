#!/bin/bash
# llama.cpp v1.1.1 (commit 1579b025) for sm_86 on Tamanna, same recipe as tamanna-llamacpp-v1-mtp-2026-11/build.sh.
set -euo pipefail
export TMPDIR=/mnt/models/tmp; mkdir -p $TMPDIR
B=/mnt/models/qwen4-2026-12-04; WANT=1579b02545274244eb159d204218d8dfab37baf0
[ -d $B/llama.cpp ] || git clone -q https://github.com/ggml-org/llama.cpp $B/llama.cpp
cd $B/llama.cpp && git fetch -q --tags && git checkout -q v1.1.1
h=$(git rev-parse HEAD); echo "HEAD $h describe $(git describe --tags) count $(git rev-list --count HEAD)"
[ "$h" = "$WANT" ] || { echo UNEXPECTED_COMMIT; exit 3; }
cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=86 -DGGML_NATIVE=OFF -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF -DLLAMA_USE_PREBUILT_UI=OFF \
  -DCMAKE_C_COMPILER=gcc-13 -DCMAKE_CXX_COMPILER=g++-13 -DCMAKE_CUDA_HOST_COMPILER=g++-13 > $B/cmake.log 2>&1
nice -n 10 cmake --build build --config Release -j 8 --target llama-server llama-bench llama-cli > $B/build.log 2>&1
./build/bin/llama-server --version 2>&1 | tail -2
sha256sum build/bin/llama-server build/bin/llama-bench $(readlink -f build/bin/libggml-cuda.so)
echo BUILT $(date -Is)
