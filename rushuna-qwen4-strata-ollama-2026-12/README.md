# Qwen 4 35B-A3B on an RTX 3060: Ollama, llama.cpp and Strata

**Article:** [Qwen 4 35B on an RTX 3060](https://insiderllm.com/guides/qwen-4-35b-rtx-3060-ollama-llama-cpp-strata/) (2026-12-29).

**What was redacted in the public copy:** the home folder path is written `/home/user`, and one Ollama public key is removed from `followup-ollama-batch/smoke/logs/create-4-A-1/engine.log`. The checksum files (`SHA256SUMS-rushuna`, `followup-ollama-batch/SHA256SUMS` and the kit's `SHA256SUMS`) were made from the originals, so changed files won't match them here. No result was changed. The locked plan is byte-exact and matches its `.sha256`.

- Lock: `candidates/strata-vs-ollama-qwen4-3060-prereg-2026-12.md` and its `.sha256` (`docs/candidates/` in the private repo)
- Kit: `candidates/strata-vs-ollama-qwen4-3060-kit/` (hashes in its `SHA256SUMS`). `source-code.txt` is from llama.cpp, MIT licence, copyright the ggml authors
- On Rushuna while it ran: `/home/user/qwen4-bench-2026-12/out/`

- **Result: `REPORT.md`** (scored 2026-12-28). Scorer and output: `analysis/`. Raw copy: `raw/`, checked against `SHA256SUMS-rushuna`
- **Follow-up, 2026-12-28 evening:** Ollama with `num_batch 4096` and drafting off, in `followup-ollama-batch/` (`PLAN.md`, `RESULTS.md`)
- Rushuna's clock is UTC, so every time in `raw/` is UTC
