# Runnable-code check: used-tesla-p40-local-ai Ollama example, 2026-12-17

Page commands (draft `docs/drafts/used-tesla-p40-local-ai.md`, Ollama section):

    ollama pull gemma4:12b
    ollama run gemma4:12b

Run on Tamanna (RTX 3090, driver 580.196.07), 2026-12-17 14:39-14:45 PT. We own no P40, so this checks that the
commands and the tag work, not P40 behaviour.

- Ollama **v0.40.23** (GitHub release 2026-12-14), the official `ollama-linux-amd64.tar.zst`, unpacked into a temporary
  folder in the home directory and served on 127.0.0.1:11500 with its own model folder, so the system was not changed
  (Tamanna has no system Ollama). `install.sh` itself was not run.
- `ollama pull gemma4:12b`: success, 3 min 26 s (7.7 GB per the Ollama library page).
- `ollama run gemma4:12b --verbose "In one sentence, what is a Tesla P40?"`: answered correctly (thinking output,
  then one sentence). `ollama ps`: 100% GPU, context 32768. Server log: library=CUDA, compute=8.6, runner cuda_v13
  (expected on Ampere; Ollama's docs say Pascal cards get the CUDA 12 runner, which this run can't show).
- Speeds printed by the first, cold run (eval 34.74 tok/s, prompt 1.14 tok/s over 28 tokens, load 42 s) are not a
  benchmark and are not used anywhere.
- Afterwards: server stopped, folder removed (11 GB), GPU back to 7 MiB.

Driver command check, same day: `apt-get -s install nvidia-driver-580` on Rushuna (Ubuntu 24.04.5) resolves to
580.196.07 from noble-updates and installs nothing from 590/595 (on Rushuna it would swap out the installed
580-server packages, which a fresh system doesn't have). On Tamanna the package is already installed.
`apt-cache search` on Rushuna lists nvidia-driver-590 and -595 as available, which is why the page names 580.
