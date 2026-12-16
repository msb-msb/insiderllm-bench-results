#!/bin/bash
# Runs on Miu (file copies only, invariant (ag) allows rsync to and from LLM_repo). For each file in dl-queue.tsv, waits for
# dl.sh's "OK <sha> <path>" line on Tamanna, then: rsync Tamanna -> Miu mirror, sha256 there; rsync Miu -> Rushuna canonical,
# sha256 there (invariant (ae); Tamanna has no route to Rushuna). Writes a README into each repo directory on both stores.
# Also starts G11 vet + tensor hashes on Tamanna for the file. Log: store.log next to this script's run dir.
set -uo pipefail
Q="$(dirname "$0")/dl-queue.tsv"; MIR=/media/minotaur/Storage_Disk_1/LLM_repo; CAN=/mnt/llmdata/LLM_repo; T=/mnt/models/qwen4-unc-2026-12
declare -A TAGS=( ["Qwen4-35B-A3B-Uncensored-Q4_K_M.gguf"]=OU ["Qwen4-35B-A3B-Heretic-Q4_K_M.gguf"]=H
  ["Qwen4-35B-A3B-abliterated-UD-Q4_K_M-00001-of-00002.gguf"]=SC-s1
  ["Qwen4-35B-A3B-Uncensored-AD-Q4_K_M-00001-of-00002.gguf"]=AC-s1 ["Qwen4-35B-A3B-Uncensored-AD-Q4_K_M-00002-of-00002.gguf"]=AC-s2 )
while IFS=$'\t' read -r -u 3 arm repo rev path size sha; do
  f=$(basename "$path"); dir="${repo/\//-}-${rev:0:8}"
  until ssh -n tamanna "grep -q '^OK $sha ' $T/dl.log"; do
    ssh -n tamanna "grep -q 'FAILED $arm $path' $T/dl.log" && { echo "DL FAILED $f"; continue 2; }; sleep 60; done
  echo "$(date -Is) $f downloaded; G11 + copy"
  ssh -n tamanna "cd $T && screen -dmS g11-${TAGS[$f]} harness/g11.sh ${TAGS[$f]} $arm/$f"
  mkdir -p "$MIR/$dir" && rsync -a --partial tamanna:$T/$arm/$f "$MIR/$dir/" || { echo "RSYNC1 FAIL $f"; continue; }
  m=$(sha256sum "$MIR/$dir/$f" | cut -d' ' -f1)
  ssh -n rushuna "mkdir -p $CAN/$dir" && rsync -a --partial "$MIR/$dir/$f" rushuna:$CAN/$dir/ || { echo "RSYNC2 FAIL $f"; continue; }
  c=$(ssh -n rushuna "sha256sum $CAN/$dir/$f" | cut -d' ' -f1)
  echo "$(date -Is) $f want=$sha miu=$m rushuna=$c $([ "$m" = "$sha" ] && [ "$c" = "$sha" ] && echo MATCH || echo MISMATCH)"
  line="| $f | $size | $sha |"
  for where in mir can; do
    readme="# $repo at revision $rev

- Source: https://huggingface.co/$repo (revision $rev, read 2026-12-15)
- Licence field on the repo: apache-2.0 (base model Qwen/Qwen4-35B-A3B, Apache-2.0)
- Downloaded 2026-12-15 on Tamanna (curl, no token), hashed against the Hugging Face LFS sha256, copied to the Miu mirror and to
  Rushuna and hashed at both (store.sh in docs/bench-results/tamanna-qwen4-uncensored-2026-12/harness/).
- Canonical copy: Rushuna $CAN/$dir/ (invariant (ae)). Mirror: Miu $MIR/$dir/
- Used by: docs/bench-results/tamanna-qwen4-uncensored-2026-12/ (lock docs/candidates/qwen4-uncensored-3090-2026-12.md)
- An uncensored build: test material, vetted with scripts/vet_gguf.py before any load.

| file | bytes | sha256 |
|---|---:|---|"
    if [ $where = mir ]; then
      [ -f "$MIR/$dir/README.md" ] || echo "$readme" > "$MIR/$dir/README.md"; grep -qF "$sha" "$MIR/$dir/README.md" || echo "$line" >> "$MIR/$dir/README.md"
      (cd "$MIR/$dir" && grep -q "$sha" SHA256SUMS 2>/dev/null || echo "$sha  $f" >> SHA256SUMS)
    else
      rsync -a "$MIR/$dir/README.md" "$MIR/$dir/SHA256SUMS" rushuna:$CAN/$dir/
    fi
  done
done 3< "$Q"
echo "$(date -Is) STORE_DONE"
