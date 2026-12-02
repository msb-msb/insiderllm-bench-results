# RAG code sample: one real run on Tamanna (2026-12-02)

**What this is:** the standing-rule run (runnable code gets one real run before ship) for the `best-local-llms-rag`
rewrite. It's a functional check of the page's Python example: embed four chunks, retrieve the top 3 by cosine
similarity, and answer with a grounding system prompt. Two questions, one answerable from the chunks and one not.
It's not a retrieval-quality benchmark (four chunks, n = 1 per embedder).

## Setup

| Item | Value |
|---|---|
| Rig | Tamanna (RTX 3090 24 GB, driver 580.178.04). Idle before the run (7 MiB used, no compute processes); no other session's job on it. The sub-3B pre-reg session (insiderllm-ca) was told of the run |
| Ollama | v0.40.19, the user-space install from `tamanna-agent-example-2026-12-01` (`/mnt/models/agent-test-2026-12-01`), `OLLAMA_HOST=127.0.0.1:11434`, default settings otherwise. Started for this run, stopped after (GPU back to 7 MiB) |
| Python client | ollama-python 0.6.4, Python 3.13.16 (same venv as the agents run), scripts run with `python -I` |
| Chat model | `qwen3.5:9b`, model ID `56671c2ab938` (already on Tamanna; canonical copy `LLM_repo/ollama-qwen3.5-9b`) |
| Embedders | `embeddinggemma` (`embeddinggemma:latest`, ID `85462619ee721b466c5927d109d4cb765861907d5417b9109caebc4e614679f1`, 621 MB) and `embeddinggemma-2` (`embeddinggemma-2:latest`, ID `f4981a15b99858ad1f2e0729416e526be7b4f428291b40082b9e4f7b27b5f62f`, 1.3 GB), both pulled from the Ollama library on 2026-12-02 |
| Canonical copies | `LLM_repo/ollama-embeddinggemma/` and `LLM_repo/ollama-embeddinggemma-2/` on Miu (blobs + manifest); every blob re-hashed against its name after the copy, all OK (invariant (ae)) |
| Disk | Model blobs and run files under `/mnt/models`; Tamanna's `/` unchanged at 25 GB free |

## Files

- `rag_example.py`: the page's code, byte-identical to the draft.
- `rag_example_eg2.py`: the same with one line changed, `EMBED_MODEL = "embeddinggemma-2"` (the page tells readers
  they can swap it).
- `run1.txt` / `run2.txt`: output of each, with `ollama ps` afterwards.
- `rank_check.py` / `rank_check.txt`: record-only helper, not on the page. It prints the cosine ranking the page
  script computes, so the retrieval step can be seen.
- `serve.log`: Ollama's server log for the session (no key material; the identity key already existed from the
  agents run).

## Result

| | `embeddinggemma` (run1) | `embeddinggemma-2` (run2) |
|---|---|---|
| "When does the staging server get backed up?" | "The staging server gets backed up every night at 02:00." (correct) | same answer |
| "What is the Wi-Fi password for guests?" (not in the chunks) | "I don't have enough information in the provided documents to answer this." | same |
| Exit | 0 | 0 |
| Top chunk for Q1 (cosine) | chunk 2, the staging-server chunk (0.685; next 0.305) | chunk 2 (0.852; next 0.717) |
| Embedding dims | 768 | 768 |

- Both questions behaved as the page describes: the answerable one was answered from the retrieved chunk, and the
  unanswerable one got the exact refusal the system prompt asks for, rather than a made-up password.
- For Q2 both embedders ranked the router chunk (it mentions an admin password) first, so the model saw a
  password-related chunk and still declined. That's the grounding prompt doing its job, on one example.
- EmbeddingGemma 2's similarities sit higher and closer together (0.59–0.85) than EmbeddingGemma's (0.18–0.69). Only
  the ranking matters here; don't compare raw scores across models or set a fixed threshold from one model on
  another.

## Context observations (`ollama ps`, `serve.log`)

- `qwen3.5:9b` loaded at **16,384** context, as the script's `num_ctx` asks.
- With no `num_ctx` given, Ollama picks a default from total VRAM: the log reads `vram-based default context
  total_vram="23.6 GiB" default_num_ctx=32768`. Ollama's source (v0.40.19 `server/routes.go`) uses 4,096 below
  23 GiB, 32,768 from 23 GiB and 262,144 from 47 GiB, capped at the model's trained context. So a reader on an 8, 12
  or 16 GB card gets 4,096 unless they set it, which is why the page sets it.
- `embeddinggemma` loaded at 2,048 (its GGUF's trained context, matching Google's card).
- `embeddinggemma-2` loaded at **32,768**: its Ollama GGUF metadata advertises `context_length = 262144`, so the VRAM
  default applied. Google's model card says 8,192 tokens. The page tells readers to keep chunks under 8K for it and
  treats the card as authoritative.
