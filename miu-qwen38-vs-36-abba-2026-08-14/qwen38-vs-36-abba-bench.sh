#!/bin/bash
# Miu headless A-B-B-A bench — Qwen3.8-27B vs Qwen3.6-27B, both UD-Q4_K_XL, RTX 3090
#
# RUN THIS FROM A REAL TTY, AS ROOT:
#   Ctrl+Alt+F3  ->  log in  ->  sudo bash /home/minotaur/qwen38-vs-36-abba-bench.sh
#
# Do NOT run it from a desktop terminal: it stops lightdm, which kills the
# session the terminal lives in, taking the run with it.
#
# Adapted from trinity-headless-bench.sh (which has the pre-flight guard), NOT
# from miu-headless-bench.sh (which stops lightdm before discovering a missing
# file). Differences from Trinity: two models, A-B-B-A ordering, no -ncmoe
# ladder (both models are dense and fully resident in 24 GiB), drop_caches
# between models, and per-run thermal capture so the ordering claim is evidence.
#
# WHY A-B-B-A: three consecutive high-power runs on this rig measured
# 1905 -> 1890 MHz on the sm clock (-0.8%) as the card went 74C -> 76C.
# Both models here are dense and fully resident, so neither sheds heat the way
# an offload ladder does, and whichever ran second in a plain A-B would carry a
# one-directional penalty the same size as a plausible generation difference.
# A-B-B-A lets the A-vs-A and B-vs-B deltas measure the drift directly.

set -u
BIN=/home/minotaur/llama-bench-src/build/bin/llama-bench

M38=/home/minotaur/Desktop/qwen3.8-27b-gguf/Qwen3.8-27B-UD-Q4_K_XL.gguf
M36=/home/minotaur/Desktop/lucebox-hub/dflash/models/unsloth/Qwen3.6-27B-UD-Q4_K_XL.gguf

# Upstream LFS oids, fetched from the HF API 2026-08-14. These are the
# publisher's hashes, not a second local copy — the 2026-08-04 incident turned
# on exactly that distinction, where two local copies disagreed and the
# investigation picked the wrong one as authoritative.
SHA38=bee238bbeb3dc0a34bde4d0dedbaee1f98c009e8bb4226f03070054c12fb1372
SHA36=ff6941ded525b34eb159496762c29dd0ec6e71dc31b74d57e75d871a03eec259

# Read from the header, verified 2026-08-14. 3.8 is 65 because block 64 is the
# MTP/nextn head, not a transformer layer; transformer depth is 64 in both.
BLK38=65
BLK36=64

OUT=/home/minotaur/qwen38-vs-36-results
RAW=$OUT/raw.log
mkdir -p "$OUT"; chown minotaur:minotaur "$OUT"

if [ "$EUID" -ne 0 ]; then echo "Must run as root: sudo bash $0"; exit 1; fi

SAMPLER_PID=""

# fd 3 is the pristine console stderr. Opened before the traps are installed so
# restore() can always fall back to it, and before the stderr duplicator below
# so the duplicator can echo to the console without feeding itself.
exec 3>&2

restore() {
  local rc=$?   # MUST be the first line: every command below clobbers $?
  [ -n "$SAMPLER_PID" ] && kill "$SAMPLER_PID" 2>/dev/null
  wait "$SAMPLER_PID" 2>/dev/null
  # Stop feeding the stderr duplicator and give it a moment to drain, so a
  # message the shell printed on its way out lands in the log ABOVE the exit
  # banner instead of racing it or being lost entirely.
  exec 2>&3
  sleep 0.3
  echo "" | tee -a "$RAW"
  if [ "$rc" -eq 0 ]; then
    echo "=== EXIT rc=0 ===" | tee -a "$RAW"
  else
    echo "=== EXIT rc=$rc — ABORTED, no SWEEP_COMPLETE. Cause is on the stderr line(s) above. ===" | tee -a "$RAW"
  fi
  echo "=== restarting lightdm ===" | tee -a "$RAW"
  systemctl start lightdm
  rm -f "$OUT"/.v_* "$OUT"/.rung_*
  chown -R minotaur:minotaur "$OUT"
  echo "Desktop restored. Results in $OUT/raw.log"
}
trap restore EXIT
trap 'echo "=== INTERRUPTED (Ctrl-C) ===" | tee -a "$RAW"; exit 130' INT
trap 'echo "=== TERMINATED ===" | tee -a "$RAW"; exit 143' TERM
trap 'echo "=== HANGUP ===" | tee -a "$RAW"; exit 129' HUP

: > "$RAW"

# Duplicate stderr into the log. Every deliberate line in this script is tee'd,
# so before this the log only ever contained what the script MEANT to say — a
# shell-level abort (unbound variable, exec failure, fork failure) went to the
# tty and nowhere else. On 2026-08-14 that lost the cause of a silent abort that
# happened while the display was down, which is the exact failure the pre-flight
# guard exists to make impossible. Console output is unchanged; the log gains it.
exec 2> >(tee -a "$RAW" >&3)

echo "=== QWEN3.8 vs 3.6 A-B-B-A HEADLESS BENCH  $(date -Iseconds) ===" | tee -a "$RAW"

# ---------- pre-flight, desktop still up ----------
# Everything that can abort runs here. A bad file or an unexpected block count
# should cost nothing; aborting after lightdm is down loses the session for a
# run that was never going to be valid.
echo "" | tee -a "$RAW"; echo "=== PRE-FLIGHT (desktop still up) ===" | tee -a "$RAW"

check_model() {
  local path=$1 want_sha=$2 want_blk=$3 label=$4
  if [ ! -f "$path" ]; then
    echo "ABORT: $label not found: $path" | tee -a "$RAW"; exit 1
  fi
  case "$path" in
    /media/*) echo "ABORT: $label is on Storage_Disk_1. That drive corrupted three" \
                   "consecutive 17.9GB writes on 2026-08-14. Use the NVMe copy." \
                   | tee -a "$RAW"; exit 1 ;;
  esac
  echo "$label: $path ($(stat -c%s "$path") bytes)" | tee -a "$RAW"
  echo "  verifying sha256 (reads ~17 GiB off NVMe, ~1 min)..." | tee -a "$RAW"
  local got; got=$(sha256sum "$path" | awk '{print $1}')
  echo "    expected (upstream): $want_sha" | tee -a "$RAW"
  echo "    actual:              $got" | tee -a "$RAW"
  if [ "$got" != "$want_sha" ]; then
    echo "ABORT: $label sha256 mismatch — refusing to bench an unverified file." | tee -a "$RAW"; exit 1
  fi
  echo "    sha256 OK" | tee -a "$RAW"
  local blk; blk=$(read_blk "$path")
  echo "  qwen35.block_count from file: $blk (expected $want_blk)" | tee -a "$RAW"
  if [ "$blk" != "$want_blk" ]; then
    echo "ABORT: $label block_count is $blk, expected $want_blk." | tee -a "$RAW"; exit 1
  fi
  local arch; arch=$(read_arch "$path")
  echo "  general.architecture: $arch" | tee -a "$RAW"
  if [ "$arch" != "qwen35" ]; then
    echo "ABORT: $label architecture '$arch' is not qwen35 — the pin may not support it." | tee -a "$RAW"; exit 1
  fi
}

read_kv() {
python3 - "$1" "$2" <<'PY'
import struct,sys
b=open(sys.argv[1],'rb').read(96_000_000); want=sys.argv[2]; o=[0]
def u32(): v=struct.unpack_from('<I',b,o[0])[0]; o[0]+=4; return v
def u64(): v=struct.unpack_from('<Q',b,o[0])[0]; o[0]+=8; return v
def s():
    n=u64(); v=b[o[0]:o[0]+n].decode('utf-8','replace'); o[0]+=n; return v
if b[:4]!=b'GGUF': print('ERR_NOT_GGUF'); sys.exit()
o[0]=4; u32(); u64(); nkv=u64()
R={0:1,1:1,2:2,3:2,4:4,5:4,6:4,7:1,10:8,11:8,12:8}
def skip(t):
    if t==8: s()
    elif t==9:
        et=u32(); n=u64()
        for _ in range(n): skip(et)
    else: o[0]+=R[t]
def readv(t):
    if t==4: return u32()
    if t==10: return u64()
    if t==8: return s()
    skip(t); return None
try:
    for _ in range(nkv):
        k=s(); t=u32()
        if k==want: print(readv(t)); sys.exit()
        skip(t)
except Exception: pass
print('ERR_NOT_FOUND')
PY
}
read_blk()  { read_kv "$1" qwen35.block_count; }
read_arch() { read_kv "$1" general.architecture; }

# Binary first: it is the cheapest thing that can abort, and the two sha256
# passes below cost ~40s each. Checks that it exists, that its RUNPATH resolves
# (it is a 17 KB wrapper over libggml-cuda.so and friends in the same dir), and
# that it starts as minotaur — the same user the sweep runs it as.
echo "llama-bench: $BIN" | tee -a "$RAW"
if [ ! -x "$BIN" ]; then
  echo "ABORT: llama-bench missing or not executable: $BIN" | tee -a "$RAW"; exit 1
fi
# --help, not --version: this build has no --version and exits 1 on it. --help
# exits 0 and still pays the full cost we care about — it loads libggml-cuda.so
# and runs ggml_cuda_init, so it proves the libs resolve and the GPU comes up.
if ! sudo -u minotaur timeout 120 "$BIN" --help >/dev/null 2>&1; then
  echo "ABORT: llama-bench will not start as minotaur (shared libs or CUDA init)." | tee -a "$RAW"
  sudo -u minotaur timeout 120 "$BIN" --help 2>&1 | head -5 | tee -a "$RAW"
  exit 1
fi
echo "  starts as minotaur, libs resolve, CUDA init OK" | tee -a "$RAW"
echo "" | tee -a "$RAW"

check_model "$M38" "$SHA38" "$BLK38" "Qwen3.8-27B"
echo "" | tee -a "$RAW"
check_model "$M36" "$SHA36" "$BLK36" "Qwen3.6-27B"

DRIVER=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1)
echo "" | tee -a "$RAW"
echo "nvidia driver: $DRIVER" | tee -a "$RAW"
echo "llama.cpp build: $(cd /home/minotaur/llama-bench-src && git describe --tags 2>/dev/null) $(cd /home/minotaur/llama-bench-src && git rev-parse --short HEAD 2>/dev/null)" | tee -a "$RAW"

echo "" | tee -a "$RAW"; echo "=== DMIDECODE MEMORY ===" | tee -a "$RAW"
dmidecode -t memory 2>&1 | grep -E "Size:|Type:|Type Detail:|Speed:|Configured|Locator:|Rank|Manufacturer|Part Number" | tee -a "$RAW"

# ---------- go headless ----------
echo "" | tee -a "$RAW"; echo "=== stopping lightdm ===" | tee -a "$RAW"
systemctl stop lightdm
sleep 8
DM_STATE=$(systemctl is-active lightdm 2>&1)
XORG=$(pgrep -x Xorg 2>/dev/null | wc -l)
echo "lightdm is-active: $DM_STATE | Xorg: $XORG" | tee -a "$RAW"
if [ "$DM_STATE" = "active" ] || [ "$XORG" -gt 0 ]; then
  echo "ABORT: display manager did not stop — refusing to bench a contaminated rig." | tee -a "$RAW"; exit 1
fi

sync; echo 3 > /proc/sys/vm/drop_caches
echo "=== resetting swap ===" | tee -a "$RAW"
swapoff -a 2>&1 | tee -a "$RAW"; swapon -a 2>&1 | tee -a "$RAW"
sleep 3

echo "" | tee -a "$RAW"; echo "=== HEADLESS BASELINE ===" | tee -a "$RAW"
nvidia-smi --query-gpu=memory.total,memory.used,memory.free,temperature.gpu,driver_version --format=csv | tee -a "$RAW"
grep -E "MemTotal|MemAvailable|SwapFree" /proc/meminfo | tee -a "$RAW"

# ---------- sweep ----------
sample_vram() {
  local peak=0 tmax=0 lab=$1
  while true; do
    read -r used temp sm pw <<< "$(nvidia-smi --query-gpu=memory.used,temperature.gpu,clocks.sm,power.draw \
      --format=csv,noheader,nounits | tr -d ',')"
    [ "${used:-0}" -gt "$peak" ] 2>/dev/null && peak=$used
    [ "${temp:-0}" -gt "$tmax" ] 2>/dev/null && tmax=$temp
    echo "$peak $tmax ${temp:-0} ${sm:-0} ${pw:-0}" > "$OUT/.v_$lab"
    sleep 2
  done
}

run() {
  # `lab` MUST be a separate statement. `local` is a builtin, so bash expands
  # ALL of its arguments before the builtin runs and creates any of the names —
  # `local slot=$3 lab="${slot}_..."` expands ${slot} in the caller's scope,
  # where it does not exist. Under `set -u` that is a fatal error, not an empty
  # string, and it killed the 2026-08-14 run at the first call to run().
  # Trinity avoided it by building lab from the positionals ("n${1}_d${2}");
  # adapting that line to named locals for the A-B-B-A slots introduced this.
  local model=$1 label=$2 slot=$3
  local lab="${slot}_${label}"
  local rung="$OUT/.rung_$lab"
  echo "" | tee -a "$RAW"
  echo "===== SLOT $slot : $label =====" | tee -a "$RAW"
  echo "start_temp: $(nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader)" | tee -a "$RAW"
  echo "0 0 0 0 0" > "$OUT/.v_$lab"
  sample_vram "$lab" & local sp=$!
  SAMPLER_PID=$sp
  sudo -u minotaur timeout 3000 "$BIN" -m "$model" -ngl 99 \
       -fa 1 -p 512 -n 128 -d 0,4096,8192 -r 5 2>&1 | tee "$rung" | tee -a "$RAW"
  local rc=${PIPESTATUS[0]}
  kill $sp 2>/dev/null; wait $sp 2>/dev/null; SAMPLER_PID=""
  # Seed the defaults: if the sampler was killed mid-write the file can be empty,
  # read leaves these unset, and `set -u` would abort the sweep at the echo below
  # — silently, with the display already down. Same failure class as the lab bug.
  local peak=0 tmax=0 temp=0 sm=0 pw=0
  read -r peak tmax temp sm pw < "$OUT/.v_$lab" || true
  echo "[VRAM peak ${peak} MiB | temp_max ${tmax}C | temp_end ${temp}C | sm ${sm} MHz | pwr ${pw} W | rc=$rc]" | tee -a "$RAW"
  grep -E "MemAvailable|SwapFree" /proc/meminfo | tr '\n' ' ' | tee -a "$RAW"; echo "" | tee -a "$RAW"
  return $rc
}

# drop_caches between models so the second load is not warmed by the first.
# Both files are ~17 GiB and the box has 62 GiB, so both would otherwise sit in
# page cache and only the first load would pay the read.
between() {
  echo "" | tee -a "$RAW"; echo "--- drop_caches between models ---" | tee -a "$RAW"
  sync; echo 3 > /proc/sys/vm/drop_caches
  sleep 5
  echo "temp after drop: $(nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader)" | tee -a "$RAW"
}

run "$M38" "qwen38" A1 || echo "[FAILED A1]" | tee -a "$RAW"
between
run "$M36" "qwen36" B1 || echo "[FAILED B1]" | tee -a "$RAW"
between
run "$M36" "qwen36" B2 || echo "[FAILED B2]" | tee -a "$RAW"
between
run "$M38" "qwen38" A2 || echo "[FAILED A2]" | tee -a "$RAW"

rm -f "$OUT"/.v_* "$OUT"/.rung_*
echo "" | tee -a "$RAW"; echo "SWEEP_COMPLETE $(date -Iseconds)" | tee -a "$RAW"
