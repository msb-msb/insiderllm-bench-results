# runs the commands as they'll be printed in the article, on Rushuna, in a new folder
set -u
export LD_LIBRARY_PATH=$HOME/cuda-12.8/lib64 PATH=$HOME/save-chat-2026-12/llama.cpp/build/bin:$PATH
R=$HOME/save-chat-2026-12/article-commands-2; mkdir "$R" || exit 1; cd "$R"
nvidia-smi --query-gpu=memory.used --format=csv,noheader; df -h --output=avail "$HOME" | tail -1
ln -s $HOME/save-chat-2026-12/model/Llama-3.1-8B-Instruct-Q4_K_M.gguf model.gguf
W=$(ls -d $HOME/save-chat-2026-12/*/walden* $HOME/save-chat-2026-12/walden* 2>/dev/null | head -1); [ -n "$W" ] || W=$(find $HOME/save-chat-2026-12 -maxdepth 4 -name "walden*" | head -1); echo "text: $W"
python3 - "$W" <<'P'
import json,sys; t=open(sys.argv[1],encoding='utf-8',errors='ignore').read()[5000:45000]
for i,q in enumerate(("What is this text about? One sentence.","Name one place in this text. One sentence."),1):
    json.dump({"messages":[{"role":"user","content":t+"\n\n"+q}],"max_tokens":40,"temperature":0},open(f"q{i}.json","w"))
P
wait_up(){ for i in $(seq 25); do curl -sf http://127.0.0.1:8080/health >/dev/null && return; sleep 1; done; echo NOT UP; }
ask(){ curl -s http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' -d @$1 | python3 -c "import json,sys;d=json.load(sys.stdin);t=d['timings'];print('$1 reused',t['cache_n'],'read',t['prompt_n'],round(t['prompt_ms']),'ms |',d['choices'][0]['message']['content'][:80])"; }
echo "== A: --cache-disk"
mkdir -m 700 "$R/llama-cache"
start(){ llama-server -m model.gguf -c 16384 -np 1 --port 8080 "$@" > srv-$N.log 2>&1 & P=$!; wait_up; }
N=a1; start --cache-disk "$R/llama-cache"; ask q1.json; kill -INT $P; wait $P; echo "exit $?"
N=a2; start --cache-disk "$R/llama-cache"; ask q2.json; kill -INT $P; wait $P
ls -la "$R/llama-cache"
echo "== B: --slot-save-path"
mkdir -m 700 "$R/llama-slots"
N=b1; start --slot-save-path "$R/llama-slots"; ask q1.json
curl -s -X POST "http://127.0.0.1:8080/slots/0?action=save" -H "Content-Type: application/json" -d '{"filename": "report.bin"}'; echo
kill -INT $P; wait $P
N=b2; start --slot-save-path "$R/llama-slots"
curl -s -X POST "http://127.0.0.1:8080/slots/0?action=restore" -H "Content-Type: application/json" -d '{"filename": "report.bin"}'; echo
ask q2.json; kill -INT $P; wait $P; ls -la "$R/llama-slots"
grep -aoc "Walden" llama-slots/report.bin; nvidia-smi --query-gpu=memory.used --format=csv,noheader
