#!/bin/bash
# cubie-a7a-llm-2026-12 G5 sustained thermal arm: M2, T8-all, back-to-back decode tg128, 10-12 min. Usage: sustained.sh REPS
set -uo pipefail
cd $HOME/bench; OUT=$HOME/bench/cells/sustained; mkdir -p $OUT; N=$1
w0=$(date +%s); while [ $(cat /sys/class/thermal/thermal_zone0/temp) -ge ${COOL_MC:?} ] || [ $(cat /sys/class/thermal/thermal_zone3/temp) -ge $COOL_MC ]; do [ $(( $(date +%s)-w0 )) -ge 600 ] && break; sleep 1; done
echo "start cooldown_waited_s=$(( $(date +%s)-w0 )) cpul=$(cat /sys/class/thermal/thermal_zone0/temp) cpub=$(cat /sys/class/thermal/thermal_zone3/temp) $(date -Is) reps=$N" > $OUT/events.txt
# one JSON line per repetition (t_start = when that rep began, model reload included): run reps singly so per-minute decode can be read
( for i in $(seq $N); do $HOME/bench/llama.cpp-7b923e60/build-cpu/bin/llama-bench -m models/Qwen_Qwen3.5-2B-Q4_K_M.gguf -t 8 -p 0 -n 128 -r 1 -o jsonl | sed "s/^{/{\"t_start\": $(date +%s.%N), /" ; done ) > $OUT/reps.jsonl 2> $OUT/reps.err &
P=$!; ./sampler.sh $P $OUT/sustained.csv 48000; wait $P; echo "end $(date -Is)" >> $OUT/events.txt
