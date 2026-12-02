# Image-gen lock: Rushuna (RTX 3060) results, 2026-12-01

Lock: `docs/candidates/image-gen-comfyui-3060-3090-2026-11.md`. Lock `eaf6324d`, F1 `eb7d3427`, A1 `9d02c99c`,
A2 `fc86c5b4` (sha256 `44820f30…d247`, mirrored before the first run). Harness `harness/` (`fc86c5b4`, plus
`run_queue.sh` `67bb30cb` and the optional last-cell argument committed with this record). Go: Mark, 2026-11-29.
Run by CC#3 on 2026-12-01, 17:50-21:15 UTC, every Rushuna cell in G7 order plus A2's twins, in five file passes.
**Not reviewed yet: no page or `benchmarks.json` change comes from this until Mark has read it.** The 3090 half is
`../tamanna-2026-11-30/`.

## Setup

- **Rig:** Rushuna. RTX 3060 12 GB (11,909 MiB per ComfyUI), i7-7700, 32 GB DDR4-2133, PCIe 3.0 x16.
  - Driver 580.173.02 before and after every cell. Persistence on, power limit 170 W (the card's default).
  - The PCIe gate read gen 3 x16 (this platform's maximum) during every warm-up.
  - Idle VRAM 1 MiB with no compute process before every cell (G6).
  - Swap: 4 GiB swap file. Swap-in during scored runs was 0-1.0 MiB in every cell, under the 64 MiB void line.
  - **G6 machine state needed Mark's sudo.** On 2026-11-30 the Ollama system service was active and persistence was
    off. Mark ran `sudo systemctl stop ollama` and `sudo nvidia-smi -pm 1` on 2026-12-01 before the first cell.
    Every cell's machine state shows no Ollama process and persistence Enabled. Ollama is still stopped (Mark restarts it).
  - `unattended-upgrades` and `apt-daily-upgrade.timer` inactive; `dpkg.log` has no entry since 2026-11-01.
- **Software:** the same install as Tamanna (`harness/install_comfy.sh`): ComfyUI v0.46.0 `a277b5bf`, CPython 3.13.18,
  torch 2.14.1+cu130, ComfyUI-GGUF `6ea2651e`. `pip-freeze.txt` matches Tamanna's except three packages that
  `requirements.txt` doesn't pin and that resolved to newer releases on Rushuna's install day (2026-11-30):
  httpx2 / httpcore2 2.17.0 (Tamanna 2.16.2) and regex 2026.11.30 (Tamanna 2026.11.25). An HTTP client and a regex
  library, not in the inference path.
- **Network:** Rushuna's wired link had negotiated 100 Mb/s (the switch end advertised nothing faster). Mark swapped
  the cable at 18:58 UTC, between passes 1 and 2, while only a file copy was running; it renegotiated at 1000 Mb/s.
  No cell ran during the swap, and the network isn't in any measured path.
- **Files:** working copies under `~/comfy-2026-11/repo/` on Rushuna, copied from Miu `LLM_repo/image-gen-2026-11/`
  (canonical copies, invariant (ae)). Rushuna's disk holds one pass at a time, so the 24 cells ran in five passes:

  | Pass | Cells | Rows |
  |---|---|---|
  | 1 | A1, A2, A3, A4b, A4c, A4d | 1-4, 6, 7, 9-12 |
  | 2 | A5, A6-INT8, A7, A7b | 6, 13-15, 18, 20, 22-24 |
  | 3 | A8, A9-GGUF, A11-ESRGAN, A11-SeedVR2 | 25-27, 29-34 |
  | 4 | A5-8G(-L), A6-INT8-8G(-L), A7-8G(-L) | 6, 13-15, 18, 20, 22, 23 |
  | 5 | A4d-8G(-L), A2-8G(-L) | 3, 6, 7, 9, 12 |

  Every pass was re-hashed on Rushuna on 2026-12-01 before its first cell and again after its last, then deleted
  (`rehash-rushuna-pass*-2026-12-01.jsonl` and `…-after-2026-12-01.jsonl`). Pass 1 was also hashed on arrival on
  2026-11-30. 92 hash records, all equal to the lock table. Repo paths and sha256 for every row are in those logs.
- **Outputs:** 92 PNGs (23 cells × 4), sha256 in `outputs-sha256.txt`, kept on Rushuna
  (`~/comfy-2026-11/ComfyUI/output/`). `contact-sheet-scored0.png` has every cell's first scored image. All pass the
  G6 smoke check: mean pixel 5-250, and the subject matches the prompt by eye.

## Results

s/image is the median of three scored runs, wall time from the `/prompt` POST to `execution_success`. Peak is the
nvidia-smi maximum across the scored runs. Spread is the largest distance of a scored run from the median. One cell is
void (A9-GGUF, execution error; note 1).

| Cell | Model | s/image | spread | cold (warm-up) | peak MiB | loader line |
|---|---|---:|---:|---:|---:|---|
| A1 | SD 1.5, Realistic Vision 512² 25 steps | 3.31 | 0.4% | 6.1 | 2,959 | dynamic |
| A2 | SDXL, Juggernaut XL 1024² 30 steps | 20.60 | 0.2% | 25.5 | 9,583 | dynamic |
| A3 | SDXL + Union ProMax canny | 29.57 | 0.2% | 33.5 | 11,759 | dynamic |
| A4b | FLUX.1 dev FP8 (Kijai) | 62.48 | 0.1% | 68.3 | 11,787 | dynamic (Flux 11,350 MB Staged) |
| A4c | FLUX.1 dev Q5_K_S (city96) | 84.77 | 0.2% | 94.6 | 10,025 | GGUF: completely, 8,027 MB |
| A4d | FLUX.1 dev Q4_K_S (city96) | 76.07 | 0.0% | 85.4 | 11,273 | GGUF: completely, 6,617 MB |
| A5 | FLUX.2 klein 4B, 4 steps | 6.69 | 0.2% | 14.2 | 11,311 | dynamic |
| A6-INT8 | FLUX 3 Image Klein INT8, 15 steps | 10.43 | 0.3% | 17.4 | 9,999 | dynamic |
| A7 | Z-Image-Turbo BF16, 8 steps | 19.36 | 0.1% | 28.3 | 11,597 | dynamic |
| A7b | Z-Image + Fun Union 2.1 canny | 30.57 | 0.1% | 38.6 | 11,641 | dynamic |
| A8 | Anima, 30 steps CFG 4 (P2) | 47.03 | 0.2% | 51.5 | 6,889 | dynamic |
| A9-GGUF | Qwen-Image-2.1 Q4_K_M (unsloth) | **void** | — | (5.8, failed) | — | the GGUF loader rejects the file; note 1 |
| A11-ESRGAN | RealESRGAN x4, 1024² → 4096² | 12.29 | 0.1% | 12.3 | 4,345 | dynamic (`--cache-none`) |
| A11-SeedVR2 | SeedVR2 3B fp16, 1024² → 2048² | 8.46 | 1.3% | 12.2 | 8,047 | completely, 478 MB |
| A5-8G | A5, reserve 4 GiB (≈8 GB usable) | 6.71 | 0.2% | 12.8 | 8,239 | dynamic |
| A5-8G-L | same, old loader | 6.74 | 0.6% | 20.7 | 7,409 | text encoder **partially** (895 MB offloaded); transformer **partially** (1,109-1,197 MB) |
| A6-INT8-8G | A6-INT8, reserve 4 GiB | 10.46 | 0.2% | 17.2 | 7,887 | dynamic |
| A6-INT8-8G-L | same, old loader | 10.45 | 0.2% | 18.2 | 6,607 | all **completely** (text encoder 4,633 MB, transformer 5,558 MB) |
| A7-8G | A7, reserve 4 GiB | 19.35 | 0.2% | 26.0 | 8,273 | dynamic |
| A7-8G-L | same, old loader | 22.95 | 0.2% | 61.6 | 7,641 | text encoder **partially** (895 MB); transformer **partially** (5,238-5,262 MB offloaded) |
| A4d-8G | A4d, reserve 4 GiB | 78.83 | 0.2% | 81.7 | 7,625 | GGUF: completely, 6,617 MB |
| A4d-8G-L | same, old loader | 78.77 | 0.1% | 84.6 | 7,593 | all **completely** (CLIP/T5 4,778 MB, GGUF 6,617 MB) |
| A2-8G | A2, reserve 4 GiB | 20.64 | 0.3% | 23.0 | 8,495 | dynamic |
| A2-8G-L | same, old loader | 21.96 | 1.0% | 25.8 | 6,291 | all **completely** (CLIP 1,561 MB, UNet 4,897 MB) |

"dynamic" means the cell printed DynamicVRAM's "N MB Staged" lines (in `summary.json`) and no completely/partially
line. The GGUF node and SeedVR2's loader use the older loader even in default mode, so those cells print a line.

## Scoring (G8, A2), Rushuna part

**Speed bands, 3060 (median inside the band = hit):**

| Arm | Band | Measured | |
|---|---|---:|---|
| A1 | 2.5-5.5 s | 3.31 | hit |
| A2 | 17-32 s | 20.60 | hit |
| A3 | 1.1-1.5x A2 | 1.44x | hit |
| A4b | 60-150 s | 62.48 | hit |
| A4c | 50-110 s | 84.77 | hit |
| A4d | 45-100 s | 76.07 | hit |
| A5 | 4-15 s | 6.69 | hit |
| A6 INT8 | 5-25 s | 10.43 | hit |
| A7 | 15-60 s | 19.36 | hit |
| A8 | 8-30 s | 47.03 | **miss (slower)** |
| A9 (GGUF Q4_K_M) | 60-240 s | void | not scored (note 1) |
| A11 ESRGAN | 1-6 s | 12.29 | **miss (slower)**; note 2 |

**Peak VRAM predictions, 3060:** A2 7,000-11,000 MiB: 9,583, **hit**. A3 +1,500-3,500 MiB over A2: +2,176, **hit**.

**A4b on the 3060 "loads partially":** unscored under A2 (a) (no twin). Reported: the default cell staged the FLUX
transformer at 11,350 MB against 11,909 MiB on the card, with a 11,787 MiB peak, and ran inside its band.

**8 GB variants (reserve 4 GiB; fit from the `-L` twins, A2 a):**

| Cell | Completes | Fit (`-L`) | 8G / normal (default) | 8G-L / normal | Prediction |
|---|---|---|---:|---:|---|
| A6-INT8-8G | yes | completely | 1.00x | 1.00x | **C11 holds** (predicted: completes, at most partial). Hit |
| A5-8G | yes | partially (≈1.1 GB transformer + 0.9 GB text encoder offloaded) | 1.00x | 1.01x | completes: hit |
| A4d-8G | yes | completely | 1.04x | 1.04x | completes: hit |
| A7-8G | yes | partially (≈5.2 GB transformer + 0.9 GB text encoder offloaded) | 1.00x | 1.19x | completes with offload: hit |
| A2-8G | yes | completely | 1.00x | 1.07x | **C14 holds**; 1.0-1.5x A2: hit |

G10 applies to every row: `--reserve-vram` emulates an 8 GB card's memory budget, not its bandwidth or compute.

**Claims, 3060 cells:**

| Claim | Says | Measured | Verdict |
|---|---|---|---|
| C6 (3060 part) | 3060 FLUX.1 dev FP8 ~400 s | A4b 62.48 s | fails (predicted to fail: as predicted) |
| C7 | 12 GB card, FLUX.1 dev quantized 60-80 s | Q4_K_S 76.07 s, FP8 62.48 s, Q5_K_S 84.77 s | holds for Q4 (the predicted arm: hit) and FP8; Q5_K_S is 4.8 s above the range |
| C8 | 3060: SD 1.5 ~4 s, SDXL ~20 s, Flux NF4 ~80 s | 3.31 s, 20.60 s, A4d Q4_K_S 76.07 s (NF4 stand-in; NF4 itself is Forge-only) | **unscored, no tolerance set in lock** (Mark, 2026-12-01) |
| C10 SDXL row | ControlNet SDXL 8-10 GB | A3 peak 11,759 MiB (11.5 GiB, 12.3 GB) | **fails** on the 3060 (predicted to hold: miss). Peak is as ComfyUI chooses to hold weights (G10) |
| C10 Flux row | Flux ControlNet total 20-22 GB | no FLUX ControlNet arm in the lock | not tested |
| C11 | BFL: FLUX 3 Image Klein INT8 runs on 8 GB | A6-INT8-8G completes; `-L` loads completely | holds (predicted: hit) |
| C13 | Upscaling on a 3060: 3-6 s per image | A11-ESRGAN 12.29 s | **fails** (predicted to hold: miss); note 2 |
| C14 | SDXL runs "full SDXL" at 8 GB | A2-8G completes; `-L` loads completely | holds as written, "comfortable" included |

**3060 / 3090 ratio (reported only).** The lock predicted 2.0-3.5x (3090 faster) for arms that fit both cards. Every
arm measured on both rigs falls inside it:

| Arm | A1 | A2 | A3 | A4b | A4c | A4d | A5 | A6 INT8 | A7 | A7b | A8 | A11 ESRGAN | A11 SeedVR2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3060 s / 3090 s | 2.62 | 2.65 | 2.67 | 2.80 | 2.74 | 2.73 | 2.63 | 2.62 | 2.70 | 2.81 | 2.70 | 2.03 | 2.41 |

The ratio mixes card and platform (G10): the 3060 sits on PCIe 3.0, DDR4-2133 and a 4-core i7-7700, the 3090 on
PCIe 4.0, DDR4-3000 and a Ryzen 7 5700X. A4b, A7 and A7b stream weights on the 3060 and not on the 3090.

## Notes

1. **A9-GGUF is void, recorded as a finding (Mark, 2026-12-01; no rerun): the locked GGUF file doesn't load in the
   locked stack.** The warm-up stopped in
   `UnetLoaderGGUF` with "This model is not currently supported - (Unknown model architecture!)". The file (row 29,
   unsloth `qwen-image-2.1-Q4_K_M.gguf`, sha256 `631d532e…60fe`, equal to the lock) has no GGUF metadata at all: its
   header holds only `GGUF.version`, `GGUF.tensor_count` and `GGUF.kv_count`, and no `general.architecture`. Without
   that key, ComfyUI-GGUF `6ea2651e` guesses the architecture from tensor names (`tools/convert.py` `detect_arch`),
   and that commit has no Qwen-Image entry, so it fails before any weight loads. The GPU and settings play no part.
   Not retried and not worked around (Mark, 2026-12-01). The full traceback is in `cells/A9-GGUF/comfy.log`; the text encoder had loaded (16,721
   MB Staged) when the failure hit.
2. **A11 ESRGAN's 12.29 s** includes reloading the 67 MB model each run (`--cache-none`, A2 b) and saving a 4096×4096
   PNG, as on the 3090 (6.05 s there). The run time is to `execution_success`, so the PNG encode is inside it.
3. **Scored runs reuse the cached text conditioning** (A2 c), so s/image excludes text encoding; the cold time includes it.
4. **Identical outputs across rigs:** 4 of 52 shared cell/run images are byte-identical between the 3090 and the 3060
   (the four A11-ESRGAN runs). The others differ at the byte level, as expected across GPUs.
5. **Apt timers:** `unattended-upgrades` and `apt-daily-upgrade.timer` were inactive on Rushuna throughout. Tamanna's ran
   during the window (see `../tamanna-2026-11-30/` note 5). Rule from 2026-12-01: hold them on both rigs during run
   windows (`docs/bench-run-checklist.md`).
6. **Harness change made during the run:** `run_queue.sh` gained an optional last-cell argument, so a pass stops before
   cells whose files aren't on the disk yet. It changes no cell's flags, workflow or order.

## Files

`cells/<cell>/` holds `result.json` (machine state before/after, launch line, every run's timing, seed and image
hashes), `comfy.log` and `gpu.csv` (200 ms). `summary.json` / `summary.md` come from `harness/summarize.py` (run with
`TZ=UTC`, Rushuna's clock, since `gpu.csv` timestamps are local to the rig). `queue-rushuna-pass*-2026-12-01.log` are
the run order with timestamps; `install.log` and `pip-freeze.txt` the install.
