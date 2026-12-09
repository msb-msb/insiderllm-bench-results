#!/bin/bash
# logs mem/swap each second; kills LM Studio engine processes if swap used > 1 GiB. Stops after $1 seconds.
end=$((SECONDS+${1:-300}))
while [ $SECONDS -lt $end ]; do
  su=$(awk "/SwapTotal/{t=\$2}/SwapFree/{f=\$2}END{print t-f}" /proc/meminfo)
  ma=$(awk "/MemAvailable/{print \$2}" /proc/meminfo)
  echo "$(date -u +%T) swap_used_kB=$su memavail_kB=$ma"
  if [ "$su" -gt 1048576 ]; then echo "KILL: swap over 1 GiB"; pkill -f "extensions/backends/llama.cpp" ; fi
  sleep 1
done
