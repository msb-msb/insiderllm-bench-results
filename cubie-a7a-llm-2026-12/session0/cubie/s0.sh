#!/bin/bash
cd $HOME/bench
sha256sum stream.c; gcc -O3 -fopenmp -DSTREAM_ARRAY_SIZE=40000000 -DNTIMES=20 stream.c -o stream || exit 1
{ echo "== cubie STREAM $(date -Is)"; cat /sys/class/thermal/thermal_zone3/temp
  echo "-- 1 thread, A76 (taskset -c 7)"; OMP_NUM_THREADS=1 taskset -c 7 ./stream | grep -E "Copy|Scale|Add|Triad|Threads counted"
  echo "-- 2 threads, A76s (taskset -c 6,7)"; OMP_NUM_THREADS=2 taskset -c 6,7 ./stream | grep -E "Copy|Scale|Add|Triad|Threads counted"
  echo "-- 8 threads, all cores"; OMP_NUM_THREADS=8 ./stream | grep -E "Copy|Scale|Add|Triad|Threads counted"
  cat /sys/class/thermal/thermal_zone3/temp /sys/class/thermal/cooling_device7/cur_state; } > s0/stream-cubie.txt 2>&1
echo STREAM_DONE $(date -Is)
for f in models/Qwen_Qwen3.5-0.8B-Q4_K_M.gguf models/Qwen_Qwen3.5-0.8B-Q8_0.gguf models/Qwen_Qwen3.5-2B-Q4_K_M.gguf models/Qwen_Qwen3.5-4B-Q4_K_M.gguf models/google_gemma-4-E2B-it-Q4_K_M.gguf models/google_gemma-4-E4B-it-Q4_K_M.gguf; do
  ./run_cell.sh s0/smoke $(basename $f .gguf) T2-big $f smoke 1800; done
echo SMOKE_DONE $(date -Is)
./fit_check.sh s0/fit models/google_gemma-4-E4B-it-Q3_K_M.gguf
echo ALL_DONE $(date -Is)
