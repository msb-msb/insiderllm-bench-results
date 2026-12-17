# Start ONLY after the uncensored session has released Tamanna. Downloads finish before any run starts.
cd /mnt/models/coding-2026-12
[ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ] || { echo "GPU busy, not starting"; exit 1; }
echo "DOWNLOADS $(date -Is)" > run/STATUS
python3 -I harness/dl.py models harness/queue.tsv > dl.log 2>&1
grep -E "^(FAIL|HASH)" dl.log && { echo "DL-FAILED $(date -Is)" > run/STATUS; exit 1; }
echo "ac0e2c1189e055faa36eff361580e79c5bd6f8e76bffb4ce547f167d53e31a61  /mnt/models/qwen4-2026-12-04/control/Qwen3.6-35B-A3B-UD-Q4_K_M.gguf" | sha256sum -c || { echo "HASH-FAILED $(date -Is)" > run/STATUS; exit 1; }
bash harness/queue.sh >> run/queue.log 2>&1
# clean timing rerun of the 14 block-1 tasks, own results file and logs
echo "TIMING $(date -Is)" > run/STATUS
export LOGD=logs-timing
python3 harness/run_agents.py qwen4-35b-a3b opencode,claude 1 T1,T2,T3,T4,T5,T6 run/timing-rerun.jsonl >> run/queue.log 2>&1
python3 harness/run_agents.py qwen4-35b-a3b codex 1 T1,T2 run/timing-rerun.jsonl >> run/queue.log 2>&1
echo "ALLDONE $(date -Is)" > run/STATUS
