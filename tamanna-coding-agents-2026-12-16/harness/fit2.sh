# Rushuna 3060: Bonsai fit, then clean llama-bench for Bonsai and Ornith 9B. Nothing else on the rig.
[ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ] || { echo "GPU busy"; echo FIT2DONE; exit 1; }
cd /mnt/llmdata/coding-fim-2026-12; export LD_LIBRARY_PATH=$HOME/cuda-12.8/lib64; B=/mnt/llmdata/qwen4-2026-12-04/llama.cpp/build/bin; S=$B/llama-server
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
 kill $P 2>/dev/null; wait $P 2>/dev/null; sleep 2; echo "$l ctx=$c $* $r $v" | tee -a run/fit2.txt; [ $r = OK ]; }
BM=models/Ternary-Bonsai-2.5-27B-Q2_0.gguf
for c in 65536 49152 32768; do try bonsai $c $BM; done
for m in $BM models/Ornith-1.5-9B-Q4_K_M.gguf; do
 cat $m > /dev/null; n=$(basename $m .gguf)
 $B/llama-bench -m $m -ngl 99 -fa 1 -p 512 -n 128 -d 0,4096,32768 -r 3 -o jsonl > run/bench-$n.jsonl 2> run/bench-$n.err || echo "BENCH FAIL $m"
done
echo FIT2DONE
