#!/bin/bash
# G7 luvia steps 3-4, run on Miu: once luvia asks (NEED_CONTROL), save its results to the record, delete luvia's IQ1_S
# shard 1, copy the Qwen 3.6 control while Miu has no invocation running, check its sha256, then mark CONTROL_STAGED.
# Safe to restart at any point.
set -u
REC=$HOME/Desktop/InsiderLLM/docs/bench-results/qwen4-lowend-2026-12/scored/luvia; mkdir -p "$REC"
S=$HOME/bench-models/qwen4-lowend-2026-12; C=Qwen3.6-35B-A3B-UD-Q4_K_M.gguf; D=Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf
X="ssh -o BatchMode=yes -o ConnectTimeout=20 -o ServerAliveInterval=30 luvia"; RO=bench/qwen4-lowend-scored
log() { echo "$(date '+%F %T %Z') stager: $*" | tee -a "$HOME/qwen4-lowend-2026-12/STAGER"; }
while :; do
  st=$($X "if [ -e $RO/CONTROL_STAGED ]; then echo staged; elif [ -e $RO/NEED_CONTROL ]; then echo need; else echo notyet; fi" 2>/dev/null)
  case "$st" in staged) log "already staged"; exit 0;; need) break;; esac
  sleep 300
done
# 2026-12-09 (Mark): wait for Miu's own slot, i.e. until Miu's first scored result exists, so nothing runs while he's working on Miu.
[ -e "$HOME/qwen4-lowend-2026-12/scored/results.jsonl" ] || log "luvia is waiting for its control; holding until Miu's run starts"
until [ -e "$HOME/qwen4-lowend-2026-12/scored/results.jsonl" ]; do sleep 60; done
until rsync -a "luvia:$RO/" "$REC/"; do log "results copy failed, retrying"; sleep 60; done
[ "$(sha256sum < "$REC/results.jsonl")" = "$($X "sha256sum < $RO/results.jsonl")" ] || { log "STOP results.jsonl differs"; exit 1; }
n=$(grep -cE '"tag": "L-IQ1-(lazy|ram)-[123]"' "$REC/results.jsonl"); [ "$n" = 6 ] || { log "STOP only $n of 6 IQ1_S results saved"; exit 1; }
[ "$(stat -c %s "$S/$D")" = 9752076384 ] && [ "$(stat -c %s "$S/$C")" = 22134528992 ] || { log "STOP Miu source copy missing"; exit 1; }
log "results saved on Miu ($n/6 IQ1_S); deleting luvia's $D"
$X "rm -f bench/qwen4-lowend/$D" || { log "STOP delete failed"; exit 1; }
exec 9> "$HOME/qwen4-lowend-2026-12/invocation.lock"; log "waiting for Miu to be between invocations"; flock 9
log "copying $C"
ok=1; for t in 1 2 3; do rsync -a --inplace --partial "$S/$C" luvia:bench/qwen4-lowend/ && { ok=0; break; }; sleep 60; done
flock -u 9; [ $ok = 0 ] || { log "copy failed"; exit 1; }
w=$(awk -v f=$C '{sub(/^\*/,"",$2)} $2==f{print $1}' "$S/SHA256SUMS.repo"); g=$($X "sha256sum bench/qwen4-lowend/$C" | cut -d' ' -f1)
[ -n "$w" ] && [ "$w" = "$g" ] || { log "STOP sha256 mismatch on luvia ($g)"; exit 1; }
$X "touch $RO/CONTROL_STAGED" && log "control staged and verified on luvia"
