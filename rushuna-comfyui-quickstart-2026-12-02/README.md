# ComfyUI quick-start check on Rushuna (RTX 3060 12 GB), 2026-12-02

**What this is:** the one real run of the runnable code on two pages in image-gen batch 2 (rule: runnable code gets a
real run before ship). Pages: `stable-diffusion-locally-getting-started` (install commands, first image) and
`flux-locally-complete-guide` (klein 4B file layout). **It isn't a benchmark** and wasn't pre-registered. The
measured figures the pages cite come from the image-gen lock records (17525930, 06dd27b6). The timings here only check
that a fresh install behaves like the locked one.

## Setup

- Rig: Rushuna (RTX 3060 12 GB, i7-7700, 32 GB DDR4-2133, PCIe 3.0), Ubuntu 24.04.5, Python 3.12.3, driver 580.173.02.
  The rig was idle and no other session was using it (checked `who`, tmux/screen, GPU processes).
- Fresh directory `~/quickstart-2026-12-02`, separate from the locked `~/comfy-2026-11` install.
- `install.sh` runs the getting-started page's Linux commands verbatim (clone, venv, the cu130 PyTorch line,
  `requirements.txt`).
- Models: six files copied from LLM_repo `image-gen-2026-11/` to `/mnt/llmdata/quickstart-2026-12-02` (an HDD),
  sha256 checked against the lock (all match, `model-sha256.txt`), then symlinked into `ComfyUI/models/`. Nothing was
  downloaded from the internet. (The bench-pass working copies under `~/comfy-2026-11/repo` had been deleted after
  their passes, so the old links were dangling.)

## Install result (`install.log`)

| Step | Result |
|---|---|
| Clone | Comfy-Org/ComfyUI master, commit `82994d9c` (2026-12-02), `comfyui_version.py` 0.47.0 |
| PyTorch | `pip install torch torchvision torchaudio --extra-index-url https://download.pytorch.org/whl/cu130` installed **torch 2.15.0 from PyPI, a CUDA 13.2 build** (`2.15.0+cu132`), not a cu130 build: with `--extra-index-url`, pip takes the newest version from either index. It works with driver 580 (`torch.cuda.is_available()` True). |
| Requirements | clean, no errors |
| Time | 17:20:44 to 17:26:06 UTC, **5 min 22 s** |
| Download | about 3.9 GB (sum of the "Downloading" sizes in the log) |
| Size | `ComfyUI/` 7.2 GB, of which `venv/` 7.1 GB |

## First launch (`firstlaunch.png`, `comfy.log`)

`python main.py` printed `Total VRAM 11909 MB`, `pytorch version: 2.15.0+cu132`, `ComfyUI version: 0.47.0`, and
`To see the GUI go to: http://127.0.0.1:8188`. The screenshot (headless Chromium through an SSH tunnel, first visit
with a fresh browser profile) shows that **the default workflow is now Z-Image-Turbo**:
- Load Diffusion Model `z_image_turbo_bf16.safetensors`, Load CLIP `qwen_3_4b.safetensors` (type lumina2), Load VAE
  `ae.safetensors`.
- EmptySD3LatentImage 1024x1024.
- KSampler: seed 42 fixed, 8 steps, CFG 1, res_multistep, simple.

It isn't the old SD 1.5 checkpoint graph. The frontend source (`defaultGraph.ts`, prodDefaultGraph) agrees. The button
reads **Run**, and the sidebar has **Templates** and **Models**. The models were already in place, so the missing-model
prompt wasn't seen.

## Generation (`quickstart-results.json`)

There were three workflows, three runs each, with a new seed per run. Wall time runs from submit to completion in
/history. Run 1 includes loading the models from the HDD.

| Workflow | Run 1 (cold) | Runs 2, 3 | Peak VRAM (nvidia-smi, 0.5 s) |
|---|---|---|---|
| Default graph (Z-Image-Turbo, 8 steps) | 151.9 s | 19.64, 19.63 s | 11,895 MiB |
| SDXL Juggernaut XL Ragnarok, old default graph (20 steps, CFG 8, euler/normal) at 1024x1024 | 67.3 s | 14.22, 14.21 s | 9,695 MiB |
| FLUX.2 klein 4B (lock A5 workflow, 4 steps) | 109.0 s | 6.83, 6.83 s | 11,597 MiB |

- Warm runs match the lock: Z-Image 19.4 s (A7) vs 19.6 s here; klein 4B 6.69 s (A5) vs 6.83 s. SDXL isn't comparable
  to A2 (20 steps and euler here, 30 steps and dpmpp_2m there).
- Cold times are dominated by reading from the HDD, plus swapping models between workflows. From an SSD they'd be
  lower. The pages say "includes loading the model" and don't present cold time as a speed figure.
- `quickstart-results-run1-cached.json` holds a first pass that reused the same seed. Its second runs (0.2 s) were
  answered from ComfyUI's result cache and mean nothing. It's kept for honesty, not cited.
- All 12 outputs are hashed in `outputs-sha256.txt`. `sheet.png` shows the second run of each workflow.

## ComfyUI Manager (`comfy-manager.log`)

The page's two Manager commands were run afterwards in the same venv: `pip install -r manager_requirements.txt`
installed comfyui-manager 4.5 in 16 s. `python main.py --enable-manager` then logged `[START] ComfyUI-Manager` and
answered `/v2/manager/version` with `V4.5` (HTTP 200). It also logged one harmless warning: matrix sharing is
disabled because `matrix-nio` isn't installed. The server was stopped by PID.

## After

The server was stopped by its PID (GPU back to 1 MiB) and the SSH tunnel closed. Left in place on Rushuna:
`~/quickstart-2026-12-02` (7.2 GB) and `/mnt/llmdata/quickstart-2026-12-02` (36 GB of model copies, all hash-checked).
**Deleted 2026-12-02 on Mark's instruction**, after all six model files were re-hashed in Miu's LLM_repo
(`image-gen-2026-11/`) and matched the Rushuna copies 6 of 6 (invariant ae). That freed 7.8 GB on `/` and 35.9 GB
on `/mnt/llmdata`.

## What changed on the pages because of this run

- getting-started: the first-image steps describe the Z-Image-Turbo default workflow (not an SD 1.5 graph). The PyTorch
  note says pip may install a CUDA 13.2 build. Install time, download size and folder size come from this run.
- flux guide: the klein 4B file layout is confirmed working on v0.47.0, with the warm/cold times above.
