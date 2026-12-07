#!/bin/bash
# Exploratory: do the UD-Q4_K_M GGUF (built-in MTP head) and the separate Q8_0 MTP head load on b13012
# after 0a069810e changed nextn.hnorm to { hc_dim }? CPU-only build (CUDA blocked by driver mismatch).
B=/mnt/models/qwen4-2026-12-04; BIN=$B/llama.cpp-b13012/build-cpu/bin; O=$B/run-b13012; mkdir -p $O
M=$B/model/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf; MD=$B/model/mtp-Qwen4-35B-A3B-Q8_0.gguf
BASE=(-m $M -c 4096 -np 1 --cache-ram 0 -lzm off -t 8 --spec-type draft-mtp --spec-draft-n-max 3 --host 127.0.0.1 --port 8092)
for mode in builtin md; do
  EX=(); [ $mode = md ] && EX=(-md $MD)
  $BIN/llama-server "${BASE[@]}" "${EX[@]}" > $O/load-$mode.log 2>&1 & P=$!
  ok=0; for i in $(seq 600); do curl -sf http://127.0.0.1:8092/health >/dev/null && { ok=1; break; }; kill -0 $P 2>/dev/null || break; sleep 1; done
  echo "$mode health=$ok"
  if [ $ok = 1 ]; then
    curl -s http://127.0.0.1:8092/v1/chat/completions -H 'Content-Type: application/json' \
      -d '{"messages":[{"role":"user","content":"Name three rivers in Europe."}],"max_tokens":48,"temperature":0,"seed":42,"chat_template_kwargs":{"enable_thinking":false}}' \
      > $O/load-$mode-reply.json
    python3 -c "import json,sys;d=json.load(open('$O/load-$mode-reply.json'));t=d.get('timings',{});print('$mode', 'tg',t.get('predicted_per_second'),'draft',t.get('draft_n_accepted'),'/',t.get('draft_n'),'|',d['choices'][0]['message']['content'][:120].replace(chr(10),' '))"
  fi
  kill $P 2>/dev/null; wait $P 2>/dev/null
  grep -iE "hnorm|wrong shape|error|failed|mtp|draft" $O/load-$mode.log | head -8
done
echo LOADCHECK_DONE $(date -Is)
