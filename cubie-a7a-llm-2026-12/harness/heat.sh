#!/bin/bash
# cubie-a7a-llm-2026-12 pre-lock worst-case thermal check, fan on (reported only, Mark 2026-12-22).
# A: fresh 8-thread CPU build of llama.cpp (same flags as build.sh) into build-heat, sampler on.
# B: after cooldown to fan-on idle + margin, 300 s of back-to-back llama-bench pp512 on M2 at -t 8, sampler on.
set -uo pipefail
cd $HOME/bench; H=$HOME/bench; OUT=$H/s0/heat; mkdir -p $OUT; L=$H/llama.cpp-7b923e60
COOL=${COOL_MC:-40000}
cool() { local w0=$(date +%s); while :; do a=$(cat /sys/class/thermal/thermal_zone0/temp); b=$(cat /sys/class/thermal/thermal_zone3/temp)
  [ $a -lt $COOL ] && [ $b -lt $COOL ] && break; [ $(( $(date +%s)-w0 )) -ge 900 ] && break; sleep 1; done
  echo "cooldown $1 waited $(( $(date +%s)-w0 ))s cpul=$a cpub=$b limit=$COOL" >> $OUT/events.txt; }
cool A
( cd $L && rm -rf build-heat && cmake -B build-heat -DGGML_NATIVE=ON -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF -DLLAMA_USE_PREBUILT_UI=OFF > $OUT/A-cmake.log 2>&1 && \
  cmake --build build-heat --config Release -j 8 --target llama-bench llama-cli llama-server > $OUT/A-build.log 2>&1 ) &
P=$!; echo "A start $(date -Is)" >> $OUT/events.txt; $H/sampler.sh $P $OUT/A.csv 48000 & wait $P; echo "A end $(date -Is) rc=$?" >> $OUT/events.txt; sleep 2
rm -rf $L/build-heat
cool B
( end=$(( $(date +%s)+300 )); while [ $(date +%s) -lt $end ]; do $L/build-cpu/bin/llama-bench -m $H/models/Qwen_Qwen3.5-2B-Q4_K_M.gguf -t 8 -p 512 -n 0 -r 1 -o jsonl >> $OUT/B.jsonl 2>> $OUT/B.err; done ) &
P=$!; echo "B start $(date -Is)" >> $OUT/events.txt; $H/sampler.sh $P $OUT/B.csv 48000 & wait $P; echo "B end $(date -Is)" >> $OUT/events.txt
echo HEAT_DONE $(date -Is) >> $OUT/events.txt
