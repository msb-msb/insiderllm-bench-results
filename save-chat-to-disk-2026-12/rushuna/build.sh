set -euo pipefail
D=$HOME/save-chat-2026-12; mkdir -p $D; cd $D
[ -d llama.cpp ] || git clone -q https://github.com/ggml-org/llama.cpp llama.cpp
cd llama.cpp; git checkout -q b13805; git rev-parse HEAD > ../COMMIT; git describe --tags >> ../COMMIT
if [ -x $HOME/cmake/bin/cmake ]; then CM=$HOME/cmake/bin/cmake; NV=$HOME/cuda-12.8/bin/nvcc; else CM=cmake; NV=/usr/bin/nvcc; fi
$CM -B build -DCMAKE_BUILD_TYPE=Release -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=86 -DCMAKE_CUDA_COMPILER=$NV \
 -DCMAKE_CUDA_HOST_COMPILER=/usr/bin/g++-13 -DCMAKE_C_COMPILER=/usr/bin/gcc-13 -DCMAKE_CXX_COMPILER=/usr/bin/g++-13 \
 -DGGML_NATIVE=ON -DLLAMA_BUILD_UI=OFF -DLLAMA_USE_PREBUILT_UI=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF
$CM --build build -j $(($(nproc)-1)) --target llama-server llama-tokenize llama-bench
build/bin/llama-server --version; echo BUILD_OK
