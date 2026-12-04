#!/bin/bash
# luvia driver for sub-3b-speed-2026-12 (lock 37725671), run on Miu. luvia's disk can't hold the set, so one file at
# a time: copy from LLM_repo -> sha256 on luvia (logged, must match G4) -> run the cell on luvia -> delete the copy.
# Order per G7, as on Rushuna: all Q4_K_M M1 -> M8, then all Q8_0 M1 -> M8.
set -u
REPO=/media/minotaur/Storage_Disk_1/LLM_repo
REC=/home/minotaur/Desktop/InsiderLLM/docs/bench-results/sub-3b-speed-2026-12
LOG=$REC/luvia/driver.log
mkdir -p "$REC/luvia"
SSH="ssh -o ServerAliveInterval=30 -o ServerAliveCountMax=10 luvia"

declare -A DIR=([M1]=qwen3.5-0.8b-gguf [M2]=qwen3.5-2b-gguf [M3]=lfm3-1.7b-gguf [M4]=gemma-4-e2b-it-gguf
  [M5]=smollm3-3b-gguf [M6]=ministral-3-3b-instruct-2512-gguf [M7]=granite-4.1-3b-gguf [M8]=llama-3.2-3b-instruct-gguf)
declare -A STEM=([M1]=Qwen_Qwen3.5-0.8B [M2]=Qwen_Qwen3.5-2B [M3]=LFM3-1.7B [M4]=google_gemma-4-E2B-it
  [M5]=HuggingFaceTB_SmolLM3-3B [M6]=mistralai_Ministral-3-3B-Instruct-2512 [M7]=ibm-granite_granite-4.1-3b
  [M8]=Llama-3.2-3B-Instruct)
declare -A SHA=(
  [M1_Q4_K_M]=fb044e93939a70469c905781334f5de1e6c8b608ced6cbc8c9249bd4127d9526 [M1_Q8_0]=7182e2362766bb9569209bbc24cf1a4cdfbb8ab161babdb2080c84fa62c08c2f
  [M2_Q4_K_M]=57a1085840f497d764a7fc5d346922dbde961efb54cc792ea81d694fd846a1d8 [M2_Q8_0]=be647507ce6cde229b838924d47bfff9763171105563f7f908670dae57c4dbe2
  [M3_Q4_K_M]=3793e1e6e2266919d6e015287221b41100175a98eddaba92e111aed3b05c93c4 [M3_Q8_0]=8f6b24182258205e9e01e21f1f24a1f208c1e8115578825d202ce39976af20b6
  [M4_Q4_K_M]=923c4c86177d2ee173a7f5b4fa3d0ac65f5962ab15e6d6a5bc250aec4fd7bf7e [M4_Q8_0]=bb145c0e8c2ede3b6992b881f7eefe6b33275eeb9998f450b5c72f4eb1d78732
  [M5_Q4_K_M]=519732558d5fa7420ab058e1b776dcfe73da78013c2fe59c7ca43c325ef89132 [M5_Q8_0]=32056df2ec827a1f7c14b6b7f48239fe1d288aba086c811c96a61a8c9df6c733
  [M6_Q4_K_M]=fec9d28c7f8dab7c6857d54b56c8264cce57d6f6d9003bd4110f6457f071c65a [M6_Q8_0]=28d3ed224a1dc2995f3ca2a2414dbbbeddf17a5796efe7d3bfa588ddc81d9957
  [M7_Q4_K_M]=d5c3d3d2442cd398331548df3e2f7059225bf097dfe03d9135586e31e43f9465 [M7_Q8_0]=69b3aef4cc576457417db283504dd67a721cdc3e3591538472011b3283ec725c
  [M8_Q4_K_M]=6c1a2b41161032677be168d354123594c0e6e67d2b9227c84f296ad037c728ff [M8_Q8_0]=b5607b5090a8280063fff2d706bb3408ca6542341b06aab39c3eca0a28575921
)

STATE='echo "time: $(date -Is)"; uname -r; echo "governor: $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor)"
grep -E "^(MemTotal|MemAvailable|SwapTotal|SwapFree):" /proc/meminfo; grep -E "pswp" /proc/vmstat
for f in /sys/class/hwmon/hwmon*/name; do [ "$(cat $f)" = coretemp ] && echo "coretemp: $(cat $(dirname $f)/temp1_input)"; done
echo "ollama: $(systemctl is-active ollama)"; echo "apt timers: $(systemctl is-active apt-daily.timer apt-daily-upgrade.timer | tr "\n" " ")"
df -h / | tail -1; ps -eo pid,comm,%cpu,rss --sort=-%cpu | head -6'

log() { echo "$(date -Is) $*" | tee -a "$LOG"; }

$SSH "$STATE" > "$REC/luvia/state_start.txt" 2>&1
$SSH "~/bench/llama.cpp/build/bin/llama-server --version" >> "$REC/luvia/state_start.txt" 2>&1
for Q in Q4_K_M Q8_0; do
  for M in M1 M2 M3 M4 M5 M6 M7 M8; do
    F=${STEM[$M]}-$Q.gguf
    log "stage $M $Q $F"
    rsync -a "$REPO/${DIR[$M]}/$F" luvia:bench/sub3b/models/ || { log "rsync failed $F"; exit 1; }
    got=$($SSH "sha256sum ~/bench/sub3b/models/$F" | cut -d' ' -f1)
    if [ "$got" != "${SHA[${M}_$Q]}" ]; then log "SHA MISMATCH $F got $got"; exit 1; fi
    log "sha256 OK on luvia $F $got"
    $SSH "$STATE" > "$REC/luvia/state_${M}_${Q}.txt" 2>&1
    $SSH "cd ~/bench/sub3b && python3 harness/sub3b_bench.py --rig luvia --model $M --quant $Q --file models/$F \
      --server \$HOME/bench/llama.cpp/build/bin/llama-server --mode cpu --fit off --prompt-l harness/long-context.txt \
      --out results/luvia" >> "$LOG" 2>&1
    rc=$?
    log "harness exit $rc $M $Q"
    $SSH "tail -1 ~/bench/sub3b/results/luvia/luvia_${M}_${Q}.jsonl | grep -q '\"event\": \"end\"'" || { log "no end event $M $Q; stopping"; exit 1; }
    $SSH "rm -f ~/bench/sub3b/models/$F" && log "deleted working copy $F"
    sleep 10
  done
done
$SSH "$STATE" > "$REC/luvia/state_end.txt" 2>&1
rsync -a luvia:bench/sub3b/results/luvia/ "$REC/luvia/"
log CELLS_DONE
