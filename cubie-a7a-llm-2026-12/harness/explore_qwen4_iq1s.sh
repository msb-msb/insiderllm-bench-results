#!/bin/bash
# EXPLORATORY, NOT PRE-REGISTERED (Mark, 2026-12-22). Runs on cubie after chain.sh: Qwen 4 35B-A3B UD-IQ1_S,
# T2-big, llama-bench -p 0 -n 32 -d 512 -r 1, mmap on, then one llama-cli greedy sample (-n 32 --temp 0 -s 42,
# refrigerator prompt). One 20-minute cap covers both. Not part of the cubie-a7a-llm-2026-12 lock.
set -uo pipefail
cd $HOME/bench; OUT=$HOME/bench/cells/EXPLORATORY-not-preregistered-qwen4-35b-a3b-iq1s; mkdir -p $OUT; H=$HOME/bench
B=$H/llama.cpp-7b923e60/build-cpu/bin; M=$H/models/qwen4/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf
echo "EXPLORATORY, NOT PRE-REGISTERED. start $(date -Is)" > $OUT/README.txt
deadline=$(( $(date +%s) + 1200 ))
w0=$(date +%s); while [ $(cat /sys/class/thermal/thermal_zone0/temp) -ge 40000 ] || [ $(cat /sys/class/thermal/thermal_zone3/temp) -ge 40000 ]; do [ $(( $(date +%s)-w0 )) -ge 600 ] && break; sleep 1; done
echo "cooldown waited $(( $(date +%s)-w0 ))s (before the 20-min cap starts)" >> $OUT/README.txt; deadline=$(( $(date +%s) + 1200 ))
taskset -c 6,7 $B/llama-bench -m $M -t 2 -p 0 -n 32 -d 512 -r 1 -ngl 0 -o jsonl > $OUT/EXPLORATORY-bench.jsonl 2> $OUT/EXPLORATORY-bench.err &
P=$!; ./sampler.sh $P $OUT/EXPLORATORY-bench.csv 48000 &
while kill -0 $P 2>/dev/null; do [ $(date +%s) -ge $deadline ] && { kill $P; echo "CAP_KILL bench $(date -Is)" >> $OUT/README.txt; }; sleep 2; done; wait $P; echo "bench rc=$? $(date -Is)" >> $OUT/README.txt; sleep 2
left=$(( deadline - $(date +%s) ))
if [ $left -gt 30 ]; then
  taskset -c 6,7 timeout $left $B/llama-cli -m $M -t 2 -ngl 0 -p "Explain in three short paragraphs how a refrigerator keeps food cold." -n 32 --temp 0 -s 42 -st --simple-io > $OUT/EXPLORATORY-cli-sample.txt 2> $OUT/EXPLORATORY-cli.err &
  P=$!; ./sampler.sh $P $OUT/EXPLORATORY-cli.csv 48000 & wait $P; echo "cli rc=$? (124 = cap) $(date -Is)" >> $OUT/README.txt
else echo "cli skipped: 20-min cap used by the bench" >> $OUT/README.txt; fi
echo "EXPLORE_DONE $(date -Is)" >> $OUT/README.txt
