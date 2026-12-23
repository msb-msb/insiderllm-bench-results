#!/bin/bash
# cubie-a7a-llm-2026-12 G7 steps 5-6 after run_cells.sh: cold load, sustained arm, Vulkan arm.
set -uo pipefail
cd $HOME/bench; export COOL_MC=${COOL_MC:-40000}
while ! grep -q '"phase": "done"' cells/cells.jsonl 2>/dev/null; do sleep 30; done
./cold_load.sh
N=$(python3 - <<'P'
import json,math
r=None
for l in open('cells/cells.jsonl'):
    d=json.loads(l)
    if d.get('tag','') in ('T8-all_M2_decode','T8-all_M2_decode_r2'):
        for t in d['tests']:
            if t['n_depth']==512: r=t['avg_ts']
per=128/r+6   # one tg128 rep plus model reload and warm-up, seconds (estimate)
print(max(1,math.ceil(690/per)))
P
)
echo "sustained reps $N" >> cells/chain.log
./sustained.sh $N
./vulkan.sh
echo "CHAIN_DONE $(date -Is)" >> cells/chain.log
