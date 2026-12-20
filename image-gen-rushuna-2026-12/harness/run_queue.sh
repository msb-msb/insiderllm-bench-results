#!/bin/bash
# Runs the locked order: Z, K-GG, M, Q-GG, Q-PE. Gates before every arm; one clean re-run if a cell is void (G6);
# stops after Z if Z is void or outside 17.5-21.3 s (G7). Writes <runs>/QUEUE_STATUS when it ends.
set -u
H=$(cd "$(dirname "$0")" && pwd); OUT=$1; PY=~/comfy-2026-11/venv/bin/python; mkdir -p "$OUT"
say() { echo "=== $(date '+%F %T %Z') $*"; }
end() { say "$*"; echo "$*" > "$OUT/QUEUE_STATUS"; exit; }
gate() {
  [ "$(systemctl is-active ollama)" = inactive ] || end "STOP: ollama is not inactive before $1"
  pgrep -f '[m]ain.py --port' >/dev/null && end "STOP: another ComfyUI is running before $1"
  for _ in $(seq 30); do
    [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ] && [ "$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)" -le 20 ] && return
    sleep 2
  done
  end "STOP: GPU not idle before $1"
}
verdict() { # prints "<median|none> <void reasons|ok>"
  $PY "$H/summarize.py" "$OUT" rushuna 3 16 >/dev/null && $PY - "$OUT/summary.json" "$1" <<'P'
import json, sys
c = [x for x in json.load(open(sys.argv[1])) if x["cell"] == sys.argv[2]][0]
print(c["median_s"] if c["median_s"] is not None else "none", "; ".join(c["void"]) or ("ok" if c["median_s"] is not None else "incomplete"))
P
}
for arm in Z K-GG M Q-GG Q-PE; do
  cell=$arm
  for try in 1 2; do
    [ $try = 2 ] && cell=$arm-rerun
    gate "$cell"; say "$cell start"
    $PY "$H/run_arm.py" --arm "$arm" --cell "$cell" --out "$OUT"
    read -r med why <<< "$(verdict "$cell")"; say "$cell median=$med $why"
    [ "$why" = ok ] && break
  done
  if [ "$arm" = Z ]; then
    [ "$why" = ok ] || end "STOP: Z void twice ($why)"
    awk -v m="$med" 'BEGIN{exit !(m>=17.5 && m<=21.3)}' || end "STOP: Z median $med s is outside 17.5-21.3"
  fi
  sleep 10
done
end "DONE"
