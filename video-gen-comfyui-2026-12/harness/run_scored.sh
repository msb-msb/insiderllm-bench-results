#!/bin/bash
# Scored arms for the locked video-gen pre-reg on the rig this runs on (G6, G7, D8, D11). Started in screen/tmux on
# the rig; writes only under ~/video-2026-12/runs/, so it doesn't depend on Miu. Status without attaching:
#   cat ~/video-2026-12/runs/STATUS        (one line per arm event)
set -u
cd "$(dirname "$0")"
H=$(hostname | tr A-Z a-z)
OUT=~/video-2026-12/runs/scored-$H-$(date +%F)
ST=~/video-2026-12/runs/STATUS
mkdir -p "$OUT"
log() { echo "$(date '+%F %T %Z') $*" | tee -a "$ST"; }
case "$H" in
  tamanna) ARMS="V1 V1-P V2-Q4 V2-Q8 V2-F V4-Q4 V4-Q8 V3-I8 V3-Q4 V5" ;;
  rushuna) ARMS="V1 V1-Q8 V1-8G V2-Q4 V4-Q4 V3-Q4 V3-Q4-L V3-Q4-RV V3-Q4-L-RV V5 V5-6G" ;;
esac
log "START $H arms: $ARMS (harness $(sha256sum run_arm.py | cut -c1-16), out $OUT)"
if [ "$H" = rushuna ]; then
  while [ "$(systemctl is-active ollama)" = active ]; do
    log "WAIT Ollama service active (G3/D11); waiting for Mark to stop it"; sleep 300
  done
  log "Ollama: $(systemctl is-active ollama)"
fi
# Another session on the GPU blocks every arm (G3, G11 item 6).
gpu_free() { [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; }

run_cell() {  # arm, suffix, extra flag (may be empty) -> sets RC from void_check
  local arm=$1 suf=$2 xf=$3 try
  for try in 1 2; do
    until gpu_free; do log "WAIT GPU busy: $(nvidia-smi --query-compute-apps=pid,process_name --format=csv,noheader | tr '\n' ' ')"; sleep 120; done
    local s="$suf"; [ $try = 2 ] && s="$suf-rerun"
    log "ARM $arm$s begin ${xf:+($xf)}"
    ../venv/bin/python run_arm.py --arm "$arm" --out "$OUT" --cell-suffix="$s" ${xf:+--extra-flag="$xf"} >> "$OUT/run.out" 2>&1
    local v; v=$(../venv/bin/python void_check.py "$OUT/$arm$s" "$arm"); RC=$?
    log "ARM $arm$s end: $v"
    [ $RC -ne 1 ] && return
    [ $try = 1 ] && log "VOID $arm$s: re-run once after a clean restart (G6)"
  done
}

for a in $ARMS; do
  case "$a" in
    *-RV)
      # Label fixed 2026-12-09, after the scored run (which used sha256 beb90698...): the last line used to say "does
      # not complete (D8 rule 4)" whatever ended the ladder. Rule 4 is for OOMs; a void rung is rule 5.
      ooms=0; voids=0
      for n in 2 3 4; do
        run_cell "$a" "-rv$n" "--reserve-vram=$n"
        if [ $RC -eq 0 ]; then log "LADDER $a: N=$n scored"; break; fi
        case $RC in
          3) ooms=$((ooms+1)) ;;
          1) voids=$((voids+1)); log "LADDER $a: rung $n void, not an OOM; next rung (D8 rule 5)" ;;
          *) log "LADDER $a: rung $n not an OOM (rc $RC); next rung (D8 rule 5)" ;;
        esac
        if [ $n = 4 ]; then
          if [ $ooms = 3 ]; then log "LADDER $a: does not complete with up to 4 GB reserved (D8 rule 4)"
          elif [ $voids = 3 ]; then log "LADDER $a: void at every rung (D8 rule 5)"
          else log "LADDER $a: no rung scored ($ooms OOM, $voids void)"; fi
        fi
      done ;;
    *) run_cell "$a" "" "" ;;
  esac
done
log "DONE $H"
