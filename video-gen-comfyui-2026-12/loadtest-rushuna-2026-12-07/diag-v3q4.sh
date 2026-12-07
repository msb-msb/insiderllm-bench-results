#!/bin/bash
# Diagnostic load test (not scored): V3-Q4 reduced graph with VRAM headroom, after the default run OOMed.
cd ~/video-2026-12/harness
O=~/video-2026-12/records/loadtest-rushuna-2026-12-07-diag
for rv in 2 3; do
  ../venv/bin/python run_arm.py --arm V3-Q4 --load-test --out $O --extra-flag=--reserve-vram=$rv --cell-suffix=-rv$rv
done
echo DIAG-DONE
