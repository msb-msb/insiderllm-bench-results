# What local AI tools contact on their own: Ollama, llama.cpp, Open WebUI (Tamanna, 2026-12-01)

**What this is:** a functional network trace for the `local-ai-privacy-guide` rewrite, under the 2026-12-01 standing
rule that runnable commands on a page get a real run before ship. It records which outside hosts each tool contacted,
with and without its offline switch. One run per scenario. It is not a security audit: it sees connections, not the
content inside TLS.

## Method

- **Rig:** Tamanna (RTX 3090, Ubuntu 26.04.1, kernel 7.0.0-44). Idle before the run; CC#3's image-gen work was on
  Rushuna. All files under `/mnt/models` (root disk is 95% full).
- **Capture:** each program ran under `strace -f -tt -s 400 -e trace=connect,sendto,sendmmsg,write` (no sudo; ptrace of
  own children). `traces/trace_run.sh` starts the program, fires one action after 20 s (a local request, a pull, or an
  Open WebUI sign-up + version-check call), and stops it after the stated window. `traces/parse_strace.py` lists DNS
  names from DNS query packets and every non-loopback `connect()`.
- **Reading the connect list:** `connect()` to port `0` (Python) or UDP port `53` on a non-resolver address (Go) is
  the resolver's address-sorting probe (RFC 6724: a UDP connect that sends nothing). Those entries are listed in
  `summary.txt` but are not traffic. Port 443 entries are real TLS connections.
- **Limits:** a capture sees what a program does while it runs. Timers longer than the window aren't seen. Ollama's
  server refreshes model recommendations every 4 hours (source, `server/model_recommendations.go`), so a 150 s window
  shows only the startup fetch. DNS names for some download hosts weren't captured (Hugging Face's Xet client); their
  addresses are AWS us-east-1/us-west-2 and appear in the same seconds as the `huggingface.co` / `*.hf.co` lookups.

## Versions

| Tool | Version | Source |
|---|---|---|
| Ollama | 0.40.19 | official `ollama-linux-amd64.tar.zst`, sha256 `8eb99f9d…2070f` checked; run as `ollama serve` (the Linux server, not the macOS/Windows desktop app) |
| llama.cpp | b12909 (1.1.0-dev, commit 04586184c), CPU build | official `llama-b12909-bin-ubuntu-x64.tar.gz`, sha256 `ccccd274…457d` checked |
| Open WebUI | 0.13.5 | `pip` (uv) into a fresh venv, Python 3.12, fresh `DATA_DIR` per run |
| Models | `qwen3.5:9b` (blob `02d45dc1…278d`, see `tamanna-agent-example-2026-12-01`); `qwen3.5:0.8b` (pulled in O3); `bartowski/Qwen_Qwen3.5-0.8B-GGUF` Q4_K_M via `-hf`, sha256 `fb044e93939a70469c905781334f5de1e6c8b608ced6cbc8c9249bd4127d9526`, identical to `LLM_repo/qwen3.5-0.8b-gguf/` | |

## Results

| # | Scenario | Window | Outside hosts contacted |
|---|---|---|---|
| O1 | `ollama serve`, defaults; one local generate request at 20 s | 150 s | **ollama.com** (34.36.133.15:443) **in the first second after start**, before any request. Nothing during the local generate |
| O2 | `OLLAMA_NO_CLOUD=1 ollama serve`; same request | 150 s | **none**. Log: `Ollama cloud disabled: true` |
| O4 | `ollama serve` with `HOME` pointed at a scratch dir holding `.ollama/server.json` = `{ "disable_ollama_cloud": true }` (no env var); same request | 90 s | **none**. Log: `Ollama cloud disabled: true` |
| O3 | `OLLAMA_NO_CLOUD=1 ollama serve`; `ollama pull qwen3.5:0.8b` | pull + 200 s | **registry.ollama.ai** (Cloudflare), then **`<id>.r2.cloudflarestorage.com`** (the blob download). No ollama.com |
| L2 | `llama-server -hf bartowski/Qwen_Qwen3.5-0.8B-GGUF:Q4_K_M`, first run (downloads) | 200 s | **huggingface.co** (CloudFront) and **us.aws.cdn.hf.co** |
| L3 | same command, model already in `LLAMA_CACHE` | 90 s | **huggingface.co** again, at start. A cached `-hf` model still checks in on every launch |
| L4 | same command with `--offline` | 90 s | **none**; served the cached model |
| L1 | `llama-server -m <local .gguf>` | 90 s | **none** |
| W1 | `open-webui serve`, defaults (fresh data dir); sign-up + `/api/version/updates` | 360 s | **huggingface.co, cas-server.xethub.hf.co, us.aws.cdn.hf.co** plus Xet storage hosts on AWS, for ~3 min from start: it downloads its default embedding model `sentence-transformers/all-MiniLM-L6-v2` (889 MB on disk). Then **api.github.com** when the version check ran. Ready after ~212 s |
| W2 | same with `OFFLINE_MODE=true` (fresh data dir and HF cache) | 300 s | **none**. Ready after ~22 s. Version check answered locally (`latest` = current). Log: `Error loading SentenceTransformer: Cannot find an appropriate cached snapshot`, so document search (RAG) has no embedding model until one is supplied; and `Offline mode enabled, skipping installation of requirements` (plugin pip installs) |

**Reader check (`traces/reader-check/`):** the page's own two-line `strace -e trace=connect` command and grep, run exactly as printed against a stock `ollama serve` for 15 s: it printed one address, `34.36.133.15`, which `getent ahosts ollama.com` maps to ollama.com.

Full per-run lists: `summary.txt`. Raw captures: `traces/*.strace.xz`, program output `traces/*.out`, actions
`traces/*.action`.

## What the source says about things a trace window can't show

Read from the source at the commits checked 2026-12-01 (ollama `834f7f2`, open-webui `926f826`, llama.cpp `94be107`):

- **Ollama server (all platforms):** fetches `https://ollama.com/api/experimental/model-recommendations` at start and
  every 4 h, and a cloud model list (`model_show_cache.go`, `/api/tags` on ollama.com); both skip when cloud is
  disabled (`envconfig.NoCloud()`, set by `OLLAMA_NO_CLOUD=1` or `"disable_ollama_cloud": true` in
  `~/.ollama/server.json`). On first start it generates an identity key `~/.ollama/id_ed25519` (seen in
  `tamanna-agent-example-2026-12-01`); the FAQ says the key is used to push models, pull private models and use cloud
  models.
- **Ollama desktop app (macOS/Windows):** `app/updater/updater.go` checks `https://ollama.com/api/update` 3 s after
  launch and hourly, sending OS, arch, version and a timestamp, signed with the identity key; on macOS a device ID is
  added if present. The check runs whether or not auto-update is on ("Always check for updates"); the setting only
  controls the download. Not traced here (no desktop app on Linux).
- **Ollama pulls:** model names resolve to `registry.ollama.ai` (`server/model_resolver.go`). Blocking that host in
  `/etc/hosts` breaks `ollama pull` and does nothing about the ollama.com calls above.
- **Open WebUI:** `ENABLE_VERSION_UPDATE_CHECK` defaults true; the check (api.github.com) is made when a signed-in
  user's browser loads the app (`src/routes/(app)/+layout.svelte`). `OFFLINE_MODE=true` turns it off, sets
  `HF_HUB_OFFLINE=1`, and disables embedding/reranking model auto-update. `ENABLE_OTEL` defaults false.
  `ENABLE_COMMUNITY_SHARING` defaults true (a share-to-community button; nothing is sent unless used). The Docker image
  sets `SCARF_NO_ANALYTICS=true DO_NOT_TRACK=true ANONYMIZED_TELEMETRY=false`; a pip install doesn't, and none of
  those produced a connection in W1/W2.
- **llama.cpp:** network code is the downloader (`-hf`, `-dr` Docker registry, `MODEL_ENDPOINT`/`HF_ENDPOINT`).
  `--offline` (env `LLAMA_ARG_OFFLINE`) "forces use of cache, prevents network access". Ollama runs its bundled
  llama-server with `--offline` (seen in the process list during O2).

## Not covered

LM Studio, the Ollama desktop app, ComfyUI Desktop, browser-side requests from Open WebUI's frontend (the browser
wasn't traced), Docker installs, and anything longer than each window.
