# Qwen4-35B-A3B: research note (public sources, 2026-12-04)

Everything below is vendor or third-party material, not a measurement. The facts read from files were fetched unauthenticated from Hugging Face
on 2026-12-04 09:06-09:10 PT. Copies of `config.json`, `generation_config.json`, the card `README.md` and `LICENSE` are in the session
scratchpad. They aren't committed, because they're third-party text and the URLs are below.

## Release and variants

- **Only one model is released:** `Qwen/Qwen4-35B-A3B` (https://huggingface.co/Qwen/Qwen4-35B-A3B), at repo commit `849378c8`. The HF API
  gives `createdAt` 2026-12-03T02:45:46Z. The repo is not gated. A Qwen4-27B is hinted at in an OpenVINO commit but is not released, so it
  doesn't get claimed anywhere.
- **Weights:** 33 BF16 safetensors shards (about 113 GB). Qwen's own `Qwen/Qwen4-35B-A3B-GGUF` returns HTTP 401 (gated, not read).
- **GGUF repos read:**
  - `ggml-org/Qwen4-35B-A3B-GGUF` @ `06c1bf24` has Q2_K, Q4_K(_M), Q8_0, each in 3 shards; mmproj Q8_0; and MTP heads in BF16, Q8_0 and
    Q4_0. Its Q4_K_M totals 32.90 GB.
  - `unsloth/Qwen4-35B-A3B-GGUF` @ `85a51187` has UD-IQ1_S through UD-Q8_K_XL, BF16, an `MTP/` folder and an `engram/` folder.

## Licence

`LICENSE` in the model repo is **Apache License 2.0, verbatim**. Diffed against apache.org's LICENSE-2.0.txt after normalising line endings
and trailing whitespace, the only change is that the appendix's copyright line is filled in as "Copyright 2026 Alibaba Cloud". The file's
sha256 is `bbedc3fd…1e57a`. The HF tag, the HF blog and Ollama all say Apache-2.0 too. There's no separate use policy or MAU clause.

## Architecture (config.json and the card), compared with Qwen 3.6-35B-A3B

- **Card wording:** "35B with 3B activated, plus 20B n-gram embedding and 2B MTP". The HF blog says "~35B main parameters and ~3.8B active"
  and "~20.5B Per-Layer N-gram Embedding (PLE) parameters (~56B total)".
- **The same MoE shape as Qwen 3.6-35B-A3B:**
  - 40 layers, hidden size 2048.
  - 256 experts, 8 routed plus 1 shared, expert intermediate 512.
  - A 3:1 hybrid: `full_attention_interval 4`, with Gated DeltaNet linear attention in three of every four layers.
- **New in Qwen 4:**
  1. **N-gram embedding (PLE):** a 10,000,000-row table of bigrams and trigrams, injected at layer 2 (`ple_layer_ids [2]`,
     `heads_per_ngram 8`, `ngram_size 3`). This is the 20B-parameter table. The card says it adds quality "without extra compute or
     accelerator memory overhead", meaning it's a lookup table that can stay off the GPU.
  2. **Qwen Sparse Attention** in the full-attention layers: an indexer (MQA, 4 query heads plus 1 shared key head, head dim 128) picks a
     budget of "512 blocks or 2048 tokens". There are 16 Q heads, 2 KV heads and head dim 256.
  3. **Gated residual:** 4 branches with bottleneck rank 256 (`hc_count 4`, `hc_lowrank 256`).
  4. **MTP:** one layer, "trained with multi-steps".
  5. **Context:** 1,048,576 tokens native (`max_position_embeddings`).
- **Vision encoder:** 27 layers, hidden size 1152 (image and video input).
- **Same architecture as Flash-Next:** the card says the architecture is the one introduced with Qwen3.8-Flash-Next. In llama.cpp it runs
  on the "Qwen4-Exp" graph, which is also Flash-Next's. Our Flash-Next records show the n-gram table (`per_layer_token_embd.weight`)
  lazily mmapped on the host by default (miu-flashnext-stock-2026-09-07).

## File sizes: "35B" understates memory

Unsloth UD-Q4_K_M has two shards:
- **Shard 1:** 23,664,328,800 B, the model proper.
- **Shard 2:** 11,520,258,240 B, the n-gram table at IQ4_NL. This is byte-identical (same sha256 `419b9385…`) across UD-IQ1_S to
  UD-Q4_K_XL. Q5 quants use a 15.36 GB Q5_1 table and Q6/Q8 a 21.76 GB Q8_0 table.
- **Total:** **35.18 GB**, against **22.13 GB** for Qwen 3.6-35B-A3B UD-Q4_K_M.
- **Other quoted sizes:** Unsloth's page says 35.2 GB download and "Weights with engram on disk 23.7 GB". Ollama lists `qwen4:35b-a3b`
  at 36-37 GB.

## Sampling and thinking (the model card)

- **Thinking mode:** temperature 1.0, top_p 0.95, top_k 20, min_p 0.0, presence_penalty 0.0, repetition_penalty 1.0.
  `generation_config.json`: temperature 1.0, top_k 20, top_p 0.95.
- **Non-thinking mode:** temperature 0.7, top_p 0.80, top_k 20, min_p 0.0, presence_penalty 1.5, repetition_penalty 1.0.
- **Thinking default:** on. `reasoning_effort="high"` is the default and `preserve_thinking` is enabled. The levels are xhigh, high, low
  and off, and `enable_thinking=False` is the same as `off`. Unsloth's non-thinking command uses `--reasoning off`.
- **The card's Jinja template is a compatibility copy** (`tokenizer-compat/chat_template.jinja`). The card warns that token IDs can differ
  from the reference tokenizer's.

## llama.cpp

- **Support landed in PR #33626**, "model: qwen4", merged 2026-12-03T18:18:57Z as `74e7f44` (tag b12969, released 19:27Z).
- **v1.1.1** (tag object `731c0117` → commit `1579b025`, released 2026-12-04T08:21Z, b12977 by commit count) is the first named release
  with it. Its notes list "Qwen4-35B-A3B: chat template, vocabulary and parser on the Qwen4-Exp graph (#33626)".
- **Unsloth's command:** `-ot per_layer_token_embd=CPU --load-mode mmap --lazy-mode on`. Their page says this reads "the engram from SSD
  on demand".
- **HF blog's MTP command:** `--spec-type draft-mtp --spec-draft-n-max 3`. It prints the verb as `llama serve`, which is the
  llama.app wrapper, not `llama-server`.

## Vendor claims (vendor-reported, unverified by us)

- **Qwen's chart** (card image `score.png`), Qwen4-35B-A3B / Qwen3.8-Flash-Next / Qwen3.8-27B / Inkling2 Mini:

  | Benchmark | Qwen4-35B-A3B | Qwen3.8-Flash-Next | Qwen3.8-27B | Inkling2 Mini |
  |---|---|---|---|---|
  | DeepSWE v1.1 | 61.8 | 58.7 | 42.2 | 48.2 |
  | Terminal Bench 4.1 | 21.2 | 24.2 | 5.6 | 5.6 |
  | FrontierCode-AA 2.0 | 16.1 | 27.1 | 14.9 | 15.1 |
  | NL2Repo | 51.7 | 48.1 | 42.3 | 41.8 |
  | Work360 | 42.9 | 43.7 | 37.1 | 30.4 |
  | APEX Agents v1.1 | 59.0 | 61.0 | 47.5 | 50.9 |
  | AA-Briefcase (Elo) | 1486 | 1567 | 1391 | 1263 |
  | AutomationBench-AA | 57.9 | 55.9 | 48.2 | 41.8 |
  | HealthBench Professional | 47.4 | 34.8 | 29.8 | 45.7 |
  | GPQA | 86.9 | 91.7 | 89.2 | 86.9 |
  | Chartography | 27.8 | 24.6 | 27.8 | 22.1 |
  | VideoIndex | 52.9 | 51.4 | 51.9 | 44.0 |

  Qwen 3.6-35B-A3B is not on the chart.
- **HF blog:** MTP gave "generation speed increased 22% on an Apple Silicon M5 with the Q4 quant", with 3 draft tokens.
- **Unsloth:**
  - MTP gives "1.3x faster decoding", and an RTX 5090 runs at 224.0 tok/s with MTP against 174.9 without.
  - On 24 GB cards, decode is "131-138" with `--moe-cache-mib` against 69-72 without. That flag isn't in llama.cpp's own docs
    (UNVERIFIED).
  - "Start with UD-IQ4_XS on 24GB devices".
  - Small quants (IQ1/IQ2) "sometimes loop", and Unsloth's fix is min_p 0.01 with presence 1.5.

## Sources

- https://huggingface.co/Qwen/Qwen4-35B-A3B (card, `config.json`, `generation_config.json`, `LICENSE`)
- https://huggingface.co/api/models/unsloth/Qwen4-35B-A3B-GGUF?blobs=true and the ggml-org equivalent (sizes, LFS sha256)
- https://huggingface.co/blog/qwen4
- https://unsloth.ai/docs/models/qwen4
- https://ollama.com/library/qwen4
- https://github.com/ggml-org/llama.cpp/releases/tag/v1.1.1, /releases/tag/b12969 and PR #33626
