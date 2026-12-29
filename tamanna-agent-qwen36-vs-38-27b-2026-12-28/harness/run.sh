#!/bin/bash
# Qwen 3.6 27B vs 3.8 27B in the six agent tasks, order 3.6, 3.8, 3.8, 3.6. Lock: docs/candidates/agent-test-qwen36-vs-38-27b-2026-12.md
D=/home/minotaur/agent-27b-2026-12-28; B=/mnt/models/coding-2026-12; cd $B || exit 1; export LOGD=logs-27b-2026-12-28
st(){ echo "$1 $(date -Is)" | tee -a $D/STATUS; }
[ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ] || { st "STOP gpu busy"; exit 1; }
[ "$(df --output=avail -BG /home | tail -1 | tr -dc 0-9)" -ge 30 ] || { st "STOP under 30G free"; exit 1; }
S=/mnt/models/qwen4-2026-12-04/llama.cpp-b13012/build/bin
{ date -Is; uname -r; nvidia-smi --query-gpu=name,driver_version,power.limit,persistence_mode --format=csv,noheader; dpkg-query -W libc6 libstdc++6 python3 git bubblewrap; $S/llama-server --version 2>&1; sha256sum $S/llama-server $S/*.so.*.*.* $B/harness/{tasks,grade,run_agents}.py $D/run_agents_27b.py; $B/tools/node_modules/.bin/opencode --version; node --version; df -h /home /mnt/models; for f in $D/model/*.gguf; do p=$(readlink -f $f); echo "$p on $(df --output=source $p | tail -1)"; done; } > $D/environment.txt 2>&1
( cd $D/model && sha256sum -c SHA256SUMS ) > $D/hash-before.txt 2>&1 || { st "STOP hash before"; exit 1; }
for x in "qwen3.6-27b 1" "qwen3.8-27b 1" "qwen3.8-27b 2" "qwen3.6-27b 2"; do set -- $x; st "BLOCK $1 rep $2"
  python3 $D/run_agents_27b.py $1 opencode $2 T1,T2,T3,T4,T5,T6 $D/agents-27b.jsonl >> $D/queue.log 2>&1 || { st "FAULT $1 rep $2 rc $?"; exit 1; }; done
( cd $D/model && sha256sum -c SHA256SUMS ) > $D/hash-after.txt 2>&1 || { st "HASH-AFTER-FAILED"; exit 1; }
st "DONE rows $(wc -l < $D/agents-27b.jsonl)"
