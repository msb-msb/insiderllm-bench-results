cd /mnt/llmdata/coding-fim-2026-12/setup-test
export HF_HUB_DISABLE_IMPLICIT_TOKEN=1 HF_HOME=$PWD/hfhome LD_LIBRARY_PATH=$HOME/cuda-12.8/lib64 PATH=$PWD/v/bin:/mnt/llmdata/qwen4-2026-12-04/llama.cpp/build/bin:$PATH
[ -x v/bin/hf ] || { python3 -m venv v && v/bin/pip -q install huggingface_hub; }
waitup(){ for i in $(seq 900); do kill -0 $P 2>/dev/null || { echo died; return 1; }; curl -sf http://127.0.0.1:$1/health >/dev/null && return 0; sleep 1; done; return 1; }
fin(){ nvidia-smi --query-gpu=memory.used --format=csv,noheader; kill $P; wait $P 2>/dev/null; sleep 2; }
fimtest(){ curl -s http://127.0.0.1:8012/infill -d '{"input_prefix":"def is_even(n):\n    return ","input_suffix":"\n\nprint(is_even(4))\n","n_predict":16}' | python3 -c "import json,sys; o=json.load(sys.stdin); print(repr(o['content']))"; }
echo "## 7B autocomplete"
hf download ggml-org/Qwen2.5-Coder-7B-Q8_0-GGUF --include "*.gguf" --local-dir . 2>&1 | tail -1
llama-server -m qwen2.5-coder-7b-q8_0.gguf --port 8012 -c 8192 -np 1 -ngl 99 -fa on > f7.log 2>&1 & P=$!; waitup 8012 && fimtest; fin
echo "## 1.5B autocomplete"
hf download ggml-org/Qwen2.5-Coder-1.5B-Q8_0-GGUF --include "*.gguf" --local-dir . 2>&1 | tail -1
llama-server -m qwen2.5-coder-1.5b-q8_0.gguf --port 8012 -c 8192 -np 1 -ngl 99 -fa on > f1.log 2>&1 & P=$!; waitup 8012 && fimtest; fin
tool(){ curl -s http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' -d '{"model":"'$1'","messages":[{"role":"user","content":"What is in the file a.txt? Use the tool."}],"tools":[{"type":"function","function":{"name":"read_file","parameters":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}}}]}' | python3 -c "import json,sys; m=json.load(sys.stdin)['choices'][0]['message']; print(m.get('tool_calls'))"; }
echo "## 12 GB, Qwen 4"
llama-server -m UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf -a qwen4 --port 8080 \
  -c 65536 -np 1 -ngl 99 -ncmoe 27 -fa on --jinja \
  --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 > s12.log 2>&1 & P=$!; waitup 8080 && tool qwen4; fin
echo "## 12 GB, Bonsai"
hf download prism-ml/Ternary-Bonsai-2.5-27B-GGUF Ternary-Bonsai-2.5-27B-Q2_0.gguf --local-dir . 2>&1 | tail -1
llama-server -m Ternary-Bonsai-2.5-27B-Q2_0.gguf -a bonsai --port 8080 \
  -c 65536 -np 1 -ngl 99 -fa on --jinja \
  --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 > sb.log 2>&1 & P=$!; waitup 8080 && tool bonsai; fin
sha256sum *.gguf; echo S12DONE
