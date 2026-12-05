#!/bin/bash
# Placement-control quant: UD-IQ1_S shard 1 only (its shard 2 is byte-identical to UD-Q4_K_M's n-gram table, sha256 419b9385...). Runs after dl.sh.
set -euo pipefail
export TMPDIR=/mnt/models/tmp
# (wait loop removed 10:05: run in parallel with dl.sh for more connections)
REV=85a51187d937d87d799be9a10fa30732ee31432c
U=https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/$REV/UD-IQ1_S/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf
D=/mnt/models/qwen4-2026-12-04/model-iq1s; mkdir -p $D; P=$D/.parts; mkdir -p $P
SIZE=9752076384; WANT=83f6df72874c45d9340bb44a4de493a20484422035cb1c9b25cbf36d807a9a96; F=$D/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf
echo "start $(date -Is)"; CH=$(( (SIZE + 7) / 8 ))
for i in 0 1 2 3 4 5 6 7; do s=$((i*CH)); e=$((s+CH-1)); [ $e -ge $SIZE ] && e=$((SIZE-1))
  env -u HF_TOKEN curl -sfL --retry 8 --retry-delay 10 -r $s-$e "$U" -o $P/part.$i & done
wait; cat $P/part.{0..7} > $F; rm -r $P
[ "$(stat -c %s $F)" = "$SIZE" ] || { echo SIZE_MISMATCH; exit 2; }
echo "$WANT  $(basename $F)" | (cd $D && sha256sum -c) && (cd $D && sha256sum *.gguf > SHA256SUMS)
echo ALL_DONE $(date -Is)
