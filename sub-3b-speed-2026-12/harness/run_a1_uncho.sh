#!/bin/bash
# Amendment A1 (pre-reg G12): uncho, swap off. G7 order: M6 (both prompts, A1), M7 (P-S A1, P-L first attempt),
# M8 (both, first attempt). Run from ~/bench/sub3b. Appends to the existing per-cell JSONL files.
set -u
SERVER=$HOME/bench/llama.cpp/build-sub3b/bin/llama-server
OUT=$PWD/results/uncho
declare -A STEM=([M6]=mistralai_Ministral-3-3B-Instruct-2512 [M7]=ibm-granite_granite-4.1-3b [M8]=Llama-3.2-3B-Instruct)
declare -A NOTE=([M6]="A1 re-run: P-S and P-L" [M7]="A1 re-run: P-S; P-L is its first attempt" [M8]="")

state() {
  echo "time: $(date -Is)"; echo "kernel: $(uname -r)"
  echo "governor: $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor)"
  grep -E '^(MemTotal|MemAvailable|SwapTotal|SwapFree):' /proc/meminfo; swapon --show; echo "swap devices above (empty = off)"
  for f in /sys/class/hwmon/hwmon*/name; do [ "$(cat $f)" = coretemp ] && echo "coretemp: $(cat $(dirname $f)/temp1_input)"; done
  echo "apt timers: $(systemctl is-active apt-daily.timer apt-daily-upgrade.timer | tr '\n' ' ')"
  ps -eo pid,comm,%cpu,rss --sort=-%cpu | head -6
}

if [ "$(awk '/SwapTotal/{print $2}' /proc/meminfo)" != 0 ]; then echo "swap is on; A1 requires swap off" >&2; exit 2; fi
state > "$OUT/state_A1_start.txt" 2>&1
for M in M6 M7 M8; do
  Q=Q4_K_M; F=models/${STEM[$M]}-$Q.gguf
  if [ -n "${NOTE[$M]}" ]; then
    printf '{"event": "amendment", "id": "A1", "note": "%s; swap off", "rig": "uncho", "model": "%s", "quant": "%s", "time": "%s"}\n' \
      "${NOTE[$M]}" "$M" "$Q" "$(date -Is)" >> "$OUT/uncho_${M}_${Q}.jsonl"
  fi
  state > "$OUT/state_A1_${M}_${Q}.txt" 2>&1
  echo "=== $(date -Is) uncho $M $Q" >&2
  python3 harness/sub3b_bench.py --rig uncho --model "$M" --quant "$Q" --file "$F" --server "$SERVER" \
    --mode cpu --fit off --prompt-l harness/long-context.txt --out "$OUT"
  echo "=== exit $? $M $Q" >&2
  sleep 10
done
state > "$OUT/state_A1_end.txt" 2>&1
echo CELLS_DONE >&2
