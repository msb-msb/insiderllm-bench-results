curl -s http://127.0.0.1:11434/api/generate -d '{"model":"qwen3.5:9b","prompt":"Say hi in three words.","stream":false,"think":false,"options":{"num_predict":20}}' | head -c 400; echo
