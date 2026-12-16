#!/bin/bash
# Downloads every file in dl-queue.tsv (arm, repo, pinned revision, path, bytes, sha256 = HF LFS oid) to
# /mnt/models/qwen4-unc-2026-12/<arm>/ on Tamanna: 24 ranged parts per file (12 at a time), each resumed with -C-style
# offsets until it has exactly its length; assembled file must match size and sha256, else parts are kept.
# No token (env -u HF_TOKEN). Recipe from qwen4-35b-a3b-2026-12 dl3.sh. Canonical copy then goes to Rushuna LLM_repo (ae).
set -uo pipefail
export TMPDIR=/mnt/models/tmp; mkdir -p $TMPDIR
M=/mnt/models/qwen4-unc-2026-12; N=24
dl() { local arm=$1 repo=$2 rev=$3 path=$4 SIZE=$5 WANT=$6
  local U="https://huggingface.co/$repo/resolve/$rev/$path" D=$M/$arm; local F=$D/$(basename $path) P=$D/.parts-$(basename $path)
  mkdir -p $D $P
  [ -f $F ] && [ "$(sha256sum $F | cut -d' ' -f1)" = "$WANT" ] && { echo "HAVE $F"; return 0; }
  local CH=$(( (SIZE + N - 1) / N ))
  part() { local i=$1 s=$(( i*CH )) e=$(( (i+1)*CH - 1 )); [ $e -ge $SIZE ] && e=$((SIZE-1)); local want=$(( e-s+1 )) f=$P/part.$(printf %02d $i)
    for try in $(seq 1 60); do
      local have=0; [ -f $f ] && have=$(stat -c %s $f)
      [ $have -eq $want ] && return 0
      [ $have -gt $want ] && { mv $f $f.toolong.$try; have=0; }
      env -u HF_TOKEN curl -sfL --retry 3 --retry-delay 5 -r $(( s+have ))-$e "$U" >> $f || sleep 10
    done; echo "PART $i GAVE UP"; return 1; }
  echo "start $arm $path $(date -Is)"
  for i in $(seq 0 $((N-1))); do part $i & [ $(( (i+1) % 12 )) -eq 0 ] && wait; done; wait
  for i in $(seq 0 $((N-1))); do local s=$(( i*CH )) e=$(( (i+1)*CH - 1 )); [ $e -ge $SIZE ] && e=$((SIZE-1))
    [ "$(stat -c %s $P/part.$(printf %02d $i))" -eq $(( e-s+1 )) ] || { echo "PART $i SHORT $path"; return 2; }; done
  cat $P/part.?? > $F.tmp && [ "$(stat -c %s $F.tmp)" = "$SIZE" ] || { echo "ASSEMBLE SIZE MISMATCH $path"; return 3; }
  local got=$(sha256sum $F.tmp | cut -d" " -f1); [ "$got" = "$WANT" ] || { echo "HASH MISMATCH $path $got (parts kept)"; return 4; }
  mv $F.tmp $F && rm -r $P && echo "OK $WANT  $F $(date -Is)"; }
while IFS=$'\t' read -r arm repo rev path size sha; do dl "$arm" "$repo" "$rev" "$path" "$size" "$sha" || echo "FAILED $arm $path"; done < "$(dirname "$0")/dl-queue.tsv"
echo ALL_DONE $(date -Is)
