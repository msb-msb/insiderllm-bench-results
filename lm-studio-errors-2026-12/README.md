# LM Studio error reproduction on uncho (headless), 2026-12-07

Run on Mark's go (2026-12-07), following `docs/candidates/lm-studio-error-repro-plan-2026-12.md`. Machine: **uncho**
(i7-6700T 4C/8T, 7.6 GiB RAM, 4 GB swap, CPU only, Ubuntu 24.04.5, glibc 2.39). Session 23:06–23:21 UTC (15:06–15:21
PT). uncho's clock is NTP-synced. Every capture is in `cap/` (ANSI stripped, timestamp, command, rc). Engine log lines are
in `server-log-excerpt.txt`, and the installer output in `install.log`.

## Install and versions (pinned)

- **Installer:** `https://lmstudio.ai/install.sh`, **read in full before running**.
  - Script sha256: `f246c6bba95bff7e916efdbfcf99c39742d5b6110b6b92ea9dca9c04af0abf3d` (18,485 bytes).
  - What it does: downloads `llmster.lmstudio.ai/download/0.1.4-1-linux-x64.full.tar.gz` and verifies its sha512
    (`854837c9…ab7c`, full value in `install.log`). It then runs `llmster bootstrap` into `~/.lmstudio`. Its PATH step
    (`lms bootstrap -y`, which edits shell profiles) was **skipped with `--no-modify-path`**.
  - No sudo anywhere. It requires `libatomic` (present on uncho).
  - Side effects: `~/.lmstudio/` (3.9 GB with three engines) and `~/.lmstudio-home-pointer`. `.bashrc`/`.profile`
    were byte-identical before and after. No user units, no autostart entry, no crontab.
- **llmster (headless LM Studio daemon) v0.1.4+1**, lms CLI commit `f2451dc`. The internal migrations run go up to
  `v0_4_17_b2`, so it matches desktop-app 0.4.17-era settings, but **no desktop app version is printed**.
- **llama.cpp runtime `llama.cpp-linux-x86_64-avx2@2.86.0`** (selected). The "full" bundle also installs
  `…nvidia-cuda-avx2@2.86.0` and `…vulkan-avx2@2.86.0`.
  - `developer.autoUpdateExtensionPacks` is false by default, so it stayed on 2.86.0 although 2.86.1 was listed as
    available (`cap/a6-runtime-get-list.txt`).
- **Models:** hard links (`lms import -L`) of the sub3b copies on uncho (Qwen3.5-0.8B/2B, Llama-3.2-3B-Instruct,
  gemma-4-E2B-it, all Q4_K_M), so 0 bytes copied. The links were removed at teardown and the originals are back to link count 1.

## Results

Surfaces: **CLI** = `lms load` / `lms chat`. **API** = the OpenAI-compatible `/v1/chat/completions` unless named
otherwise. The desktop GUI was not available (headless), so **none of these is the GUI's wording**. See "GUI gap".

### (a) "No LM Runtime found for model format 'gguf'!": REPRODUCED

- **Trigger:** no GGUF engine installed. All three engine dirs were moved out of `~/.lmstudio/extensions/backends/`, then the daemon was restarted.
  `lms runtime ls` then prints `No runtimes found.`
- **CLI** (`lms load qwen_qwen3.5-0.8b`): `Error: No LM Runtime found for model format 'gguf'!`
- **API** (JIT load via `/v1/chat/completions`):
  `{"error":{"message":"Failed to load model \"qwen_qwen3.5-0.8b\". Error: No LM Runtime found for model format 'gguf'!","type":"invalid_request_error","param":"model","code":null}}`
- **Fix that cleared it:** put the CPU engine back (here a move-back, equivalent to `lms runtime get llama.cpp`). It shows in
  `lms runtime ls` as `llama.cpp-linux-x86_64-avx2@2.86.0 ✓ GGUF`, and the same load succeeds. On a real install, `lms runtime get
  llama.cpp` (or the GUI's runtime page) downloads it, and `lms runtime select <engine>` picks it if several are installed.
- **What it is not:** selecting a GPU engine on a machine without that GPU stack does **not** give this message. It gives:
  - `Error: Engine protocol runtime llama-server for <id> exited before becoming healthy. exitCode=127, signal=null`
    (CLI), from both the Vulkan and the CUDA engine.
  - The log explains it: `llama-server: error while loading shared libraries: libvulkan.so.1: cannot open shared object
    file` (Vulkan) and `…libcudart.so.11.0…` (CUDA).
  - Fix: `lms runtime select llama.cpp-linux-x86_64-avx2@2.86.0`, the CPU engine.

  This is a third error people meet, and it's not in our query data.

### (b) Context length too small: the condition REPRODUCED, the LM Studio wording NOT (headless)

- **Trigger:** `lms load qwen_qwen3.5-0.8b -c 2048`, then a 2,227-word prompt (2,711 tokens by the server's count).
- **Every headless surface returns llama-server's message, not LM Studio's:**
  - **API** `/v1/chat/completions` and `/api/v0/chat/completions`:
    `Engine protocol predict request returned 400: {"error":{"code":400,"message":"request (2711 tokens) exceeds the available context size (2048 tokens), try increasing it","type":"exceed_context_size_error","n_prompt_tokens":2711,"n_ctx":2048}}`
  - **API** `/api/v1/chat` (native): the same inner message, wrapped as `"type":"internal_error"`.
  - **CLI** `lms chat -p`: `Error: Error during chat: [Error: Engine protocol predict request returned 400: {…"request (2734 tokens) exceeds the available context size (2048 tokens), try increasing it"…}]`
    (2,734 tokens, because the chat path adds its own template tokens).
- **The GUI string isn't in the headless bundle.** "too small for this request" and "Reduce load on your machine" appear in
  no file under `~/.lmstudio` (llmster or the engines). So that wording (both the long "Try one of the following" form and
  the "Increase the context length of the model, then re-load and try again." variant) lives in the desktop app only.
  That's what the GUI capture below is for.
- **Fix that cleared it:** `lms unload --all && lms load qwen_qwen3.5-0.8b -c 4096`. The same request completes (2,711 prompt
  tokens, finish `length` at the 64-token cap I set).

### (c) "Failed to initialize the context: failed to allocate buffer for kv cache": REPRODUCED (guardrails off)

- **Arithmetic from the GGUF header:** Llama-3.2-3B has 28 layers, 8 KV heads and head_dim 128, so the f16 KV cache is 112 KiB per
  token, **14.0 GiB at 131,072**, plus 1.88 GiB of weights. RAM is 7.6 GiB and swap 4 GiB.
- **First, LM Studio's guardrails refuse** (`lms load llama-3.2-3b-instruct -c 131072`), and `--estimate-only` agrees:
  `Error: Model loading was stopped due to insufficient system resources. Under the current settings, this model requires approximately 11.34 GB of memory, and continuing to load it would likely overload your system and cause it to freeze. If you think this is incorrect, you can adjust the model loading guardrails in settings.`
  - **The estimate is 11.34 GB against a real 15.9 GiB.** The engine then tried to allocate exactly 15,032,385,536 bytes
    for KV alone.
- **Turning the guardrails off headless:**
  - **What works:** setting `localModels.modelLoadingGuardrails.mode` to `"off"` in
    **`~/.lmstudio/.internal/settings.json`**, with the daemon restarted. The stock value there is `"relaxed"`.
  - **What doesn't:** the same keys in the top-level `~/.lmstudio/settings.json` (where mode reads `"high"`), whether
    `mode:"off"`, `mode:"custom"` with a 64 GiB threshold, or `alwaysAllowLoadAnyway:true`.
- **With guardrails off, CLI:**

      Error: Failed to load model.
         (X) CAUSE
      Failed to initialize the context: failed to allocate buffer for kv cache

  **API** (`/api/v1/models/load`, `context_length` 131072): HTTP 500,
  `{"error":{"type":"model_load_failed","message":"Failed to load LLM 'llama-3.2-3b-instruct': Error: Failed to load model."}}`.
  The cause is dropped from the API response.
- **Engine log:**
  - `ggml_backend_cpu_buffer_type_alloc_buffer: failed to allocate buffer of size 15032385536`
  - `llama_init_from_model: failed to initialize the context: failed to allocate buffer for kv cache`
  - (`common_fit_params: … was unable to fit model into system memory by reducing context, abort` also shows, but it appears on the successful 32K load too, so it isn't diagnostic.)
- **Swap:** the failed allocation was clean, with swap unchanged at 512 kB. A 1 s watchdog with a 1 GiB swap kill line never fired.
- **Fix that cleared it:** a smaller context. `lms load llama-3.2-3b-instruct -c 32768` (3.5 GiB KV) loads, with an mlock warning:
  `failed to mlock 1688334336-byte buffer … Cannot allocate memory`. Swap peaked at 338 MiB.
  - This build's `lms load` has **no flags for flash attention or KV cache quantization**, so a smaller context is the only fix
    the CLI offers here.
  - Re-enabling the guardrails puts back the refusal message, so a user who sees the KV error has had the guardrails turned off.

### (d) "Error: tool call aborted": NOT REPRODUCED. No page may claim a cause.

Tried with Llama-3.2-3B and Qwen3.5-0.8B, one `get_weather` tool, `/v1/chat/completions`:
1. **`max_tokens` 1/4/8/16 cutting the call short:** `finish_reason: "length"`, empty `tool_calls`, no error (`cap/d1-*`).
2. **Client abort mid-tool-call stream** (curl `-m 2.5` / `3.5`, 8 and 14 of 21 chunks received): the server logs
   `Client disconnected. Stopping generation… (If the model is busy processing the prompt, it will finish first.)` and
   `stop: cancel task`, with no "tool call aborted" (`cap/d2-*`).
3. **Weak tool-caller (Qwen3.5-0.8B), 3 runs:** clean, valid tool calls every time (`cap/d3-*`).

**Lead, not a finding:** the only "abort" tool code in the bundle is the LM Studio SDK's **plugin tool-provider protocol**:
the server sends `abortToolCall` to a tools plugin, and the plugin answers `toolCallAborted`
(`extensions/plugins/lmstudio/*/node_modules/@lmstudio/sdk`, v2.1.0). So the message most likely comes from aborting
a **plugin/MCP tool call in the app's chat** (Stop pressed or a timeout while a tool runs). The OpenAI-style `tools` path
never got there. That couldn't be tested headless: `/api/v1/chat` with `integrations:["lmstudio/js-code-sandbox"]`
returns `Permission denied to use plugin 'lmstudio/js-code-sandbox'. Ensure that the server configuration allows
plugin usage…`, and no headless switch for that was found. It's in the GUI plan.

### (e) "image input is not supported … mmproj": NOT REPRODUCED. LM Studio blocks earlier.

- gemma-4-E2B-it Q4_K_M without its mmproj (no mmproj on uncho, none downloaded), 32×32 PNG via the API:
  `{"error":{"message":"The provided messages contain images, but google_gemma-4-e2b-it does not support image inputs.","type":"invalid_request_error","param":"messages","code":"invalid_value"}}`
- So LM Studio refuses before the engine sees the image. The Bing string is llama-server's own message, which probably
  appears when a model **is** flagged as vision-capable but the projector fails or is missing, or in frontends that
  talk to llama-server directly. Unverified.

## The GUI gap

The two highest-volume strings (context-length, 913 citations; and very likely "tool call aborted") are desktop-app
wording and can't come out of the headless daemon. Plan for a capture on Miu's desktop:
`docs/candidates/lm-studio-error-repro-plan-2026-12.md`, section "GUI capture on Miu (plan only)".

## Teardown (2026-12-07 23:18–23:21 UTC)

- `lms unload --all` → `lms server stop` → `lms daemon down`. No llmster, llama-server or lmstudio processes left.
- `.internal/settings.json` and `settings.json` restored byte-identical to their post-install state, so the guardrails are back to
  stock (`relaxed` / `high`). The engine dirs are back in place, with the CPU engine selected.
- No autostart: no new user units (diff empty), no `~/.config/autostart`, no crontab,
  `http-server-config.json` `autoStartOnLaunch:false`, profiles unchanged.
- Hard links removed (`~/.lmstudio/models/repro`). The sub3b originals are at link count 1.
- **CC#2's staged models re-verified unchanged:** `sha256sum -c SHA256SUMS.staged` in `~/bench/qwen4-lowend`: 3 of 3 OK, rc 0
  (`cap/t5-cc2-sha256.txt`). `~/bench/qwen4-lowend` was never written to. `Qwen4-35B-A3B-UD-IQ1_S-00002-of-00002.gguf` has no line
  of its own because it's a symlink to the shared n-gram shard `…UD-Q4_K_M-00002-of-00002.gguf` (listed, `419b9385…`). That's intentional (CC#2, c6decf67).
- **Swap: 88 MiB used** after teardown (from the 32K fix load). That's not 0, and CC#2's gate is 0 B at each arm start. Mark's sudo
  line (MemAvailable 7.2 GiB, so it's safe): `ssh -t uncho 'sudo swapoff -a && sudo swapon -a && swapon --show'`.
- **State for CC#2's G3 record:** "LM Studio installed, stopped" (llmster 0.1.4+1 / runtime 2.86.0 in `~/.lmstudio`, 3.9 GB;
  no daemon, no autostart, no models linked). Disk `/` now 27 GB free (31 GB before the install).
