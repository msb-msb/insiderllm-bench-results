#!/bin/bash
# cubie-a7a-llm-2026-12 G4 M5-S fit check (session 0, not scored). usage: fit_check.sh OUTDIR FILE
# Warm-read the file, run T2-big decode -n 128 -d 512 -r 1 under the sampler, report deltas against the pass rule.
set -uo pipefail
OUT=$1; F=$2; T=$(basename "$F" .gguf); H=$(dirname "$0"); SZ=$(stat -c %s "$F")
mkdir -p "$OUT"; cat "$F" > /dev/null; fincore "$F" > "$OUT/$T${SUF:-}.fit.fincore" 2>&1
BIN=${BIN:-$HOME/bench/llama.cpp-7b923e60/build-cpu/bin/llama-bench}
mkdir -p "$OUT"; taskset -c 6,7 "$BIN" -m "$F" -t 2 -p 0 -n 128 -d 512 -r 1 -ngl 0 ${EXTRA:-} -o jsonl > "$OUT/$T${SUF:-}.fit.jsonl" 2> "$OUT/$T${SUF:-}.fit.err" &
BP=$!; "$H/sampler.sh" $BP "$OUT/$T${SUF:-}.fit.csv" & SP=$!; wait $BP; RC=$?; wait $SP
python3 - "$OUT/$T${SUF:-}.fit.csv" "$SZ" "$RC" <<'P'
import csv,sys
r=list(csv.DictReader(open(sys.argv[1]))); sz=int(sys.argv[2]); rc=int(sys.argv[3])
d=lambda k:int(r[-1][k])-int(r[0][k])
mf,si,sec=d('pgmajfault'),d('pswpin'),d('blk_sectors_read'); frac=sec*512/sz
hwm=max(int(x['VmHWM_kB'] or 0) for x in r)/1e6
ok=rc==0 and mf<100 and frac<0.01 and si==0
print(f"rc={rc} samples={len(r)} pgmajfault+={mf} pswpin+={si} mmc_read={sec*512/1e6:.1f}MB ({frac*100:.2f}% of file) VmHWM_peak={hwm:.2f}GB -> {'PASS' if ok else 'FAIL'}")
P
