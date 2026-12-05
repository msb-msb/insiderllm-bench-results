#!/bin/bash
# Load test L3: how draft-mtp attaches. Two server starts, one 16-token chat request each.
cd /mnt/models/qwen4-2026-12-04; B=llama.cpp/build/bin; export LD_LIBRARY_PATH=$B
M=model-iq1s/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf
for v in builtin mdfile; do
  extra=""; [ $v = mdfile ] && extra="-md model/mtp-Qwen4-35B-A3B-Q8_0.gguf"
  $B/llama-server -m $M -ngl 99 -ncmoe 40 -fa on -c 4096 -np 1 --cache-ram 0 --spec-type draft-mtp --spec-draft-n-max 3 $extra --host 127.0.0.1 --port 8093 > loadtest/L3-$v.log 2>&1 &
  pid=$!
  ok=0; for i in $(seq 1 300); do curl -sf http://127.0.0.1:8093/health >/dev/null && { ok=1; break; }; kill -0 $pid 2>/dev/null || break; sleep 1; done
  echo "== $v healthy=$ok"
  if [ $ok = 1 ]; then curl -s http://127.0.0.1:8093/v1/chat/completions -H 'Content-Type: application/json' -d '{"messages":[{"role":"user","content":"Count from one to ten in words."}],"max_tokens":48,"temperature":0,"chat_template_kwargs":{"enable_thinking":false}}' > loadtest/L3-$v.json; python3 -I -c "import json;d=json.load(open('loadtest/L3-$v.json'));print(repr(d['choices'][0]['message']['content'][:120]));t=d.get('timings',{});print({k:t.get(k) for k in ('predicted_per_second','draft_n','draft_n_accepted')})"; fi
  kill $pid; wait $pid 2>/dev/null
  grep -i -E "mtp|draft|spec|nextn|error|fail" loadtest/L3-$v.log | head -12
done
nvidia-smi --query-gpu=memory.used --format=csv,noheader
