#!/bin/bash
# cubie-a7a-llm-2026-12 G5/G6 cell wrapper. usage:
#   run_cell.sh OUTDIR TAG ARM MODEL KIND [CAP_S]
#   ARM: T2-big | T6-little | T8-all | luvia-T8 ; KIND: prefill | decode | smoke
# Writes OUTDIR/TAG.jsonl (llama-bench), .err, .csv (sampler), .state (machine state before/after).
set -uo pipefail
OUT=$1; TAG=$2; ARM=$3; M=$4; KIND=$5; CAP=${6:-0}
BIN=${BIN:-$HOME/bench/llama.cpp-7b923e60/build-cpu/bin/llama-bench}
H=$(dirname "$0"); mkdir -p "$OUT"
case $ARM in
  T2-big) PRE="taskset -c 6,7"; T=2;; T6-little) PRE="taskset -c 0-5"; T=6;;
  T8-all) PRE=""; T=8;; luvia-T8) PRE=""; T=8;; *) echo bad arm; exit 2;; esac
case $KIND in
  prefill) A="-p 512,4096 -n 0 -d 0";; decode) A="-p 0 -n 128 -d 512,4096";;
  smoke) A="-p 32 -n 8 -r 1";; *) echo bad kind; exit 2;; esac
R="-r 3"; [ "$KIND" = smoke ] && R=""
state() { echo "== $1 $(date -Is) $(uname -r) up $(cut -d' ' -f1 /proc/uptime)"
  grep -E 'MemAvailable|SwapFree' /proc/meminfo
  for z in /sys/class/thermal/thermal_zone*; do echo "$(cat $z/type) $(cat $z/temp)"; done
  for p in /sys/devices/system/cpu/cpufreq/policy*; do echo "${p##*/} $(cat $p/scaling_governor) cur $(cat $p/scaling_cur_freq) max $(cat $p/scaling_max_freq)"; done
  top -b -n1 | head -12; }
# Cooldown (amendment L0-4): before the cell, wait until cpul and cpub zones are below COOL_MC (milli-degC),
# checked once a second, at most COOL_MAX_S; the wait is logged. COOL_MC=0 disables (sustained arm, luvia).
COOL_MC=${COOL_MC:-0}; COOL_MAX_S=${COOL_MAX_S:-600}
if [ "$COOL_MC" -gt 0 ]; then
  zl=$(grep -l -x cpul_thermal_zone /sys/class/thermal/thermal_zone*/type | head -1); zb=$(grep -l -x cpub_thermal_zone /sys/class/thermal/thermal_zone*/type | head -1)
  w0=$(date +%s); t0l=$(cat ${zl%type}temp); t0b=$(cat ${zb%type}temp)
  while :; do tl=$(cat ${zl%type}temp); tb=$(cat ${zb%type}temp); now=$(date +%s)
    [ "$tl" -lt "$COOL_MC" ] && [ "$tb" -lt "$COOL_MC" ] && { r=ok; break; }
    [ $((now-w0)) -ge "$COOL_MAX_S" ] && { r=timeout; break; }; sleep 1; done
  echo "cooldown $r waited_s=$(( $(date +%s)-w0 )) start_cpul=$t0l start_cpub=$t0b end_cpul=$tl end_cpub=$tb limit=$COOL_MC" > "$OUT/$TAG.cooldown"
fi
state start > "$OUT/$TAG.state"
echo "cmd: $PRE $BIN -m $M -t $T $A $R -ngl 0 ${EXTRA:-} -o jsonl" >> "$OUT/$TAG.state"
$PRE "$BIN" -m "$M" -t $T $A $R -ngl 0 ${EXTRA:-} -o jsonl > "$OUT/$TAG.jsonl" 2> "$OUT/$TAG.err" &
BP=$!
"$H/sampler.sh" $BP "$OUT/$TAG.csv" &
SP=$!
if [ "$CAP" -gt 0 ]; then ( sleep "$CAP"; kill -0 $BP 2>/dev/null && { echo "CAP_KILL $(date -Is) after ${CAP}s" >> "$OUT/$TAG.csv.events"; kill $BP; } ) & CK=$!; fi
wait $BP; RC=$?; wait $SP 2>/dev/null; [ -n "${CK:-}" ] && kill $CK 2>/dev/null
echo "exit $RC" >> "$OUT/$TAG.state"; state end >> "$OUT/$TAG.state"
echo "$TAG rc=$RC"
