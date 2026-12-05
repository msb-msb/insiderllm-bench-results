#!/bin/bash
# Scored run on Rushuna (lock 09b413cd). Started inside `tmux session q4`; writes only to the rig's own disk.
cd /mnt/llmdata/qwen4-2026-12-04 || exit 1
export TMPDIR=/mnt/llmdata/qwen4-2026-12-04/tmp
S=run/STATUS
state() { { date -Is; nvidia-smi --query-gpu=name,driver_version,power.limit,persistence_mode,memory.used,pcie.link.gen.max,pcie.link.width.max --format=csv;
  uname -r; free -m; swapon --show; df -h / /mnt/llmdata; for u in apt-daily.timer apt-daily-upgrade.timer unattended-upgrades ollama; do echo "$u $(systemctl is-active $u)"; done;
  sha256sum q4bench.py; } > "run/machine-state-$1.txt" 2>&1; }
echo "RUNNING bench $(date -Is)" > $S; state start
python3 q4bench.py rushuna bench; rc=$?
echo "bench rc=$rc $(date -Is)" >> run/rc.txt
if [ $rc -eq 0 ]; then echo "RUNNING server $(date -Is)" > $S; python3 q4bench.py rushuna server; rc=$?; echo "server rc=$rc $(date -Is)" >> run/rc.txt; fi
state end
echo "DONE rc=$rc $(date -Is)" > $S
