D=/mnt/models/phonehome-2026-12-01; cd $D
H=$D/home-o4; mkdir -p $H/.ollama; echo '{ "disable_ollama_cloud": true }' > $H/.ollama/server.json; cat $H/.ollama/server.json
HOME=$H OLLAMA_MODELS=/mnt/models/agent-test-2026-12-01/models OLLAMA_HOST=127.0.0.1:11434 ./trace_run.sh O4-ollama-serverjson 90 ./o_action.sh -- /mnt/models/agent-test-2026-12-01/ollama/bin/ollama serve
grep "cloud disabled" O4-ollama-serverjson.out | cut -c1-150; python3 parse_strace.py O4-ollama-serverjson.strace; head -c 120 O4-ollama-serverjson.action; echo
