#!/bin/bash
# cubie-a7a-llm-2026-12 G7 step 7: luvia baseline, same files, same four tests, -t 8, no taskset, no cooldown.
set -uo pipefail
cd $HOME/bench; OUT=$HOME/bench/cubie-cells; mkdir -p $OUT; LOG=$OUT/cells.jsonl
export BIN=$HOME/bench/llama.cpp-7b923e60/build/bin/llama-bench COOL_MC=0
echo "{\"phase\": \"start\", \"t\": \"$(date -Is)\"}" >> $LOG
for f in Qwen_Qwen3.5-0.8B-Q4_K_M Qwen_Qwen3.5-0.8B-Q8_0 Qwen_Qwen3.5-2B-Q4_K_M Qwen_Qwen3.5-4B-Q4_K_M google_gemma-4-E2B-it-Q4_K_M google_gemma-4-E4B-it-Q4_K_M; do
  for k in prefill decode; do t=luvia-T8_${f}_$k
    ./run_cell.sh $OUT $t luvia-T8 models-cubie/$f.gguf $k >/dev/null; j=$(python3 check_cell.py $OUT $t --no-thermal); echo "$j" >> $LOG
    if echo "$j" | grep -q '"verdict": "void"'; then ./run_cell.sh $OUT ${t}_r2 luvia-T8 models-cubie/$f.gguf $k >/dev/null; python3 check_cell.py $OUT ${t}_r2 --no-thermal >> $LOG; fi
  done; done
echo "{\"phase\": \"done\", \"t\": \"$(date -Is)\"}" >> $LOG
