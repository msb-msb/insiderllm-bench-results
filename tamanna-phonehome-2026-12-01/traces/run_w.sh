D=/mnt/models/phonehome-2026-12-01; cd $D
OW=$D/owui/bin/open-webui
export OLLAMA_BASE_URL=http://127.0.0.1:11434 WEBUI_SECRET_KEY=phonehome-test XDG_CACHE_HOME=$D/xdg-cache TIKTOKEN_CACHE_DIR=$D/xdg-cache/tiktoken UV_CACHE_DIR=$D/uv-cache
rm -rf $D/owui-data-w1 $D/owui-data-w2; mkdir -p $D/owui-data-w1 $D/owui-data-w2
HF_HOME=$D/hf-w1 DATA_DIR=$D/owui-data-w1 ./trace_run.sh W1-openwebui-default 360 ./w_action.sh -- $OW serve --host 127.0.0.1 --port 8091
HF_HOME=$D/hf-w2 DATA_DIR=$D/owui-data-w2 OFFLINE_MODE=true ./trace_run.sh W2-openwebui-offline 300 ./w_action.sh -- $OW serve --host 127.0.0.1 --port 8091
echo ALL_W_DONE
