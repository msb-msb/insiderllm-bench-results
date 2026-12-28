#!/bin/bash
# Miu headless MoE bench — Qwen3.6-35B-A3B UD-Q4_K_M on RTX 3090
#
# RUN THIS FROM A REAL TTY, AS ROOT:
#   Ctrl+Alt+F3  -> log in  ->  sudo bash /home/minotaur/miu-headless-bench.sh
#
# It stops lightdm (closing your desktop + Brave), benches with the full 24 GiB
# and ~62 GiB RAM free, then ALWAYS restarts lightdm on exit.

set -u
BIN=/home/minotaur/llama-bench-src/build/bin/llama-bench
MODEL=/home/minotaur/bench-models/Qwen3.6-35B-A3B-UD-Q4_K_M.gguf
OUT=/home/minotaur/miu-headless-results
RAW=$OUT/raw.log
mkdir -p "$OUT"; chown minotaur:minotaur "$OUT"

if [ "$EUID" -ne 0 ]; then echo "Must run as root: sudo bash $0"; exit 1; fi

SAMPLER_PID=""

restore() {
  # kill the VRAM sampler first: on an interrupt the run() cleanup never reached it,
  # and it is a `while true` that would outlive this script.
  [ -n "$SAMPLER_PID" ] && kill "$SAMPLER_PID" 2>/dev/null
  wait "$SAMPLER_PID" 2>/dev/null
  echo "" | tee -a "$RAW"
  echo "=== restarting lightdm ===" | tee -a "$RAW"
  systemctl start lightdm
  rm -f "$OUT"/.v_*
  chown -R minotaur:minotaur "$OUT"
  echo "Desktop restored. Results in $OUT/raw.log"
}

# restore runs on EXIT only, so it fires exactly once on every path.
# INT/TERM must call exit themselves: a bash signal handler that returns normally
# resumes the script where it left off, so trapping restore directly on INT would
# restart the desktop and then carry on benching a contaminated rig.
trap restore EXIT
trap 'echo "" | tee -a "$RAW"; echo "=== INTERRUPTED (Ctrl-C) — aborting sweep ===" | tee -a "$RAW"; exit 130' INT
trap 'echo "" | tee -a "$RAW"; echo "=== TERMINATED — aborting sweep ===" | tee -a "$RAW"; exit 143' TERM

: > "$RAW"
echo "=== MIU HEADLESS BENCH  $(date -Iseconds) ===" | tee -a "$RAW"

# ---------- rig spec (needs root) ----------
echo "" | tee -a "$RAW"; echo "=== DMIDECODE MEMORY ===" | tee -a "$RAW"
dmidecode -t memory 2>&1 | grep -E "Size:|Type:|Type Detail:|Speed:|Configured|Locator:|Rank|Manufacturer|Part Number" | tee -a "$RAW"
echo "" | tee -a "$RAW"; echo "=== BASEBOARD ===" | tee -a "$RAW"
dmidecode -t baseboard 2>&1 | grep -E "Manufacturer|Product Name" | tee -a "$RAW"

# ---------- go headless ----------
echo "" | tee -a "$RAW"; echo "=== stopping lightdm ===" | tee -a "$RAW"
systemctl stop lightdm
sleep 8

# Verify it actually went down. The whole premise of this run is a clean 24 GiB and
# ~62 GiB RAM; if the DM is still up the sweep measures a contaminated rig and every
# rung has to be thrown away. Cheaper to abort here than after eleven rungs.
DM_STATE=$(systemctl is-active lightdm 2>&1)
XORG_COUNT=$(pgrep -x Xorg 2>/dev/null | wc -l)
echo "lightdm is-active: $DM_STATE" | tee -a "$RAW"
echo "Xorg processes still up: $XORG_COUNT" | tee -a "$RAW"
if [ "$DM_STATE" = "active" ] || [ "$XORG_COUNT" -gt 0 ]; then
  echo "ABORT: display manager did not stop — refusing to bench a contaminated rig." | tee -a "$RAW"
  exit 1
fi

# reclaim page cache + reset swap so the offload rows start clean
sync; echo 3 > /proc/sys/vm/drop_caches
echo "=== resetting swap (may take a minute) ===" | tee -a "$RAW"
swapoff -a 2>&1 | tee -a "$RAW"; swapon -a 2>&1 | tee -a "$RAW"
sleep 3

echo "" | tee -a "$RAW"; echo "=== HEADLESS BASELINE ===" | tee -a "$RAW"
nvidia-smi --query-gpu=memory.total,memory.used,memory.free,pcie.link.gen.max,pcie.link.width.max,driver_version \
  --format=csv | tee -a "$RAW"
grep -E "MemTotal|MemAvailable|SwapTotal|SwapFree" /proc/meminfo | tee -a "$RAW"
echo "lightdm: $(systemctl is-active lightdm 2>&1) | Xorg: $(pgrep -x Xorg 2>/dev/null | wc -l)" | tee -a "$RAW"
echo "processes on GPU:" | tee -a "$RAW"
nvidia-smi --query-compute-apps=pid,used_memory --format=csv | tee -a "$RAW"

# ---------- sweep ----------
sample_vram() {
  local peak=0 lab=$1
  while true; do
    read -r used temp sm pw <<< "$(nvidia-smi --query-gpu=memory.used,temperature.gpu,clocks.sm,power.draw \
      --format=csv,noheader,nounits | tr -d ',')"
    [ "${used:-0}" -gt "$peak" ] 2>/dev/null && peak=$used
    echo "$peak ${temp:-0} ${sm:-0} ${pw:-0}" > "$OUT/.v_$lab"
    sleep 2
  done
}

run() {
  local nc=$1 d=$2 lab="n${1}_d${2//,/-}"
  echo "" | tee -a "$RAW"
  echo "===== -ncmoe $nc  -d $d =====" | tee -a "$RAW"
  echo "0 0 0 0" > "$OUT/.v_$lab"
  sample_vram "$lab" & local sp=$!
  SAMPLER_PID=$sp
  # -r 5, not Rushuna's -r 3: the display-attached preview showed tg128 error bars of
  # +/-9.42 at -ncmoe 4 and +/-10.73 at -ncmoe 16, large against the gaps between
  # adjacent rungs. This ladder is finer at the bottom (0,1,2,3,4,6,8) than Rushuna's
  # (20,24,32,40), so separating 4 from 6 needs the extra repetitions.
  # timeout 3000, not 1800: -r 5 makes each rung ~1.67x longer, and the low rungs
  # (-ncmoe 0/1/2/3) are both the slowest to load and the ones sitting on the OOM
  # boundary. A trip here costs a full rung re-run through the per-depth retry path,
  # so headroom is cheaper than the retry.
  sudo -u minotaur timeout 3000 "$BIN" -m "$MODEL" -ngl 99 -ncmoe "$nc" \
       -fa 1 -p 512 -n 128 -d "$d" -r 5 2>&1 | tee -a "$RAW"
  local rc=${PIPESTATUS[0]}
  kill $sp 2>/dev/null; wait $sp 2>/dev/null; SAMPLER_PID=""
  read -r peak temp sm pw < "$OUT/.v_$lab"
  echo "[VRAM peak ${peak} MiB | temp ${temp}C | sm ${sm} MHz | pwr ${pw} W | rc=$rc]" | tee -a "$RAW"
  grep -E "MemAvailable|SwapFree" /proc/meminfo | tr '\n' ' ' | tee -a "$RAW"; echo "" | tee -a "$RAW"
  return $rc
}

# fine granularity at the bottom = the fit boundary; then Rushuna's ladder
for NC in 0 1 2 3 4 6 8 16 24 32 40; do
  if ! run "$NC" "0,4096,8192"; then
    echo "--- combined failed for ncmoe=$NC, retrying per-depth ---" | tee -a "$RAW"
    for D in 0 4096 8192; do
      run "$NC" "$D" || echo "[FAILED ncmoe=$NC depth=$D]" | tee -a "$RAW"
    done
  fi
done

rm -f "$OUT"/.v_*
echo "" | tee -a "$RAW"; echo "SWEEP_COMPLETE $(date -Iseconds)" | tee -a "$RAW"
