#!/bin/bash
# usage: cap.sh name cmd...   -> runs cmd, saves ANSI-stripped stdout+stderr with timestamp + rc
n=$1; shift
{ echo "# $(date -u +%FT%TZ) \$ $*"; "$@" 2>&1; echo "# rc=$?"; } | sed -r "s/\x1b\[[0-9;]*[A-Za-z]//g" > ~/lmstudio-repro/cap/$n.txt
cat ~/lmstudio-repro/cap/$n.txt
