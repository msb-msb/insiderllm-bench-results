#!/bin/bash
# G11 item 4 load test on this rig: every file its arms use goes through its loader node on the pinned stack, in a
# reduced graph (workflows/loadtest/), one run per arm, nothing scored. Each arm gets a fresh ComfyUI with its own
# G5 flags (V1-8G --reserve-vram 4, V3-Q4-L --disable-dynamic-vram, V5-6G --reserve-vram 6).
# Afterwards: grep the LTX transformer's "loaded completely/partially" line in V3-Q4-L's comfy.log (V-C7's signal).
set -u
cd "$(dirname "$0")"
OUT=~/video-2026-12/records/loadtest-$(hostname)-$(date +%F)
case "$(hostname)" in
  Tamanna) ARMS="V1 V2-Q4 V2-Q8 V2-F V4-Q4 V4-Q8 V3-I8 V3-Q4 V5" ;;
  rushuna) ARMS="V1 V1-Q8 V1-8G V2-Q4 V4-Q4 V3-Q4 V3-Q4-L V5 V5-6G" ;;
esac
mkdir -p "$OUT"
for a in $ARMS; do
  echo "=== $a $(date +%T)"
  ../venv/bin/python run_arm.py --arm "$a" --out "$OUT" --load-test
done
echo "=== loaded lines (V3 transformer)"
grep -hE "loaded (completely|partially)|Staged" "$OUT"/V3-Q4*-loadtest/comfy.log 2>/dev/null | head -20
echo LOADTEST-DONE
