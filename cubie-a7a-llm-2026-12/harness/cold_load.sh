#!/bin/bash
# cubie-a7a-llm-2026-12 G5 cold load + card sequential read (amendment: per-file eviction, no sudo).
set -uo pipefail
cd $HOME/bench; H=$HOME/bench; OUT=$H/cells/coldload; mkdir -p $OUT; L=$H/llama.cpp-7b923e60/build-cpu/bin
evict() { local f=$1 i; for i in 1 2; do dd if="$f" iflag=nocache count=0 status=none; sync
  local pct; pct=$(fincore -b -n -o RES,SIZE "$f" | awk '{printf "%.3f", 100*$1/$2}')
  echo "evict try $i $(basename $f) resident_pct=$pct" >> $OUT/evict.log
  awk -v p=$pct 'BEGIN{exit !(p<1)}' && return 0; done; return 1; }
for f in models/Qwen_Qwen3.5-2B-Q4_K_M.gguf models/google_gemma-4-E2B-it-Q4_K_M.gguf models/google_gemma-4-E4B-it-Q4_K_M.gguf; do
  t=$(basename $f .gguf)
  if evict $f; then
    s=$(date +%s.%N); $L/llama-server -m $f -c 4096 -t 8 --host 127.0.0.1 --port 8099 > $OUT/$t.server.log 2>&1 & P=$!
    python3 - "$s" > $OUT/$t.load.txt <<'P'
import sys,time,urllib.request
s=float(sys.argv[1]); dl=time.time()+900
while time.time()<dl:
    try:
        if urllib.request.urlopen('http://127.0.0.1:8099/health',timeout=2).status==200: print(f"load_s {time.time()-s:.2f}"); break
    except Exception: pass
    time.sleep(0.1)
else: print("load_s timeout_900")
P
    grep -E 'VmHWM' /proc/$P/status >> $OUT/$t.load.txt; kill $P; wait $P 2>/dev/null
  else echo "load_s void_eviction_failed" > $OUT/$t.load.txt; fi
  if evict $f; then dd if=$f of=/dev/null bs=4M 2>&1 | tail -1 > $OUT/$t.dd.txt; else echo void_eviction_failed > $OUT/$t.dd.txt; fi
done
echo COLDLOAD_DONE $(date -Is) >> $OUT/evict.log
