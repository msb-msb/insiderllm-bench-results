#!/bin/bash
# cubie-a7a-llm-2026-12 G7 steps 3-4 on cubie (CPU cells, M1-Q8, M3 reported-only arms, E4B Q4_K_M fit test).
# Each cell: run_cell.sh, then check_cell.py; a void cell is re-run once (tag _r2), the second result stands.
set -uo pipefail
cd $HOME/bench; H=$HOME/bench; OUT=$H/cells; mkdir -p $OUT; LOG=$OUT/cells.jsonl
export COOL_MC=${COOL_MC:?set COOL_MC}
M1=models/Qwen_Qwen3.5-0.8B-Q4_K_M.gguf; M1Q8=models/Qwen_Qwen3.5-0.8B-Q8_0.gguf; M2=models/Qwen_Qwen3.5-2B-Q4_K_M.gguf
M3=models/Qwen_Qwen3.5-4B-Q4_K_M.gguf; M4=models/google_gemma-4-E2B-it-Q4_K_M.gguf; M5=models/google_gemma-4-E4B-it-Q4_K_M.gguf
cell() { # tag arm model kind [cap]
  local tag=$1; ./run_cell.sh $OUT $tag $2 $3 $4 ${5:-0} >/dev/null
  local j; j=$(python3 check_cell.py $OUT $tag); echo "$j" >> $LOG
  if echo "$j" | grep -q '"verdict": "void"' && [ "${NORERUN:-0}" = 0 ]; then
    ./run_cell.sh $OUT ${tag}_r2 $2 $3 $4 ${5:-0} >/dev/null; python3 check_cell.py $OUT ${tag}_r2 >> $LOG; fi; }
echo "{\"phase\": \"start\", \"t\": \"$(date -Is)\", \"COOL_MC\": $COOL_MC}" >> $LOG
for arm in T2-big T8-all T6-little; do for m in M1 M2 M3 M4; do f=${!m}
  cell ${arm}_${m}_prefill $arm $f prefill; cell ${arm}_${m}_decode $arm $f decode; done; done
best=$(python3 - $LOG <<'P'
import json,sys
b={}
for l in open(sys.argv[1]):
    d=json.loads(l)
    if d.get('tag','').endswith(('_M1_decode','_M1_decode_r2')):
        arm=d['tag'].split('_M1_')[0]
        for t in d['tests']:
            if t['n_depth']==512: b[arm]=t['avg_ts']   # r2 overwrites the voided first try
print(max(b,key=b.get))
P
)
echo "{\"phase\": \"M1-Q8 arm\", \"best\": \"$best\"}" >> $LOG
cell ${best}_M1Q8_prefill $best $M1Q8 prefill; cell ${best}_M1Q8_decode $best $M1Q8 decode
for v in "lmnone:-lm none" "repack0:--repack 0"; do n=${v%%:*}; export EXTRA="${v#*:}"
  cell RO-${n}_T2-big_M3_prefill T2-big $M3 prefill; cell RO-${n}_T2-big_M3_decode T2-big $M3 decode; done; unset EXTRA
echo "{\"phase\": \"E4B fit test\", \"t\": \"$(date -Is)\"}" >> $LOG
export NORERUN=1
for v in "default:" "lmnone:-lm none" "repack0:--repack 0"; do n=${v%%:*}; export EXTRA="${v#*:}"; s0=$(date +%s)
  cell FIT-${n}_T2-big_M5_prefill T2-big $M5 prefill 900
  left=$(( 2700 - ($(date +%s)-s0) )); [ $left -gt 900 ] && left=900
  if [ $left -gt 60 ]; then cell FIT-${n}_T2-big_M5_decode T2-big $M5 decode $left; else echo "{\"tag\": \"FIT-${n}_decode\", \"skipped\": \"45 min cap\"}" >> $LOG; fi
done; unset EXTRA NORERUN
echo "{\"phase\": \"done\", \"t\": \"$(date -Is)\"}" >> $LOG
