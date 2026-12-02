# LM Studio vision setup: one real run on Tamanna (2026-12-02)

**What this is:** the standing-rule run (setup steps and runnable code get one real run before ship) for the
`qwen25-vl-lm-studio-vision-setup` rewrite. It checks the command-line setup route and the page's Python API example
with a Qwen vision model in LM Studio's headless daemon. It's a functional check, not a vision-quality benchmark (one
generated image, n = 2 for the page script). **The desktop app's GUI was not exercised** (Tamanna has no display); the
page labels its in-app steps as taken from LM Studio's docs.

## Setup

| Item | Value |
|---|---|
| Rig | Tamanna (RTX 3090 24 GB, driver 580.178.04). GPU idle before (7 MiB). The sub-3B session (insiderllm-ca) was asked first; its concurrent job used only Tamanna's network (a GGUF pull), so the two downloads shared bandwidth |
| LM Studio | llmster v0.1.2+1 (headless daemon) from `https://lmstudio.ai/install.sh` (script sha256 `507ba9ae…68b7`, read in full before running; it checks the tarball against a published SHA-512). `lms` CLI commit `138dcff`. Engine selected: `llama.cpp-linux-x86_64-nvidia-cuda12-avx2@2.84.0`. Desktop app current version per lmstudio.ai: 0.4.29 |
| Install location | Run with `HOME=/mnt/models/lmstudio-2026-12-02/home` and `--no-modify-path`, so `~/.lmstudio` and the home pointer landed under `/mnt/models`. The real `~/.lmstudio`, `~/.lmstudio-home-pointer` and `~/.cache/lm-studio` do not exist after the run. **One deviation:** the installer downloads its ~1.4 GB tarball to a `mktemp -d` folder in `/tmp` (on `/`) and deletes it after install; `TMPDIR` wasn't set. The folder was gone afterwards and `/` stayed at 25 GB free throughout |
| Model | `qwen/qwen3.5-9b@q4_k_m` via `lms get`, resolved to `lmstudio-community/Qwen3.5-9B-GGUF`: `Qwen3.5-9B-Q4_K_M.gguf` (5,627,044,256 bytes, sha256 `cd76ec205963b3b33350093e6904d9de16c4e666fd104e1f632d25c7f15f2a13`) and `mmproj-Qwen3.5-9B-BF16.gguf` (921,704,480 bytes, sha256 `330d17547bfdbcd0e7a0cb3f4b06b4ceeac0aaa1e449122d9d66ef957aeb74b3`). Both match Hugging Face's LFS hashes |
| Canonical copy | `LLM_repo/lmstudio-community-Qwen3.5-9B-GGUF/` on Miu, re-hashed after copy, both match (invariant (ae)) |
| Python | 3.12.15 venv (uv, cache and interpreter under `/mnt/models`), `openai` 3.62.2 |
| Test image | `receipt.png`, 640×420, drawn by `make_image.py` (sha256 `0c7a05dc…76f9dc`): four lines of a hardware receipt, three items ($7.49, $11.80, $4.25) and a total of $23.54 |

## Results

**1. Download (`get-qwen35-9b.log`).** `lms get qwen/qwen3.5-9b@q4_k_m --gguf -y` resolved one plan, "Qwen3.5 9B Q4_K_M
[GGUF] - 6.55 GB", and wrote **both** the model GGUF and the mmproj into the same folder. No separate mmproj step. (The
`lms get` process returned before the 5.6 GB file finished; the daemon kept downloading and completed it at 11:56. The
slow transfer, ~0.5 MB/s, was shared bandwidth.)

**2. CLI (`cli.log`).**
- `lms ls --json` reports `"vision": true` for `qwen/qwen3.5-9b`. (Plain `lms ls` has no vision column.) LM Studio also
  ships a bundled `text-embedding-nomic-embed-text-v1.5` (84 MB).
- `lms load qwen/qwen3.5-9b --estimate-only`: 6.10 GiB (confidence LOW); with `--context-length 16384`: 7.57 GiB.
- `lms load qwen/qwen3.5-9b --gpu max --context-length 16384`: loaded in 2.37 s, reported 6.10 GiB; `nvidia-smi`
  showed 7,090 MiB used. `lms ps`: context 16384, parallel 4.

**3. Server and API.** `lms server start` → port 1234. `GET /api/v1/models` returned
`capabilities: {'vision': True, 'trained_for_tool_use': True, 'reasoning': {'allowed_options': ['off','on'], 'default': 'on'}}`.
- `vision_api.py` (the page's code, byte-identical): both runs (`api_run1.txt`, `api_run2.txt`) listed all three items
  with the right prices and "TOTAL: $23.54". Exit 0, about 2 s per run.
- Raw OpenAI-endpoint response (`oai_raw.json`, same request via curl): the answer is in `message.content`; the
  model's thinking comes separately in `message.reasoning_content` (on by default). Usage: 286 prompt tokens (the
  image is most of it), 325 completion tokens of which 236 reasoning.
- LM Studio's native REST `POST /api/v1/chat` with an `{"type":"image","data_url":…}` input (`rest_run.json`): answered
  "the total is $23.54" with the item breakdown; returned a separate `reasoning` output item. Stats: 280 input tokens,
  333 output (245 reasoning), 120.9 tok/s, time to first token 0.156 s (one request; not a benchmark).

**4. Missing mmproj (`no_mmproj.txt`).** With the mmproj moved out of the model folder (renamed elsewhere, not deleted):
- `lms ls --json` showed `vision= False`;
- the model loaded normally as text-only (1.99 s, 5.24 GiB, against 6.10 GiB with the projector);
- the page's API script got **HTTP 400: "The provided messages contain images, but qwen/qwen3.5-9b does not support
  image inputs."**
After moving the file back, `vision= True` returned and its sha256 still matched.

So: loading gives no warning when the mmproj is missing, but the API refuses image requests with a clear 400.

## After the run

Server stopped, daemon shut down (`lms daemon down`), GPU back to 7 MiB. `/mnt/models/lmstudio-2026-12-02` (9.4 GB:
llmster, the model, the venv) left in place.
