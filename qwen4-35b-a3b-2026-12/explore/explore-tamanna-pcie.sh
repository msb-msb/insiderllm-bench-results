#!/bin/bash
# EXPLORATORY (post-scoring, 2026-12-04): does the -gpu arm move the n-gram table across PCIe each pass?
# nvidia-smi dmon PCIe rx/tx (MB/s, 1 s) during tg128 d=0 of T-IQ1-gpu and T-IQ1-ram. Not scored; no band.
set -u
R=/mnt/models/qwen4-2026-12-04; B=$R/llama.cpp/build/bin; M=$R/model-iq1s/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf
O=$R/run-explore; mkdir -p $O; export LD_LIBRARY_PATH=$B
for arm in gpu ram gpu; do
  if [ $arm = gpu ]; then X="-lzm off -ot per_layer_token_embd=CUDA0"; else X="-lzm off"; fi
  tag=T-IQ1-$arm-pcie-$(date +%H%M%S)
  nvidia-smi dmon -s t -d 1 > $O/$tag.dmon & D=$!
  $B/llama-bench -m $M -ngl 99 -fa 1 -p 0 -n 64 -d 0 -r 1 $X -o json > $O/$tag.json 2> $O/$tag.err; echo "$tag rc=$?" >> $O/pcie.log
  kill $D; sleep 3
done
echo DONE >> $O/pcie.log
