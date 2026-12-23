#!/bin/bash
# Command check for the article draft (2026-12-23): each command as printed on the page, run once. Not a measurement.
cd ~/bench/llama.cpp-7b923e60; M=~/bench/models; O=~/bench/cells/cmdcheck; mkdir -p $O
echo "== swappiness"; cat /proc/sys/vm/swappiness; swapon --show
echo "== bench $(date -Is)"
taskset -c 6,7 ./build-cpu/bin/llama-bench -m $M/Qwen_Qwen3.5-0.8B-Q4_K_M.gguf -t 2 -p 512 -n 128 -d 512 > $O/bench.out 2> $O/bench.err; echo "bench rc=$?"; cat $O/bench.out
srv() { # $1 tag, rest = server args
  local tag=$1; shift
  echo "== server $tag $(date -Is)"
  taskset -c 6,7 ./build-cpu/bin/llama-server "$@" > $O/$tag.log 2>&1 &
  local pid=$!; local t0=$(date +%s)
  until curl -s -o /dev/null -w '%{http_code}' localhost:8080/health 2>/dev/null | grep -q 200; do
    sleep 1; kill -0 $pid 2>/dev/null || { echo "$tag server died"; tail -5 $O/$tag.log; return; }
    [ $(( $(date +%s)-t0 )) -gt 400 ] && { echo "$tag health timeout"; kill $pid; return; }
  done
  echo "$tag health 200 after $(( $(date +%s)-t0 )) s"
  curl -s localhost:8080/v1/chat/completions -H 'Content-Type: application/json' \
    -d '{"messages":[{"role":"user","content":"Name three planets. One line."}],"max_tokens":48,"temperature":0}' > $O/$tag.reply.json
  echo "$tag reply rc=$?"; python3 -c "import json;d=json.load(open('$O/$tag.reply.json'));print(repr(d['choices'][0]['message'].get('content'))[:300]);print(d.get('timings',{}).get('predicted_per_second'))"
  grep -i "repack\|CPU_REPACK" $O/$tag.log | head -3
  grep -h -E "^(VmHWM|RssAnon|RssFile)" /proc/$pid/status
  kill $pid; wait $pid 2>/dev/null; echo "$tag stopped"
}
srv srv2b -m $M/Qwen_Qwen3.5-2B-Q4_K_M.gguf -t 2 -c 4096 --host 0.0.0.0 --port 8080
srv srve4b -m $M/google_gemma-4-E4B-it-Q4_K_M.gguf -t 2 -c 4096 --no-repack --host 0.0.0.0 --port 8080
echo "== done $(date -Is)"
