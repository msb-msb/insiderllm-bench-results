curl -s http://127.0.0.1:8090/completion -d '{"prompt":"Say hi in three words.","n_predict":16}' | head -c 300; echo
