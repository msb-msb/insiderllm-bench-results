#!/bin/bash
# trace_run.sh LABEL SECONDS [ACTION_SCRIPT] -- CMD...
# Runs CMD under strace (connect/sendto/sendmmsg/write), runs ACTION_SCRIPT (if not "-") after 20 s,
# stops CMD after SECONDS. Output: LABEL.strace, LABEL.out, LABEL.action.
set -u
L=$1; T=$2; A=$3; shift 4
echo "=== $L start $(date -Is)  cmd: $*" | tee "$L.meta"
strace -f -tt -s 400 -e trace=connect,sendto,sendmmsg,write -o "$L.strace" "$@" > "$L.out" 2>&1 &
SP=$!
if [ "$A" != "-" ]; then
  sleep 20
  echo "--- action $(date -Is)" >> "$L.meta"
  bash "$A" > "$L.action" 2>&1
fi
end=$(( $(date +%s) + T )); while [ "$(date +%s)" -lt "$end" ] && kill -0 $SP 2>/dev/null; do sleep 1; done
# stop the traced program (strace's children), then strace itself
pkill -TERM -P $SP 2>/dev/null; sleep 3; kill -TERM $SP 2>/dev/null; wait $SP 2>/dev/null
echo "=== $L end $(date -Is)" | tee -a "$L.meta"
