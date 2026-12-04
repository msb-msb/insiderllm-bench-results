#!/bin/bash
# Drop page cache of idle model files once per new llama-server (load time, before scored requests). Logs each eviction.
cd ~/bench/sub3b/models
last=""
while pgrep -f "bash harness/run_cell[s].sh" >/dev/null; do
  pid=$(pgrep -n llama-server)
  if [ -n "$pid" ] && [ "$pid" != "$last" ]; then
    cur=$(tr "\0" " " < /proc/$pid/cmdline | grep -o "models/[^ ]*" | xargs -n1 basename)
    python3 -I -c "
import os,sys
cur=set(sys.argv[1:])
for f in sorted(os.listdir(\".\")):
    if f.endswith(\".gguf\") and f not in cur:
        fd=os.open(f,os.O_RDONLY); os.posix_fadvise(fd,0,0,os.POSIX_FADV_DONTNEED); os.close(fd)
" $cur
    echo "$(date -Is) evicted idle files; server $pid on $cur; $(free -m | awk "/Mem/{print \"free \"\$4\" MiB\"}")" >> ~/bench/sub3b/results/uncho/evict.log
    last=$pid
  fi
  sleep 2
done
