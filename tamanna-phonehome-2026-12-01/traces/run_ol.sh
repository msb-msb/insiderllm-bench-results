D=/mnt/models/phonehome-2026-12-01; cd $D
O=/mnt/models/agent-test-2026-12-01/ollama/bin/ollama
export OLLAMA_MODELS=/mnt/models/agent-test-2026-12-01/models OLLAMA_HOST=127.0.0.1:11434
OLLAMA_NO_CLOUD=1 ./trace_run.sh O2-ollama-nocloud 150 ./o_action.sh -- $O serve
OLLAMA_NO_CLOUD=1 ./trace_run.sh O3-ollama-nocloud-pull 200 ./o3_action.sh -- $O serve
unset OLLAMA_HOST
LS=$D/llamacpp/llama-b12909/llama-server
export LLAMA_CACHE=$D/llama-cache
./trace_run.sh L2-llamacpp-hf-first 200 ./l_action.sh -- $LS -hf bartowski/Qwen_Qwen3.5-0.8B-GGUF:Q4_K_M --port 8090 -c 4096
./trace_run.sh L3-llamacpp-hf-cached 90 ./l_action.sh -- $LS -hf bartowski/Qwen_Qwen3.5-0.8B-GGUF:Q4_K_M --port 8090 -c 4096
./trace_run.sh L4-llamacpp-hf-offline 90 ./l_action.sh -- $LS -hf bartowski/Qwen_Qwen3.5-0.8B-GGUF:Q4_K_M --offline --port 8090 -c 4096
G=$(find $LLAMA_CACHE -name "*Q4_K_M.gguf" | head -1); echo "GGUF=$G"; sha256sum "$G" > gguf-sha256.txt
./trace_run.sh L1-llamacpp-local-file 90 ./l_action.sh -- $LS -m "$G" --port 8090 -c 4096
echo ALL_OL_DONE
