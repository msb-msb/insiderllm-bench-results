# Command check for the best-models-under-3b-parameters rewrite (2026-12-04, Miu)

One real run of every runnable command on the page (`docs/drafts/best-models-under-3b-parameters.md`). This is a
does-it-work check, not a benchmark: Mark's desktop was in use on Miu's GTX 1650 during it (browser open, ~380-550 MiB
of VRAM taken by the desktop), so no speed figure from these runs is quoted on the page. The page's speed, RAM and VRAM
figures all come from `../sub-3b-speed-2026-12/`.

Stack: llama.cpp `94be107a` (`~/bench/sub3b/llama.cpp`, CUDA 12.8, sm_75, the build the speed run used); Ollama 0.30.0
(Miu's installed version; current upstream is newer). Hugging Face downloads unauthenticated (`env -u HF_TOKEN`).

| # | Command (as on the page) | Ran | Result | Files |
|---|---|---|---|---|
| 1 | `llama-server -hf bartowski/Qwen_Qwen3.5-2B-GGUF:Q4_K_M -c 4096 --jinja` (first try, without `--reasoning-budget 0`) | 09:03 PT | Downloaded the GGUF (sha256 `57a10858…`, same as the speed run's pinned file) and the mmproj (`91ea8649…`, 671 MB), loaded with vision, served on the port. Replies began with a "Thinking Process" block (`reasoning_content`) and used the whole 200-token budget thinking. | `hf-run.log`, `hf-reply.json` |
| 2 | `llama-server -hf bartowski/Qwen_Qwen3.5-2B-GGUF:Q4_K_M -c 4096 --jinja --reasoning-budget 0` (the page's command) | 09:16 PT | Loaded from cache; reply had empty `reasoning_content` and a direct answer. | `hf-run2.log`, `hf-reply2.json` |
| 3 | The page's curl with a system message, against `llama-server -m mistralai_Ministral-3-3B-Instruct-2512-Q4_K_M.gguf -c 4096 --jinja` on port 8080 | 09:4x PT | Fresh server: no system message → `prompt_n` 548; the page's command byte-exact → `prompt_n` 24, `finish_reason` stop. `apply-template` shows the injected default (opens "You are Ministral-3-3B-Instruct-2512 … You power an AI assistant called Le Chat.") with "The current date is {today}." unfilled. | `ministral-curl.txt`, `ministral-server.log` |
| 4 | `ollama run qwen3.5:2b` (plain; dropped from the page) | 09:17-09:37 PT | Pulled the tag (2.7 GB listed), thought by default: 3,554 eval tokens for the one-line question, then three paragraphs. | `ollama-run.txt` |
| 5 | `ollama run qwen3.5:2b --think=false` (the page's command) | 09:37 PT | No thinking; 254 eval tokens. `ollama ps` showed the loaded model at 3.4 GB, split 69% CPU / 31% GPU on the shared 1650 (desktop and browser on the card). | `ollama-run-nothink.txt` |
| 6 | `ollama run qwen3.5:2b` and `ollama run qwen3.5:2b --think=false`, re-run on current Ollama (Mark, 2026-12-04) | 10:55-10:56 PT, Tamanna | Ollama **0.40.21** (latest release, published 2026-12-04 03:20Z), fresh user-space install from GitHub's `ollama-linux-amd64.tar.zst` (sha256 `cd138f8e…` = release `sha256sum.txt`) in its own folder, `OLLAMA_HOST=127.0.0.1:11435`, own model store. Default: "Thinking..." then answer, 2,950 eval tokens, 58.2 s total. `--think=false`: no thinking, 280 eval tokens, 1.3 s. `ollama ps`: 2.8 GB, 100% GPU, context 32768. Behaviour matches 0.30.0; the page quotes 0.40.21. Afterwards: server stopped by PID, folder and model deleted, GPU back to 7 MiB. | `tamanna-ollama-0.40.21-*.txt` |

Note on #3: an earlier informal test on the same server gave `prompt_n` 20 for the system-message request; that server
had just served the no-system request, so part of the prompt came from its cache. The figure on the page (24) is the
fresh-server count.

Removed from Miu 2026-12-04 (Mark's OK, after checking no other tag or file referenced them): the Hugging Face cache copy of the Qwen 3.5 2B GGUF + mmproj (`~/.cache/huggingface/hub/models--bartowski--Qwen_Qwen3.5-2B-GGUF`,
about 2.1 GB) and Ollama's `qwen3.5:2b` (2.7 GB). Neither was a canonical copy.
