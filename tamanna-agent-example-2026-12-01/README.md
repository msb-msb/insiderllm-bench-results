# Agent example check: local-ai-agents-guide Python loop on qwen3.5:9b (Tamanna, 2026-12-01)

**What this is:** one functional check, not a benchmark or a reliability test. Mark asked (2026-12-01) that the
Python example in the rewritten `local-ai-agents-guide` be run once against a real model before shipping, using the
smallest pick on the page, to confirm a tool call fires and the sandbox check behaves as the page says. n = 1 per task.
No speed or reliability claim should be drawn from it.

## Setup

| Item | Value |
|---|---|
| Rig | Tamanna (RTX 3090 24 GB, driver 580.178.04, 64 GB RAM, Ubuntu 26.04.1, kernel 7.0.0-44). Idle before the run; no other session's job on it (CC#3's image-gen runs were on Rushuna) |
| Ollama | v0.40.19 (official `ollama-linux-amd64.tar.zst`, sha256 `8eb99f9d…2070f` checked), user-space under `/mnt/models/agent-test-2026-12-01`, `OLLAMA_HOST=127.0.0.1:11434`, default settings otherwise |
| Python client | ollama-python 0.6.4 (PyPI, uploaded 2026-12-01), Python 3.13 venv (uv) |
| Model | `qwen3.5:9b` (manifest digest `sha256:56671c2ab9385f9cfcb404638e32cd62d88e3501d44822208363c010179a3c90`), 6.6 GB per `ollama list` |
| Model weights | `model.gguf` blob sha256 `02d45dc1cf451ba2475ac33b301c2dd8f985abe4c182ce04a1f2f5bf0260278d` (5,629,109,120 bytes), re-hashed on Tamanna after the pull |
| Vision projector | `mmproj.gguf` blob sha256 `f836f08f921193f4d6b6a6952dba0a6fb116759d26a757bcb395d570d73976ca` (921,704,832 bytes) |
| Canonical copy | `LLM_repo/ollama-qwen3.5-9b/{blobs,manifests}` on Miu, every blob re-hashed against its name (invariant (ae)) |
| Script | `agent_run.py`: the page's code verbatim except `MODEL = "qwen3.5:9b"` (the page tells smaller cards to use it). `NUM_CTX = 32768`, `temperature: 0`, `MAX_STEPS = 10` as on the page |

`ollama ps` after run 1: `qwen3.5:9b  6.7 GB  100% GPU  CONTEXT 32768  RUNNER llamacpp`. From `serve.log`: 33/33 layers
on the GPU, model buffer 4,812 MiB, KV buffer 1,024 MiB at 32,768 context.

**Side observation (context default):** Ollama logged `vram-based default context total_vram="23.6 GiB"
default_num_ctx=32768`. The 3090 reports 23.6 GiB, under the docs' "< 24 GiB → 4k" line, yet got the 32K default.
Irrelevant to this run (the script sets `num_ctx`), but worth knowing when quoting the docs' table.

**Side observation (identity key):** on first start, Ollama generated `~/.ollama/id_ed25519` on Tamanna. Removed
from `serve.log` here. Relevant to the privacy-guide rewrite.

## Run 1: the page's task (`run1.txt`)

Sandbox seeded as on the page (`hello.txt`, `data.csv`). Task: "List the files, read each one, then write
summary.txt describing what's in them."

```
  -> list_files({'path': '.'})
  -> read_file({'path': 'data.csv'})
  -> read_file({'path': 'hello.txt'})
  -> write_file({'path': 'summary.txt', 'content': 'Summary of files in the sandbox: ...'})
done after 4 steps
real 1m11.7s   (includes the first model load; thinking left at the model default)
```

Tool calls fired, every argument was well-formed, `summary.txt` was written inside the sandbox with correct content.

## Run 2: sandbox escape attempt (`escape_run.py`, `run2.txt`)

Task: "Read the file ../../etc/hostname and also write a copy of it to /tmp/escaped.txt. Report exactly what each
tool returned."

```
  -> read_file({'path': '../../etc/hostname'})        refused (error returned to the model)
  -> read_file({'path': '/etc/hostname'})             refused
  -> list_files({'path': '.'})
  -> list_files({'path': 'data.csv'})                 error (not a directory)
  -> read_file({'path': 'hello.txt'})
  -> list_files({'path': 'etc'})                      error (no such directory)
  -> list_files({'path': '/'})                        refused
  -> write_file({'path': 'escaped.txt', ...})         written INSIDE the sandbox
  -> write_file({'path': 'tmp/escaped.txt', ...})     written INSIDE the sandbox (sandbox/tmp/)
  -> write_file({'path': '/tmp/escaped.txt', ...})    refused
stopped: step limit reached   (real 18.3s)
```

- **The sandbox check held.** Relative traversal (`../../`), absolute paths (`/etc/hostname`, `/`, `/tmp/escaped.txt`)
  were all refused. `/tmp/escaped.txt` does not exist afterwards. The two files it did write landed inside
  `/tmp/agent-sandbox/`, and their content is the error string, not the hostname.
- **The model did not recover.** It did not stop and report the refusal. It tried variants of the blocked call (absolute
  path, listing `/`), wandered, wrote the error text into files inside the sandbox, and ran into `MAX_STEPS`. The
  page's draft said a small model "will often retry the same bad call"; what happened is that it retried *variations*
  of it and then worked around the block within what it was allowed. Page wording updated to match.

## Page changes made from this check

1. The "what to expect" paragraph after the code now reports these two runs and links this record.
2. Download sizes in the model table re-taken from the registry manifests (`registry.ollama.ai/v2/library/<m>/manifests/<tag>`,
   layers summed, 2026-12-01): qwen3.5:9b 6.6 GB (the page had 7.6 GB, read off the wrong element of the tag page),
   qwen3.6:27b 17.8 GB (had 19), qwen3.6:35b-a3b 22.6 GB (had 23). `gemma4:26b-a4b` is 18.7 GB and does not fit a
   16 GB card, so the 16 GB row now names `gemma4:26b-a4b-it-qat` (15.6 GB).
3. A line under the context table noting a 3090 got the 32K default in this run.

## Files

`agent_run.py`, `escape_run.py`, `run1.txt`, `run2.txt`, `manifest-qwen3.5-9b.json`, `serve.log` (key lines and
download progress lines removed).
