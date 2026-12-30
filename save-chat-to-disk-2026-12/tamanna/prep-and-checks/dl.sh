set -e
R=600b0020115fd6b17f0752848fe7b5a1be686bcd; F=Llama-3.1-8B-Instruct-Q4_K_M.gguf; S=4920739200; N=8
U=https://huggingface.co/unsloth/Llama-3.1-8B-Instruct-GGUF/resolve/$R/$F
for i in $(seq 0 $((N-1))); do a=$((S*i/N)); b=$((S*(i+1)/N-1)); curl -sfL --retry 5 -r $a-$b "$U" -o dl/p$i & done; wait
cat dl/p0 dl/p1 dl/p2 dl/p3 dl/p4 dl/p5 dl/p6 dl/p7 > model/$F
echo "b3bdbf23b47d7e6bb791c99b206deb169cd5a96362a9e3399028df2faacdc506  model/$F" | sha256sum -c && echo DL_OK
