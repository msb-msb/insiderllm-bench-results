#!/bin/bash
# Cascade 3 and Muse Glimmer 1.5 in the six agent jobs. Lock: docs/candidates/agent-test-cascade3-muse15-2026-12.md
D=/home/user/agent-new2-2026-12-30; B=/mnt/models/coding-2026-12; cd $B || exit 1; export LOGD=logs-new2-2026-12-30
st(){ echo "$1 $(date -Is)" | tee -a $D/STATUS; }
[ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ] || { st "STOP gpu busy"; exit 1; }
for m in /home /mnt/models; do [ "$(df --output=avail -BG $m | tail -1 | tr -dc 0-9)" -ge 30 ] || { st "STOP under 30G free on $m"; exit 1; }; done
S=/mnt/models/qwen4-2026-12-04/llama.cpp-b13012/build/bin; MD="$B/models/bartowski-Nemotron-Labs-Cascade-3-30B-A3B-GGUF-c7f1d2f6 $B/models/unsloth-Muse-Glimmer-1.5-30B-GGUF-3fd47b68"
{ date -Is; uname -r; nvidia-smi --query-gpu=name,driver_version,power.limit,persistence_mode --format=csv,noheader; dpkg-query -W libc6 libstdc++6 python3 git bubblewrap; $S/llama-server --version 2>&1; sha256sum $S/llama-server $S/*.so.*.*.* $B/harness/{tasks,grade,run_agents}.py $D/run_agents_new2.py; $B/tools/node_modules/.bin/opencode --version; node --version; df -h /home /mnt/models; } > $D/environment.txt 2>&1
hash(){ for d in $MD; do (cd $d && sha256sum -c SHA256SUMS) || return 1; done; }
hash > $D/hash-before.txt 2>&1 || { st "STOP hash before"; exit 1; }
for x in ${BLOCKS:-cascade-3-30b:1 muse-glimmer-1.5-30b:1 muse-glimmer-1.5-30b:2 cascade-3-30b:2}; do st "BLOCK $x"
  python3 $D/run_agents_new2.py ${x%:*} opencode ${x#*:} T1,T2,T3,T4,T5,T6 $D/agents-new2.jsonl >> $D/queue.log 2>&1 || { st "FAULT $x rc $?"; exit 1; }; done
hash > $D/hash-after.txt 2>&1 || { st "HASH-AFTER-FAILED"; exit 1; }
st "DONE rows $(wc -l < $D/agents-new2.jsonl)"
