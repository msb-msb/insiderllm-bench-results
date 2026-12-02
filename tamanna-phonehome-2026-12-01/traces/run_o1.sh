D=/mnt/models/phonehome-2026-12-01; cd $D
export OLLAMA_MODELS=/mnt/models/agent-test-2026-12-01/models OLLAMA_HOST=127.0.0.1:11434
./trace_run.sh O1-ollama-default 150 ./o_action.sh -- /mnt/models/agent-test-2026-12-01/ollama/bin/ollama serve
