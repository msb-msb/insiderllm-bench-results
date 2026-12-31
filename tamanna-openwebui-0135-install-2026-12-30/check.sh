#!/bin/bash
# The three install commands from the voice guide, as printed, in a new folder. Stops only the server it starts.
export PATH="$HOME/.local/bin:$PATH"
D=$HOME/owui-0135-check-2026-12-30; mkdir "$D" || exit 1; cd "$D" || exit 1
date -u; uv --version
ss -ltn | grep -q ':3000 ' && { echo "port 3000 in use, stopping"; exit 1; }
uv venv -p 3.12 owui 2>&1 | tail -3
uv pip install -p owui/bin/python open-webui==0.13.5 2>&1 | grep -E "Installed|Resolved|open-webui|error" 
owui/bin/python --version
owui/bin/open-webui serve --host 127.0.0.1 --port 3000 > serve.log 2>&1 & P=$!
for i in $(seq 150); do curl -sf -m 2 http://127.0.0.1:3000/health > health.json && break; kill -0 $P 2>/dev/null || { echo "server exited"; tail -15 serve.log; exit 1; }; sleep 1; done
echo "health after ${i}s: $(cat health.json)"; echo "version: $(curl -s -m 5 http://127.0.0.1:3000/api/version)"
echo "front page: $(curl -s -m 5 -o /dev/null -w '%{http_code}' http://127.0.0.1:3000/)"
kill $P; wait $P 2>/dev/null; echo "server stopped"; date -u
