# Waits for resume.sh (queue + clean timings) to end, then reruns Pi x Qwen 4 with the A4 config. Own results file and logs.
cd /mnt/models/coding-2026-12
while pgrep -f "harness/resume.s[h]" >/dev/null; do sleep 60; done
grep -q "^ALLDONE" run/STATUS || { echo "queue did not finish: $(cat run/STATUS)"; echo PIDONE; exit 1; }
[ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ] || { echo "GPU busy, not starting"; echo PIDONE; exit 1; }
export LOGD=logs-pi-rerun
python3 harness/run_agents_pi.py qwen4-35b-a3b pi 2 T1,T2,T3,T4,T5,T6 run/pi-rerun.jsonl
echo "PIDONE $(date -Is)"
