# Rushuna 3060: smallest -ncmoe (step 1) that loads AND survives a near-full prompt at 64K and 32K. VRAM only, no speeds kept.
while pgrep -f "harness/fimrush4.s[h]" >/dev/null; do sleep 5; done
cd /mnt/llmdata/coding-fim-2026-12; export LD_LIBRARY_PATH=$HOME/cuda-12.8/lib64; S=/mnt/llmdata/qwen4-2026-12-04/llama.cpp/build/bin/llama-server
Q=/mnt/llmdata/qwen4-2026-12-04/model-hdd/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf
try(){ # label ctx gguf extra...
 l=$1; c=$2; g=$3; shift 3
 $S -m $g -c $c -np 1 -ngl 99 -fa on --jinja --host 127.0.0.1 --port 18114 "$@" >run/fit-$l-$c.log 2>&1 & P=$!; ok=0
 for i in $(seq 400); do kill -0 $P 2>/dev/null || break; curl -sf http://127.0.0.1:18114/health >/dev/null && { ok=1; break; }; sleep 1; done
 r=FAIL; v=
 if [ $ok = 1 ]; then python3 - $c <<'E' && r=OK
import sys,json,urllib.request
n=int(sys.argv[1])-600; b=json.dumps({'prompt':[1000+i%5000 for i in range(n)],'n_predict':16,'ignore_eos':True}).encode()
o=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:18114/completion',b,{'Content-Type':'application/json'}),timeout=3000)); assert o['tokens_predicted']==16
E
 v=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader); fi
 kill $P 2>/dev/null; wait $P 2>/dev/null; sleep 2; echo "$l ctx=$c $* $r $v" | tee -a run/fit.txt; [ $r = OK ]; }
for c in 65536 32768; do try ornith-9b $c models/Ornith-1.5-9B-Q4_K_M.gguf; done
for c in 32768 65536; do for n in 24 25 26 27 28 29 30 32; do try qwen4-n$n $c $Q -ncmoe $n && break; done; done
echo FITDONE
