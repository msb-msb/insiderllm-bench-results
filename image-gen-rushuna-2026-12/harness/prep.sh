#!/bin/bash
# After the transfer: rehash + link, load test, vet both GGUFs, pip freeze. Usage: prep.sh <transfer-dir>
T=$1; H=$(cd "$(dirname "$0")" && pwd); R=$H/../prep; PY=~/comfy-2026-11/venv/bin/python; S=/mnt/llmdata/LLM_repo/image-gen-2026-12
mkdir -p "$R"; cd "$R" || exit 1
until [ -f "$T/canon-a.exit" ] && [ -f "$T/canon-b.exit" ] && [ -f "$T/canon-c.exit" ]; do sleep 5; done
[ "$(cat "$T"/canon-[abc].exit | sort -u)" = 0 ] || { echo "TRANSFER FAILED"; exit 1; }
$PY "$H/stage.py" --log rehash-before.jsonl --link || { echo "REHASH FAILED"; exit 1; }
$PY "$H/load_test.py" load-test.json; echo "load test exit $?"
for x in "krea $S/byteshape/Krea-2-Turbo-GGUF/Krea-2-Turbo-Q4_K_M-4.93bpw.gguf comfy-org-krea2_turbo_bf16-safetensors-header.json" \
         "qwen $S/unsloth/Qwen-Image-2.1-Turbo-GGUF/qwen-image-2.1-turbo-Q4_K_M.gguf comfy-org-qwen_image_2.1_turbo_bf16-header.json"; do
  set -- $x; $PY -I "$H/../vet/vet_gguf.py" --reference "$H/../vet/$3" "$2" > "vet-$1.txt"; echo "vet $1 exit $?"; grep -E "\[|trailing|tensors:|RESULT" "vet-$1.txt" | head -12
done
$(command -v uv || echo ~/.local/bin/uv) pip freeze --python $PY > pip-freeze.txt; diff ~/comfy-2026-11/pip-freeze.txt pip-freeze.txt && echo "pip freeze identical"
echo PREP DONE
