#!/bin/bash
# Plan: ../PLAN.md. Output: ~/qwen36-2026-12-31/out/
W=$HOME/qwen36-2026-12-31; O=$W/out; mkdir -p $O; B=$HOME/llama-v1.3.0/build/bin
X=$HOME/agent-27b-2026-12-28/model/Qwen3.6-27B-UD-Q4_K_XL.gguf; T=$W/mtp/Qwen3.6-27B-MTP-Q4_K_M.gguf; H=$W/harness; P=18115
log(){ echo "$(date -Is) $*" | tee -a $O/run.log; }
[ "$(systemctl is-active apt-daily.timer apt-daily-upgrade.timer unattended-upgrades | sort -u)" = inactive ] || { log "timers on, stop"; exit 1; }
[ "$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 200 ] || { log "GPU busy, stop"; exit 1; }
log "start $(nvidia-smi --query-gpu=power.limit,persistence_mode,driver_version --format=csv,noheader)"; cat $X $T > /dev/null
for f in X T; do
  $B/llama-bench -m ${!f} -ngl 99 -fa 1 -p 512 -n 16 -r 1 > $O/warm-$f.txt 2>&1
  $B/llama-bench -m ${!f} -ngl 99 -fa 1 -p 2048 -n 128 -d 0,32768 -r 3 -o jsonl > $O/Q1-$f.jsonl 2> $O/Q1-$f.err || log "FAIL Q1 $f"; log "Q1 $f done"
done
arm(){ # name round flags
  n=$1; r=$2; shift 2
  $B/llama-server -m $T -ngl 99 -c 10000 -fa on -np 1 --fit off --host 127.0.0.1 --port $P "$@" > $O/Q2-$n-r$r.server.log 2>&1 & s=$!
  for i in $(seq 120); do curl -sf http://127.0.0.1:$P/health > /dev/null && break; kill -0 $s 2>/dev/null || break; sleep 1; done
  curl -s http://127.0.0.1:$P/completion -d '{"prompt":"Write a short story about a dog.","n_predict":64,"temperature":0,"cache_prompt":false}' > /dev/null
  python3 $H/nine_prompts.py --url http://127.0.0.1:$P --out $O/Q2-$n-r$r.json > $O/Q2-$n-r$r.txt 2>&1 || log "FAIL Q2 $n r$r"
  nvidia-smi --query-gpu=memory.used,temperature.gpu --format=csv,noheader >> $O/Q2-$n-r$r.txt; kill $s; wait $s 2>/dev/null; sleep 3; log "Q2 $n r$r done"; }
m2="--spec-type draft-mtp --spec-draft-n-max 2"; m3="--spec-type draft-mtp --spec-draft-n-max 3"
arm base 1; arm n2 1 $m2; arm n3 1 $m3
arm n3 2 $m3; arm base 2; arm n2 2 $m2
arm n2 3 $m2; arm n3 3 $m3; arm base 3
python3 $H/ctx_search.py $B/llama-server $X $O | tee $O/Q3-ctx.txt; log "Q3 done"
log "QWEN36 DONE"
