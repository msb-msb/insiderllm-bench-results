# $1 model file; runs llama-server with the page's flags
cd ~/bench/qwen4-lowend
B=~/bench/llama.cpp-1579b025/build-server/bin/llama-server
setsid -f $B -m $1 -c 4096 -np 1 --no-repack --port 18099 > ~/bench/srv.log 2>&1 < /dev/null
for i in $(seq 240); do curl -sf localhost:18099/health >/dev/null && break; sleep 2; done
echo "up after ~$((i*2))s"; p=$(pgrep -f 'build-server/bin/llama-server' | head -1)
curl -s -m 500 localhost:18099/v1/chat/completions -H 'Content-Type: application/json' -d '{"messages":[{"role":"user","content":"In one sentence, why is the sky blue?"}],"max_tokens":200,"temperature":0}' > ~/bench/srv.json
python3 -I -c "import json,os;d=json.load(open(os.path.expanduser('~/bench/srv.json')));print(d['timings']);m=d['choices'][0]['message'];print((m.get('reasoning_content') or '')[:200],'|',(m.get('content') or '')[:200])"
grep -E 'VmRSS|RssAnon|RssFile' /proc/$p/status; grep -iE 'lazy|REPACK|error' ~/bench/srv.log | head; free -m | sed -n 2,3p; kill $p
