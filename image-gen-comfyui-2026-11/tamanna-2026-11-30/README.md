# Image-gen lock: Tamanna (RTX 3090) results, 2026-11-30

Lock: `docs/candidates/image-gen-comfyui-3060-3090-2026-11.md`. Lock `eaf6324d`, F1 `eb7d3427`, A1 `9d02c99c`,
A2 `fc86c5b4` (sha256 `44820f30…d247`, mirrored before the first run). Harness `harness/` (`fc86c5b4`, plus
`run_queue.sh` `67bb30cb`). Go: Mark, 2026-11-29. Run by CC#3 on 2026-11-30, 10:04-11:10 PST, every Tamanna cell
in G7 order plus A2's twins. **Not reviewed yet: no page or `benchmarks.json` change comes from this until Mark has
read it.** Rushuna (3060) is a separate folder once it runs.

## Setup

- **Rig:** Tamanna. RTX 3090 24 GB (24,122 MiB per ComfyUI), Ryzen 7 5700X, 64 GB DDR4-3000, PCIe 4.0 x16.
  - Driver 580.178.04 before and after every cell. Persistence on, power limit 420 W (G3).
  - The PCIe gate read gen 4 x16 during every warm-up.
  - Idle VRAM 7 MiB with no compute process. That's this card's baseline with persistence on: it read the same
    before anything ran today. G6 says 1 MiB.
  - Swap: 8 GiB swap file. Swap-in during scored runs was 0-0.5 MiB in every cell, under the 64 MiB void line.
  - `unattended-upgrades` and the apt timers were active (no sudo to stop them). The driver didn't change.
- **Software:** ComfyUI v0.46.0 `a277b5bf`, CPython 3.13.18, torch 2.14.1+cu130, ComfyUI-GGUF `6ea2651e`; full list in
  `pip-freeze.txt`. Attention: "Using pytorch attention" (ComfyUI's own choice, logged in every cell). DynamicVRAM
  on in default cells, off in `-L` cells (A2 a).
- **Files:** 37 working copies on Tamanna's `/mnt/models`, copied from Miu `LLM_repo/image-gen-2026-11/`
  (canonical copies, invariant (ae)). Each re-hashed on Tamanna on the day before the first cell
  (`runs-rehash-tamanna-2026-11-30.jsonl`, 37/37 equal to the lock table) and again after the last
  (`postrun-rehash-tamanna-2026-11-30.jsonl`, 37/37). The copies were then deleted under G4. Repo paths and sha256 for
  every row are in those two logs and in the lock's file table.
- **Outputs:** 100 PNGs, sha256 in `outputs-sha256.txt`, kept on Tamanna (`/mnt/models/comfy-2026-11/outputs-2026-11-30/`).
  `contact-sheet-scored0.png` has every cell's first scored image. All pass the G6 smoke check: mean pixel 5-250, and
  the subject matches the prompt by eye.

## Results

s/image is the median of three scored runs, wall time from the `/prompt` POST to `execution_success`. Peak is the
nvidia-smi maximum across the scored runs. Spread is the largest distance of a scored run from the median. No cell
is void.

| Cell | Model | s/image | spread | cold (warm-up) | peak MiB | loader line |
|---|---|---:|---:|---:|---:|---|
| A1 | SD 1.5, Realistic Vision 512² 25 steps | 1.26 | 0.2% | 3.6 | 3,144 | dynamic |
| A2 | SDXL, Juggernaut XL 1024² 30 steps | 7.77 | 0.5% | 12.1 | 9,768 | dynamic |
| A3 | SDXL + Union ProMax canny | 11.08 | 0.1% | 15.4 | 12,168 | dynamic |
| A4a | FLUX.1 dev BF16, full card | 21.14 | 0.0% | 33.2 | 23,906 | dynamic |
| A4a-L | same, old loader | 23.73 | 0.4% | 67.5 | 23,210 | transformer **partially** (399-417 MB offloaded) |
| A4a-R2 | FLUX BF16, reserve 2 GiB | 21.24 | 0.1% | 25.4 | 22,660 | dynamic |
| A4a-R2-L | same, old loader | 24.02 | 0.7% | 37.2 | 21,548 | **partially** (2,155-2,179 MB offloaded) |
| A4a-R4 | FLUX BF16, reserve 4 GiB | 21.36 | 0.0% | 26.8 | 20,648 | dynamic |
| A4a-R4-L | same, old loader | 24.14 | 0.3% | 37.8 | 19,536 | **partially** (4,203-4,227 MB offloaded) |
| A4a-R6 | FLUX BF16, reserve 6 GiB | 21.83 | 0.1% | 27.3 | 18,540 | dynamic |
| A4a-R6-L | same, old loader | 24.57 | 0.2% | 38.7 | 17,652 | **partially** (6,308-6,333 MB offloaded) |
| A4b | FLUX.1 dev FP8 (Kijai) | 22.34 | 0.0% | 28.4 | 19,490 | dynamic |
| A4c | FLUX.1 dev Q5_K_S (city96) | 30.94 | 0.1% | 39.4 | 15,906 | GGUF: completely, 8,027 MB |
| A4d | FLUX.1 dev Q4_K_S (city96) | 27.88 | 0.0% | 35.1 | 14,498 | GGUF: completely, 6,617 MB |
| A5 | FLUX.2 klein 4B, 4 steps | 2.54 | 0.7% | 9.9 | 16,392 | dynamic |
| A5b | FLUX.2 klein 9B, 4 steps | 4.83 | 0.4% | 17.1 | 22,952 | dynamic |
| A6-INT8 | FLUX 3 Image Klein INT8, 15 steps | 3.98 | 0.2% | 8.9 | 10,184 | dynamic |
| A6-BF16 | FLUX 3 Image Klein BF16 | 9.27 | 0.1% | 16.7 | 18,408 | dynamic |
| A7 | Z-Image-Turbo BF16, 8 steps | 7.17 | 0.2% | 14.7 | 22,690 | dynamic |
| A7b | Z-Image + Fun Union 2.1 canny | 10.88 | 0.1% | 21.3 | 23,682 | dynamic |
| A8 | Anima, 30 steps CFG 4 (P2) | 17.40 | 0.0% | 20.8 | 7,074 | dynamic |
| A9-BF16 | Qwen-Image-2.1 BF16, 40 steps | 39.05 | 0.1% | 50.8 | 23,746 | dynamic |
| A11-ESRGAN | RealESRGAN x4, 1024² → 4096² | 6.05 | 3.7% | 6.1 | 4,530 | dynamic (`--cache-none`) |
| A11-SeedVR2 | SeedVR2 3B fp16, 1024² → 2048² | 3.51 | 0.2% | 7.0 | 8,648 | completely, 478 MB |
| A12 | FLUX.2 dev Q4_K_S (city96), 50 steps | 239.34 | 0.0% | 265.4 | 22,664 | GGUF: completely, 18,837 MB |

"dynamic" means the cell printed DynamicVRAM's "N MB Staged" lines (in `summary.json`) and no completely/partially
line. The GGUF node and SeedVR2's loader use the older loader even in default mode, so those cells print a line.

## Scoring (G8, A2), Tamanna part

**FLUX.1 dev at full precision, by fit (`-L` twins, A2 a).** In every run of every `-L` cell, the FLUX transformer
loaded *partially*. The CLIP/T5 pair (9,319 MB) and the VAE (160 MB) loaded completely.

| Budget | Cell | Transformer | Offloaded | Claim |
|---|---|---|---:|---|
| full card (≈22.4 GB usable per ComfyUI) | A4a-L | partially | ≈0.4 GB | **C3 "~24 GB" understates** (narrowly) |
| reserve 2 GiB (≈20.7 GB usable) | A4a-R2-L | partially | ≈2.2 GB | **C2 "22 GB" understates** |
| reserve 4 GiB (≈18.7 GB usable) | A4a-R4-L | partially | ≈4.2 GB | C1 top end fails |
| reserve 6 GiB (≈16.6 GB usable) | A4a-R6-L | partially | ≈6.3 GB | **C1 "18-20 GB" fails** |

- **P-F1 (R2, R4, R6 all load partially): hit.**
- **P-F2 (A4a loads partially on the full card at least once): hit.** It was partial in all four runs.
- **Predicted outcome (C1 fails, C2 understates, C3 understates narrowly): as predicted.**
- **P-F3 (offload costs at least 1.3x): miss.** A4a-R2-L, R4-L and R6-L ran 1.01x, 1.02x and 1.04x A4a-L, with 2.2-6.3 GB
  offloaded over PCIe 4.0. In default mode (reported, not scored), R2/R4/R6 ran 1.00x, 1.01x and 1.03x A4a.
- In default mode, A4a ran 11% faster than A4a-L (21.14 vs 23.73 s). Reported, not scored.

**Speed bands, 3090 (median inside the band = hit):**

| Arm | Band | Measured | |
|---|---|---:|---|
| A1 | 1.0-3.0 s | 1.26 | hit |
| A2 | 6-13 s | 7.77 | hit |
| A3 | 1.1-1.5x A2 | 1.43x | hit |
| A4a | 25-55 s | 21.14 | **miss (faster)** |
| A4b | 18-35 s | 22.34 | hit |
| A4c | 20-40 s | 30.94 | hit |
| A4d | 20-40 s | 27.88 | hit |
| A5 | 1.5-6 s | 2.54 | hit |
| A6 INT8 | 2-10 s | 3.98 | hit |
| A7 | 4-15 s | 7.17 | hit |
| A8 | 3-12 s | 17.40 | **miss (slower)** |
| A9 (BF16) | 20-80 s | 39.05 | hit |
| A11 ESRGAN | 0.5-3 s | 6.05 | **miss (slower)**; see note 2 |
| A12 | 60-240 s | 239.34 | hit (0.7 s inside the top) |

**Peak VRAM predictions, 3090:** A2 7,500-11,500 MiB: 9,768, **hit**. A3 +1,500-3,500 MiB over A2: +2,400, **hit**.

**A12 load prediction: unscored, no tolerance set in lock** (Mark, 2026-12-01). A2 (a) left it unscored on the
assumption that the default loader prints no completely/partially line. The GGUF node does print one: "loaded
completely; … 18837.06 MB loaded". Reported, not scored after the fact.

**Claims, 3090 cells:**

| Claim | Says | Measured | Verdict |
|---|---|---|---|
| C1 | FLUX.1 dev full precision needs 18-20 GB | partial at 18 and 20 GiB budgets | fails |
| C2 | … needs 22 GB | partial at 22 GiB | understates (frozen page: post-freeze list) |
| C3 | … needs ~24 GB | partial on the full 24 GB card, ≈0.4 GB offloaded | understates, narrowly |
| C4 | 3090 FLUX.1 dev FP16 ~15 s, FP8 ~26 s | BF16 21.14 s, FP8 22.34 s | FP16 fails (41% slower than claimed). FP8: **unscored, no tolerance set in lock** (measured 22.34 s against ~26 s) |
| C5 | 3090 FP16 12-15 s (also "12-30") | 21.14 s | 12-15 fails; 12-30 holds |
| C6 | 3090 FP16 ~40 s | 21.14 s | fails (3060 FP8 part: Rushuna) |
| C9 | SDXL in ComfyUI ~8.2 s, ~9.2 GB peak (no GPU named) | 3090: 7.77 s, 9,768 MiB (9.5 GiB, 10.2 GB) | **unscored, no tolerance set in lock** (and no GPU named) |
| C10 SDXL row | ControlNet SDXL 8-10 GB | 3090 peak 12,168 MiB | the claim is scored on the 3060 (G8); 3090 reported |

C7, C8, C11-C14 and the 3060/3090 ratio wait for Rushuna.

## Notes

1. **Before the first cell** a ComfyUI started on 2026-11-29 to read `/object_info` (no model loaded) was still running
   and held 256 MiB. It was stopped before any cell. No measured cell overlapped it (the first cell's machine state
   shows 7 MiB and no compute process).
2. **A11 ESRGAN's 6.05 s** includes reloading the 67 MB model each run (`--cache-none`, A2 b) and saving a 4096×4096
   PNG (≈23.6 MB), since s/image runs to `execution_success`. Its upscale itself is a fraction of that. Under
   `--cache-none` ComfyUI keeps no history outputs, so `result.json` has no image list for this cell; the four PNGs were
   hashed from disk (`outputs-sha256.txt`; 4096×4096, mean pixel 123.43).
3. **Scored runs reuse the cached text conditioning** (A2 c), so s/image excludes text encoding; the cold time includes it.
4. **A2 with P2** (reported, not scored, "if time allows") wasn't run.
5. **unattended-upgrades was active on Tamanna** throughout (no sudo in the session). The driver didn't change during
   the run. On 2026-12-01 06:38, after Tamanna's last cell but inside the lock's run window (Rushuna still to run), it
   upgraded nine library packages (rsync, libsqlite3, ca-certificates, libexpat1, libevent, libsasl2, libslang2,
   libsndfile1, zip); no driver, kernel or CUDA package. No Tamanna cell is affected. Rule from 2026-12-01 (Mark):
   hold the apt timers on the rigs during run windows (`docs/bench-run-checklist.md`).

## Files

`cells/<cell>/` holds `result.json` (machine state before/after, launch line, every run's timing, seed and image
hashes), `comfy.log` and `gpu.csv` (200 ms). `summary.json` / `summary.md` come from `harness/summarize.py`.
`queue-tamanna.log` is the run order with timestamps; `install.log` and `pip-freeze.txt` the install.
