#!/bin/bash
# Qwen4-35B-A3B: unsloth UD-Q4_K_M (2 shards) + MTP Q8_0 at repo commit 85a51187, 8 ranged curls per file, assemble, hash.
set -euo pipefail
export TMPDIR=/mnt/models/tmp; mkdir -p $TMPDIR
REV=85a51187d937d87d799be9a10fa30732ee31432c
BASE=https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/$REV
D=/mnt/models/qwen4-2026-12-04/model; mkdir -p $D
get() { local path=$1 size=$2 want=$3; local f=$D/$(basename $path) P=$D/.parts-$(basename $path)
  [ -f $f ] && echo "$want  $(basename $path)" | (cd $D && sha256sum -c --quiet) && { echo "have $f"; return; }
  mkdir -p $P; echo "start $path $(date -Is)"
  local CH=$(( (size + 7) / 8 ))
  for i in 0 1 2 3 4 5 6 7; do s=$((i*CH)); e=$((s+CH-1)); [ $e -ge $size ] && e=$((size-1))
    env -u HF_TOKEN curl -sfL --retry 8 --retry-delay 10 -r $s-$e "$BASE/$path" -o $P/part.$i & done
  wait
  cat $P/part.{0..7} > $f; rm -r $P
  [ "$(stat -c %s $f)" = "$size" ] || { echo "SIZE MISMATCH $f"; exit 2; }
  echo "$want  $(basename $path)" | (cd $D && sha256sum -c) ; echo "done $path $(date -Is)"; }
get MTP/mtp-Qwen4-35B-A3B-Q8_0.gguf 2006805984 397b01d27efe1fc0f3f53bafb33f9d4f065cb1c22d7e4b5d042823e03b571f89
get UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf 11520258240 419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4
get UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf 23664328800 e726deb276e49404c7f4c9f9b095755f658504fc7a2debd81c23f50be45f7d76
cd $D && sha256sum *.gguf | tee SHA256SUMS
echo ALL_DONE $(date -Is)
