#!/bin/bash
# cubie-a7a-llm-2026-12 G6 sampler: once a second while PID lives, read /sys and /proc only.
# usage: sampler.sh PID OUT.csv [SKIN_STOP_mC]   (kills PID and writes SKIN_STOP if skin_zone >= limit)
PID=$1; OUT=$2; SKIN=${3:-48000}
Z=(/sys/class/thermal/thermal_zone*); C=(/sys/class/thermal/cooling_device*); P=(/sys/devices/system/cpu/cpufreq/policy*)
BLK=$(ls -d /sys/block/mmcblk1 2>/dev/null || ls -d /sys/block/nvme0n1 /sys/block/sda 2>/dev/null | head -1)
{ printf 't'; for z in "${Z[@]}"; do printf ',%s' "$(cat $z/type)"; done
  for p in "${P[@]}"; do printf ',freq_%s,maxfreq_%s' "${p##*/}" "${p##*/}"; done
  for c in "${C[@]}"; do printf ',cd_%s' "$(cat $c/type)"; done
  echo ',pgmajfault,pswpin,pswpout,blk_sectors_read,VmRSS_kB,VmHWM_kB,RssAnon_kB,RssFile_kB'; } > "$OUT"
skinz=""; for z in "${Z[@]}"; do [ "$(cat $z/type)" = skin_zone ] && skinz=$z/temp; done
while kill -0 $PID 2>/dev/null; do
  l="$(date +%s.%N)"
  for z in "${Z[@]}"; do l+=",$(cat $z/temp)"; done
  for p in "${P[@]}"; do l+=",$(cat $p/scaling_cur_freq),$(cat $p/scaling_max_freq)"; done
  for c in "${C[@]}"; do l+=",$(cat $c/cur_state)"; done
  l+=",$(awk '/^pgmajfault /{a=$2}/^pswpin /{b=$2}/^pswpout /{c=$2}END{print a","b","c}' /proc/vmstat)"
  l+=",$(awk '{print $3}' $BLK/stat)"
  l+=",$(awk '/^VmRSS:/{a=$2}/^VmHWM:/{b=$2}/^RssAnon:/{c=$2}/^RssFile:/{d=$2}END{print a","b","c","d}' /proc/$PID/status 2>/dev/null)"
  echo "$l" >> "$OUT"
  if [ -n "$skinz" ] && [ "$(cat $skinz)" -ge "$SKIN" ]; then echo "SKIN_STOP $(date -Is) $(cat $skinz)" >> "$OUT.events"; kill $PID; fi
  sleep 1
done
