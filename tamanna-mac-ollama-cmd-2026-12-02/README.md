# Mac page command: `ollama run qwen3.5:9b`, one real run (2026-12-02)

**What this is:** the standing-rule run for the one command on the `best-local-llms-mac-2026` post-freeze draft
(ships after the 2026-12-16 readout). **We have no Mac.** The run was on Tamanna (Linux, RTX 3090), so it checks that
the tag resolves and the command works, not Apple Silicon behaviour. On a Mac, Ollama v0.40+ runs this model on its
MLX engine by default (Ollama v0.40.0 release notes); here it ran on the llama.cpp runner.

The draft's old `pip install mlx-lm` / `mlx_lm.generate` lines were cut rather than run: MLX needs Apple Silicon, and
the current mlx-community Qwen/Gemma repos are mlx-vlm conversions, so the old command may not load them. Recorded as a
deliberate no-run in the draft header; the page links MLX's own docs instead.

| Item | Value |
|---|---|
| Rig | Tamanna, Ollama v0.40.19 (same session as `tamanna-uncensored-ollama-2026-12-02`), stopped after; GPU 7 MiB, 0% |
| Model | `qwen3.5:9b`, ID `56671c2ab938` (canonical copy `LLM_repo/ollama-qwen3.5-9b`) |
| Command | `ollama run qwen3.5:9b "In one sentence, what is unified memory on a Mac?"` (stdin closed) |
| Result | Exit 0 in 17 s. Answer: "Unified memory on a Mac is a hardware architecture where the CPU, GPU, and Neural Engine share a single pool of physical RAM to enable faster data access and improved system efficiency." `ollama ps`: 6.7 GB, 100% GPU, context 32768, runner llamacpp |

Files: `mac_cmd_run.txt` (summary), `mac_cmd.raw` (full output including the thinking block).
