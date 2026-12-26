#!/bin/bash
# Fill the whole 48K context on the 31B (f16, one slot, all layers on the GPU) and record peak VRAM.
cd ~/gemma4-kv-2026-12; export LD_LIBRARY_PATH=$PWD/v120:$HOME/dory2-2026-12/bin
log=logs/31-48k-fill.log
v120/llama-server -m gemma-4-31B-it-Q4_K_M.gguf -c 49152 -ngl 99 -fa on -fit off -np 1 -ctk f16 -ctv f16 -lv 4 --host 127.0.0.1 --port 8099 > $log 2>&1 & p=$!
( while kill -0 $p 2>/dev/null; do echo "$(nvidia-smi --query-gpu=memory.used,memory.free --format=csv,noheader,nounits),$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits | awk -F, -v p=$p '$1==p{print $2}')"; sleep .25; done ) > logs/31-48k-fill.vram & s=$!
for i in $(seq 240); do curl -sf http://127.0.0.1:8099/health >/dev/null && break; kill -0 $p 2>/dev/null || { echo LOAD FAILED; tail -5 $log; exit 1; }; sleep .5; done
echo "after load: $(tail -1 logs/31-48k-fill.vram)"
python3 - <<'P'
import json,urllib.request,random
def post(u,d): return json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8099'+u,json.dumps(d).encode(),{'Content-Type':'application/json'}),timeout=900))
random.seed(1); w='river stone engine garden copper lantern winter market signal harbor theory cloud'.split()
ids=post('/tokenize',{'content':' '.join(random.choice(w) for _ in range(60000))})['tokens'][:48640]
r=post('/completion',{'prompt':ids,'n_predict':510,'ignore_eos':True,'temperature':0,'cache_prompt':False})
print({k:r.get(k) for k in ('tokens_evaluated','tokens_predicted','truncated','stop_type')},{k:round(v,1) for k,v in r['timings'].items() if isinstance(v,(int,float))})
P
echo "last: $(tail -1 logs/31-48k-fill.vram)"; kill $p; wait $p 2>/dev/null; wait $s
echo "peak card used / min card free / peak process (MiB):"; awk -F'[, ]+' '{if($1>a)a=$1; if(m==""||$2<m)m=$2; if($3>c)c=$3} END{print a,m,c}' logs/31-48k-fill.vram; wc -l < logs/31-48k-fill.vram
grep -E 'KV buffer|compute buffer|model buffer|offloaded' $log
