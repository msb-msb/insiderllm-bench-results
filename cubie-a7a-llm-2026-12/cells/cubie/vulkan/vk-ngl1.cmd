GGML_VK_VISIBLE_DEVICES=0 timeout 600 llama.cpp-7b923e60/build-vk/bin/llama-bench -m models/Qwen_Qwen3.5-0.8B-Q4_K_M.gguf -ngl 1 -t 8 -p 512 -n 128 -r 3
