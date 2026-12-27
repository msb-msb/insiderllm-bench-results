#!/usr/bin/env bash
# luvia bench — same protocol as the Miu run so the two are comparable.
#  -c 4096 explicitly (unset context made models grab their full 128K training
#   context on the first Miu pass and falsely condemned Llama/Phi)
#  CPU-only is structural here: this build ships no GPU backend at all.
#  -t 4 primary (core count), plus -t 2 / -t 3 — on a 35 W part fewer threads
#   may win on turbo headroom, which did not apply on Miu's desktop chip.
set -uo pipefail
cd ~/llm_bench
export LD_LIBRARY_PATH=~/llm_bench/bin
BENCH=./bin/llama-bench
CLI=./bin/llama-cli

M=(
"models/gemma-3-1b-it-gguf/google_gemma-3-1b-it-Q4_K_M.gguf"
"models/smollm3-3b-gguf/HuggingFaceTB_SmolLM3-3B-Q4_K_M.gguf"
"models/llama-3.2-3b-instruct-gguf/Llama-3.2-3B-Instruct-Q4_K_M.gguf"
"models/gemma-3-4b-it-gguf/google_gemma-3-4b-it-Q4_K_M.gguf"
)

echo "#### PASS 1: llama-bench, t=4 (primary, comparable to Miu) ####"
for m in "${M[@]}"; do
    echo "--- $m ---"
    $BENCH -m "$m" -t 4 -p 512 -n 128 -r 3 -o csv 2>/dev/null | grep -v '^build\|^load_backend'
done

echo "#### PASS 2: thread sweep t=2 / t=3 ####"
for t in 2 3; do
  for m in "${M[@]}"; do
    echo "--- t=$t $m ---"
    $BENCH -m "$m" -t $t -p 512 -n 128 -r 2 -o csv 2>/dev/null | grep -v '^build\|^load_backend'
  done
done

echo "#### PASS 3: RAM + cold load (c=4096, --no-mmap) ####"
for m in "${M[@]}"; do
    echo "=== $m ==="
    python3 uncache.py "$m" 2>&1
    /usr/bin/time -f "    wall_s=%e  max_rss_kb=%M" \
        $CLI -m "$m" -t 4 -c 4096 --no-mmap --no-warmup -st -no-cnv \
        -n 4 -p "Say OK." --temp 0 2>&1 | grep -E "wall_s=" | sed 's/^/  /'
done

echo "#### PASS 4: end-to-end classification — WALL TIME TO USABLE ANSWER ####"
SYS="You are a classifier. Reply with exactly one word and nothing else."
declare -a P=(
"Classify into one of QUESTION, COMMAND, STATEMENT. Message: what is the weather like today"
"Classify into one of POSITIVE, NEGATIVE, NEUTRAL. Message: the delivery arrived three days late"
"Classify into one of CODE, PROSE, DATA. Message: SELECT name FROM users WHERE id = 4"
)
for m in "${M[@]}"; do
    name=$(basename $(dirname "$m"))
    # warm the file cache first: this measures INFERENCE latency, not disk.
    $CLI -m "$m" -t 4 -c 4096 --no-warmup -st -no-cnv -n 1 -p hi --temp 0 >/dev/null 2>&1
    i=0
    for p in "${P[@]}"; do
        i=$((i+1))
        t0=$(date +%s.%N)
        raw=$($CLI -m "$m" -t 4 -c 4096 --no-warmup -st -no-cnv --jinja \
              -sys "$SYS" -p "$p" -n 600 --temp 0 2>/dev/null)
        t1=$(date +%s.%N)
        printf '%s' "$raw" > /tmp/luvia_raw.txt
        python3 - "$name" "$i" "$(python3 -c "print(f'{$t1-$t0:.2f}')")" <<'PY'
import re,sys
name,idx,wall=sys.argv[1],sys.argv[2],sys.argv[3]
raw=open("/tmp/luvia_raw.txt",errors="replace").read()
m=re.search(r'^> .*?$(.*?)(?=^\[ Prompt:|^llama_perf)', raw, re.S|re.M)
body=(m.group(1) if m else "").strip()
runs=re.search(r'eval time =.*?/\s*(\d+)\s+runs', raw)
rate=re.search(r'Generation: ([\d.]+) t/s', raw)
chars=len(body); approx=max(1,round(chars/4))
tok=runs.group(1) if runs else f"~{approx}"
think="YES" if re.search(r'<think|\[Start thinking\]|Thinking Process', body, re.I) else "no"
print(f"  {name} p{idx}: WALL={wall}s  tokens={tok}  chars={chars}  "
      f"gen_rate={rate.group(1) if rate else '?'}  thinking={think}")
print(f"      -> {' '.join(body.split())[:100]}")
PY
    done
done
echo "LUVIA_ALL_DONE"
