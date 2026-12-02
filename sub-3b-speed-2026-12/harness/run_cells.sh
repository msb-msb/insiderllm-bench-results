#!/bin/bash
# Scored-cell runner for sub-3b-speed-2026-12 (lock 37725671).
# Usage: run_cells.sh RIG cpu|gpu "Q4_K_M[ Q8_0]" SERVER_BIN
# Run from ~/bench/sub3b (models/ and harness/ beside it). Order per G7: M1 -> M8, Q4_K_M before Q8_0.
set -u
RIG=$1; MODE=$2; QUANTS=$3; SERVER=$4
OUT=$PWD/results/$RIG
mkdir -p "$OUT"

declare -A STEM=(
  [M1]=Qwen_Qwen3.5-0.8B [M2]=Qwen_Qwen3.5-2B [M3]=LFM3-1.7B [M4]=google_gemma-4-E2B-it
  [M5]=HuggingFaceTB_SmolLM3-3B [M6]=mistralai_Ministral-3-3B-Instruct-2512
  [M7]=ibm-granite_granite-4.1-3b [M8]=Llama-3.2-3B-Instruct
)

state() {
  echo "time: $(date -Is)"
  echo "kernel: $(uname -r)"
  echo "governor: $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null) driver: $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_driver 2>/dev/null)"
  grep -E '^(MemTotal|MemAvailable|SwapTotal|SwapFree):' /proc/meminfo
  echo "cpu: $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2)"
  for f in /sys/class/hwmon/hwmon*/name; do [ "$(cat $f)" = coretemp ] && echo "coretemp: $(cat $(dirname $f)/temp1_input)"; done
  echo "ollama: $(systemctl is-active ollama 2>/dev/null)  mycoswarm: $(systemctl is-active mycoswarm 2>/dev/null; systemctl --user is-active mycoswarm 2>/dev/null)"
  echo "apt timers: $(systemctl is-active apt-daily.timer apt-daily-upgrade.timer 2>/dev/null | tr '\n' ' ')"
  echo "server: $SERVER"; "$SERVER" --version 2>&1 | grep -E 'version|built'
  if [ "$MODE" = gpu ]; then
    nvidia-smi --query-gpu=name,driver_version,memory.used,memory.total,persistence_mode,power.limit,pcie.link.gen.max,pcie.link.width.max,temperature.gpu --format=csv
    nvidia-smi --query-compute-apps=pid,name,used_memory --format=csv
  fi
  echo "top cpu:"; ps -eo pid,comm,%cpu,rss --sort=-%cpu | head -6
}

state > "$OUT/state_start.txt" 2>&1
( cd models && sha256sum -c SHA256SUMS ) > "$OUT/working_copies_sha256.txt" 2>&1

for Q in $QUANTS; do
  for M in M1 M2 M3 M4 M5 M6 M7 M8; do
    F=models/${STEM[$M]}-$Q.gguf
    echo "=== $(date -Is) $RIG $M $Q" >&2
    state > "$OUT/state_${M}_${Q}.txt" 2>&1
    python3 harness/sub3b_bench.py --rig "$RIG" --model "$M" --quant "$Q" --file "$F" --server "$SERVER" \
      --mode "$MODE" --fit off --prompt-l harness/long-context.txt --out "$OUT"
    echo "=== exit $? $M $Q" >&2
    sleep 10
  done
done
state > "$OUT/state_end.txt" 2>&1
echo CELLS_DONE >&2
