#!/bin/bash
# (ae) working copies on Miu's NVMe from the LLM_repo mirror; sha256 checked against the repo SHA256SUMS.
set -u; cd /home/minotaur/bench-models/qwen4-lowend-2026-12
for f in /media/minotaur/Storage_Disk_1/LLM_repo/unsloth-Qwen4-35B-A3B-GGUF/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf /media/minotaur/Storage_Disk_1/LLM_repo/unsloth-Qwen4-35B-A3B-GGUF/Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf /media/minotaur/Storage_Disk_1/LLM_repo/unsloth-Qwen4-35B-A3B-GGUF/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf /media/minotaur/Storage_Disk_1/LLM_repo/from-miu/bench-models/Qwen3.6-35B-A3B-UD-Q4_K_M.gguf; do
  echo "$(date -Is) copy $f"; ionice -c3 nice -n 19 cp --preserve=timestamps "$f" . || echo "COPY_FAIL $f"
done
ln -sf Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf Qwen4-35B-A3B-UD-IQ1_S-00002-of-00002.gguf
echo "$(date -Is) hashing"
ionice -c3 nice -n 19 sha256sum Qwen4-35B-A3B-UD-Q4_K_M-0000{1,2}-of-00002.gguf Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf Qwen3.6-35B-A3B-UD-Q4_K_M.gguf > SHA256SUMS.local
( grep -hE 'Qwen4-35B-A3B-UD-(Q4_K_M|IQ1_S)-' /media/minotaur/Storage_Disk_1/LLM_repo/unsloth-Qwen4-35B-A3B-GGUF/SHA256SUMS; grep -h 'Qwen3.6-35B-A3B-UD-Q4_K_M' /media/minotaur/Storage_Disk_1/LLM_repo/from-miu/bench-models/SHA256SUMS ) > SHA256SUMS.repo
sha256sum -c SHA256SUMS.repo && echo COPY_VERIFIED || echo COPY_HASH_MISMATCH
echo "$(date -Is) done"
