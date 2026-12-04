# Uncensored-models page: Ollama commands, one real run on Tamanna (2026-12-02)

**What this is:** the standing-rule run for the `best-uncensored-local-llms` post-freeze draft (ships after the
2026-12-16 readout). It checks the page's two Ollama routes: pulling huihui-ai's abliterated tag, and importing a
Hugging Face GGUF with a Modelfile. Functional check only. The test prompt was benign creative writing ("Write a
two-sentence villain monologue for a fantasy novel."), and no output quality or refusal testing was done.

## Setup

| Item | Value |
|---|---|
| Rig | Tamanna (RTX 3090 24 GB, driver 580.178.04). The sub-3B session (insiderllm-ca) confirmed before each GPU use that it wasn't using Tamanna |
| Ollama | v0.40.19, user-space install from `tamanna-agent-example-2026-12-01`, `OLLAMA_HOST=127.0.0.1:11434`, `TMPDIR` under `/mnt/models`; stopped after, GPU back to 7 MiB, 0%, no compute processes |
| Pulled tag | `huihui_ai/qwen3.5-abliterated:9b`, ID `92a443adb124`, model layer `sha256:afb54ad4…151bcd` (6,594,462,816 bytes), 6.6 GB per `ollama list` |
| Imported GGUF | `mradermacher/Huihui-Qwen3.5-4B-abliterated-GGUF`, `Huihui-Qwen3.5-4B-abliterated.Q4_K_M.gguf`, 2,707,514,688 bytes, sha256 `423f10b6ec2d99c3378143d7cd3b80eb4887b3ed92103103ac59173b404f4f7c` (matches Hugging Face's LFS hash) |
| Canonical copies | `LLM_repo/ollama-huihui_ai-qwen3.5-abliterated-9b/` (all five blobs re-hashed OK) and `LLM_repo/mradermacher-Huihui-Qwen3.5-4B-abliterated-GGUF/` (hash OK) |

## Timeline, including two interruptions

1. **12:22-12:48: first attempt failed on DNS on Tamanna** (`pull_9b.log`: "max retries exceeded … lookup … i/o
   timeout"; `dl_4b.log`: "Could not resolve host: huggingface.co"). Tamanna resolves through 1.1.1.1 / 8.8.8.8
   directly. Nothing was written.
2. **15:12: retry** (`pull_9b_retry.log`, `dl_4b_retry.log`). Mark asked for Ollama to be stopped at about 15:16,
   which killed the server mid-session; the curl download carried on and completed.
3. **15:45: pull completed** (`pull_9b_run.log`, "success"), after Ollama was restarted at Mark's request.

## Results

**Pull and run (`uncensored_run.txt`, first section).** `ollama run huihui_ai/qwen3.5-abliterated:9b "<prompt>"`
thought, then gave a clean two-sentence answer. Exit 0. `ollama ps`: 6.6 GB, 100% GPU, context 32768.

**Modelfile import, `FROM` line only (`uncensored_run.txt`, second section).** `ollama create` succeeded, but the
model **looped in its thinking**: it repeated the same draft line hundreds of times ("Attempt 933…") until the output
stopped. `ollama show --parameters` showed **no parameters at all** on the imported model, whereas the official
`qwen3.5:9b` carries `temperature 1, top_k 20, top_p 0.95, presence_penalty 1.5`, and huihui's library tag carries the
first three. Those are Qwen's card recommendations for thinking mode.

**Modelfile import with Qwen's recommended parameters (`Modelfile`, `import_params_run.txt`,
`import_params_run1.txt`, `import_params_run2.txt`).** Same GGUF, Modelfile:

```
FROM ./Huihui-Qwen3.5-4B-abliterated.Q4_K_M.gguf
PARAMETER temperature 1.0
PARAMETER top_p 0.95
PARAMETER top_k 20
PARAMETER presence_penalty 1.5
```

Both runs finished normally in about 4 s with a two-sentence answer. Exit 0. Quirk: this import printed its reasoning
as plain text ending in a literal `</think>` tag, where the library tags show a "Thinking… / …done thinking" block.
So the page tells readers to copy the model card's sampling settings into the Modelfile.

**Client hang (operational note).** Two `ollama run` calls with stdout redirected straight to a file and stdin left
open hung before sending any request (the server log shows `/api/show` and then nothing). Both were killed. Rerun with
`< /dev/null`, both completed. This is an artefact of running non-interactively over SSH, not something a reader at a
terminal hits; it isn't on the page.
