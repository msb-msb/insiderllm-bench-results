# Does Qwen 3.5 9B think when no thinking setting is given?

Yes, in both llama.cpp and Ollama. Run on Rushuna (RTX 3060 12GB) on 2026-12-27. A check of behaviour, not a speed test.

| Prompt | llama.cpp, nothing set | llama.cpp, thinking off | Ollama, nothing set | Ollama, thinking off |
|---|---|---|---|---|
| What time zone is Tokyo in? | thinks, 279 tokens | no thinking, 147 | thinks, 380 | no thinking, 120 |
| One sentence on how a refrigerator works | thinks, 2,880 | no thinking, 38 | thinks, 1,400 | no thinking, 39 |
| $40 after a 20% discount, original price? | thinks, 1,486 | no thinking, 356 | thinks, 1,200 | no thinking, 331 |

One run each at each engine's default sampling, so the token counts move between runs. Whether it thinks is the result here.

- **Typing `/no_think` in the message doesn't turn it off.** It still thought: 878 tokens in llama.cpp, 553 in Ollama.
- **Plain `ollama run qwen3.5:9b "..."` thinks too** (`ollama-cli-default.txt`).
- **Turning it off for the whole llama-server:** `--reasoning off` works (`llamacpp-reasoning-off.json`). The older `--chat-template-kwargs '{"enable_thinking":false}'` also works (`llamacpp-server-flag-off.json`), but the server logs that it is deprecated.

## Why

The chat template decides. With nothing set, the prompt it builds ends in an open `<think>` tag, the same as when thinking is switched on. With `enable_thinking` false it ends in an empty, closed pair. The rendered prompts are at the top of `llamacpp.txt`.

The template inside the file we ran is byte-identical to the one Qwen publishes for the 9B (7,756 bytes, sha256 `a4aee8afcf2e…`). Qwen publishes that same template for the 4B, 27B and 35B-A3B. The 0.8B and 2B have a different one (`273d8e0e683b…`) that leaves thinking off unless asked. We read those templates but ran only the 9B here. The engines don't follow that on the 2B: in our runs on 2026-12-04, both llama.cpp and Ollama 0.40.21 had it thinking by default (`under-3b-article-commands-2026-12-04`).

## Setup

- llama.cpp commit `7b923e60`, `-c 8192 -ngl 99`, `Qwen3.5-9B-Q4_K_M.gguf`, sha256 `cd76ec205963…`
- Ollama v0.40.26, tag `qwen3.5:9b`, ID `56671c2ab938`, context 8,192, on a private server with its own model folder
- `think_check.py` sends the requests. `llamacpp.jsonl` and `ollama.jsonl` hold every request and full reply.
