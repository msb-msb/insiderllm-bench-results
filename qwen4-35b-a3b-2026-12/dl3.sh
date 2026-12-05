#!/bin/bash
# Re-download of UD-Q4_K_M shard 1 after dl.sh's SIZE MISMATCH (16,060,435,416 of 23,664,328,800 B at 12:22; dl.sh removed
# its parts before checking the size). 24 parts, each resumed with -C - and looped until it has exactly its length;
# parts are kept until the assembled file's sha256 matches.
set -uo pipefail
export TMPDIR=/mnt/models/tmp
REV=85a51187d937d87d799be9a10fa30732ee31432c
U=https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/$REV/UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf
D=/mnt/models/qwen4-2026-12-04/model; P=$D/.parts3; mkdir -p $P
SIZE=23664328800; WANT=e726deb276e49404c7f4c9f9b095755f658504fc7a2debd81c23f50be45f7d76; N=24
F=$D/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf
CH=$(( (SIZE + N - 1) / N ))
part() { local i=$1 s=$(( i*CH )) e=$(( (i+1)*CH - 1 )); [ $e -ge $SIZE ] && e=$((SIZE-1)); local want=$(( e-s+1 )) f=$P/part.$(printf %02d $i)
  for try in $(seq 1 60); do
    local have=0; [ -f $f ] && have=$(stat -c %s $f)
    [ $have -eq $want ] && return 0
    [ $have -gt $want ] && { mv $f $f.toolong.$try; have=0; }
    env -u HF_TOKEN curl -sfL --retry 3 --retry-delay 5 -r $(( s+have ))-$e "$U" >> $f || sleep 10
  done; echo "PART $i GAVE UP at $(stat -c %s $f) of $want"; return 1; }
echo "start $(date -Is)"
for i in $(seq 0 $((N-1))); do part $i & [ $(( (i+1) % 12 )) -eq 0 ] && wait; done; wait
for i in $(seq 0 $((N-1))); do f=$P/part.$(printf %02d $i); s=$(( i*CH )); e=$(( (i+1)*CH - 1 )); [ $e -ge $SIZE ] && e=$((SIZE-1))
  [ "$(stat -c %s $f)" -eq $(( e-s+1 )) ] || { echo "PART $i SHORT"; exit 2; }; done
cat $P/part.?? > $F.tmp && [ "$(stat -c %s $F.tmp)" = "$SIZE" ] || { echo "ASSEMBLE SIZE MISMATCH"; exit 3; }
got=$(sha256sum $F.tmp | cut -d" " -f1); [ "$got" = "$WANT" ] || { echo "HASH MISMATCH $got (parts kept)"; exit 4; }
mv $F.tmp $F && rm -r $P && echo "$WANT  $(basename $F)" && echo ALL_DONE $(date -Is)
