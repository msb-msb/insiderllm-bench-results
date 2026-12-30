# does the order of document and question in one message decide reuse after a restart? (b13805, --cache-disk)
export LD_LIBRARY_PATH=$HOME/cuda-12.8/lib64 PATH=$HOME/save-chat-2026-12/llama.cpp/build/bin:$PATH
A=$HOME/save-chat-2026-12/article-commands-2; R=$HOME/save-chat-2026-12/order-check; mkdir $R || exit 1; cd $R
python3 - $A <<'P'
import json,sys
for i in (1,2):
    t=json.load(open(f"{sys.argv[1]}/q{i}.json"))["messages"][0]["content"]; doc,q=t.rsplit("\n\n",1)
    d={"type":"text","text":"\n\n--- File: report.txt ---\n"+doc}; u={"type":"text","text":q}
    for n,c in (("docfirst",[d,u]),("questionfirst",[u,d])): json.dump({"messages":[{"role":"user","content":c}],"max_tokens":30,"temperature":0},open(f"{n}{i}.json","w"))
P
for n in docfirst questionfirst; do mkdir -m 700 $R/$n-cache; for i in 1 2; do
 llama-server -m $A/model.gguf -c 16384 -np 1 --port 8080 --cache-disk $R/$n-cache > $R/$n$i.log 2>&1 & P=$!
 for k in $(seq 25); do curl -sf http://127.0.0.1:8080/health >/dev/null && break; sleep 1; done
 curl -s http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' -d @$n$i.json | python3 -c "import json,sys;t=json.load(sys.stdin)['timings'];print('$n session $i: reused',t['cache_n'],'read',t['prompt_n'])"
 kill -INT $P; wait $P; done; done; du -sh $R; df -h --output=avail $HOME | tail -1; nvidia-smi --query-gpu=memory.used --format=csv,noheader
