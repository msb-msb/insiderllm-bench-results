#!/bin/bash
# KV buffer sizes as llama.cpp reports them. One load per line; no scoring, no speed.
cd ~/gemma4-kv-2026-12; export LD_LIBRARY_PATH=$PWD/v120:$HOME/dory2-2026-12/bin
L(){ # label file ctx ngl extra...
 local n=$1 f=$2 c=$3 g=$4; shift 4; local log=logs/$n.log
 echo "# v120/llama-server -m $f -c $c -ngl $g -fa on -fit off -lv 4 $*" > $log
 v120/llama-server -m $f -c $c -ngl $g -fa on -fit off -lv 4 --host 127.0.0.1 --port 8099 "$@" >> $log 2>&1 & local p=$!
 local ok=no; for i in $(seq 240); do curl -sf http://127.0.0.1:8099/health >/dev/null && { ok=yes; break; }; kill -0 $p 2>/dev/null || break; sleep .5; done
 local t=""; [ $ok = yes ] && t=$(curl -s http://127.0.0.1:8099/completion -d '{"prompt":"The capital of France is","n_predict":8,"temperature":0}' | python3 -c "import json,sys;print(repr(json.load(sys.stdin).get('content')))")
 local m=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader | awk -F, -v p=$p '$1==p{print $2}')
 kill $p 2>/dev/null; wait $p 2>/dev/null
 echo "$n up=$ok ngl=$g proc=$m out=$t | $(grep -oE '(CUDA[0-9]|CPU|CUDA_Host) +(KV|compute) buffer size = +[0-9.]+ MiB' $log | tr -s ' ' | tr '\n' ';') $(grep -oE 'size = +[0-9.]+ MiB \( *[0-9]+ cells, +[0-9]+ layers, +[0-9/ ]+ seqs\)' $log | tr -s ' ' | tr '\n' ';')"
}
B=$PWD/gemma-4-31B-it-Q4_K_M.gguf; E=$(ls $PWD/*[eE]4[bB]*.gguf); T=/mnt/models/sub3b-dl-2026-12-02/google_gemma-4-E2B-it-Q8_0.gguf
v120/llama-server --version 2>&1 | head -4; nvidia-smi --query-gpu=name,driver_version,memory.used --format=csv,noheader
L 31-32k $B 32768 99 -np 1
L 31-128k $B 131072 35 -np 1
L 31-4k $B 4096 99 -np 1
L 31-8k $B 8192 99 -np 1
L 31-64k $B 65536 99 -np 1
L 31-48k $B 49152 99 -np 1
L 31-256k $B 262144 20 -np 1
L 31-32k-default $B 32768 99
L 31-32k-np4 $B 32768 40 -np 4
L 31-64k-q8 $B 65536 99 -np 1 -ctk q8_0 -ctv q8_0
L 31-128k-q8 $B 131072 99 -np 1 -ctk q8_0 -ctv q8_0
L 31-128k-q4 $B 131072 99 -np 1 -ctk q4_0 -ctv q4_0
L e4-32k $E 32768 99 -np 1
L e4-128k $E 131072 99 -np 1
L e2-32k $T 32768 99 -np 1
L e2-128k $T 131072 99 -np 1
echo KVDONE
