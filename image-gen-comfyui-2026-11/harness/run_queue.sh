#!/bin/bash
# Run a rig's cells in lock order (G7 + A1 + A2). Usage: run_queue.sh tamanna|rushuna [first-cell] [last-cell]
# last-cell stops the queue after that cell (Rushuna runs in file passes, so later cells' models aren't on disk yet).
# Each line: cell arm [run_arm.py flags]. -L cells add --disable-dynamic-vram (A2 a); A11-ESRGAN adds --cache-none (A2 b).
set -u
RIG=$1; START=${2:-}; STOP=${3:-}
H=$(cd "$(dirname "$0")" && pwd); OUT=~/comfy-2026-11/runs-$RIG
PY=~/comfy-2026-11/venv/bin/python
D=--extra-arg=--disable-dynamic-vram
tamanna() { cat <<Q
A1 A1
A2 A2
A3 A3
A4a A4a
A4a-L A4a $D
A4a-R2 A4a --reserve-vram 2
A4a-R2-L A4a --reserve-vram 2 $D
A4a-R4 A4a --reserve-vram 4
A4a-R4-L A4a --reserve-vram 4 $D
A4a-R6 A4a --reserve-vram 6
A4a-R6-L A4a --reserve-vram 6 $D
A4b A4b
A4c A4c
A4d A4d
A5 A5
A5b A5b
A6-INT8 A6-INT8
A6-BF16 A6-BF16
A7 A7
A7b A7b
A8 A8
A9-BF16 A9-BF16
A11-ESRGAN A11-ESRGAN --extra-arg=--cache-none
A11-SeedVR2 A11-SeedVR2
A12 A12
Q
}
rushuna() { cat <<Q
A1 A1
A2 A2
A3 A3
A4b A4b
A4c A4c
A4d A4d
A5 A5
A6-INT8 A6-INT8
A7 A7
A7b A7b
A8 A8
A9-GGUF A9-GGUF
A11-ESRGAN A11-ESRGAN --extra-arg=--cache-none
A11-SeedVR2 A11-SeedVR2
A5-8G A5 --reserve-vram 4
A5-8G-L A5 --reserve-vram 4 $D
A6-INT8-8G A6-INT8 --reserve-vram 4
A6-INT8-8G-L A6-INT8 --reserve-vram 4 $D
A7-8G A7 --reserve-vram 4
A7-8G-L A7 --reserve-vram 4 $D
A4d-8G A4d --reserve-vram 4
A4d-8G-L A4d --reserve-vram 4 $D
A2-8G A2 --reserve-vram 4
A2-8G-L A2 --reserve-vram 4 $D
Q
}
go=${START:+0}; go=${go:-1}
$RIG | while read -r cell arm flags; do
  [ "$go" = 0 ] && { [ "$cell" = "$START" ] && go=1 || continue; }
  [ -f "$OUT/$cell/result.json" ] && { echo "skip $cell (done)"; continue; }
  echo "=== $(date '+%F %T') $cell"
  # shellcheck disable=SC2086
  $PY "$H/run_arm.py" --arm "$arm" --cell "$cell" --out "$OUT" $flags
  sleep 10
  [ -n "$STOP" ] && [ "$cell" = "$STOP" ] && break
done
echo "=== $(date '+%F %T') QUEUE DONE"
