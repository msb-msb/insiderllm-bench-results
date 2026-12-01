# Image-gen lock: harness (G11 item 2)

Lock: `docs/candidates/image-gen-comfyui-3060-3090-2026-11.md` (lock `eaf6324d`, F1 `eb7d3427`, A1 `9d02c99c`,
sha256 `1c26d711…bc` at the time of writing). Written 2026-11-29 by CC#3 before any arm ran. Nothing here was
informed by a measured result: the only things run on the GPU so far are ComfyUI's own startup (to read
`/object_info`, no model loaded) and the CPU-only input-image script.

## Files

| File | What it is |
|---|---|
| `install_comfy.sh` | G4 install under `~/comfy-2026-11/`: ComfyUI `a277b5bf` (tag v0.46.0), CPython 3.13.18 from python-build-standalone 20261110 (tarball sha256 `50c774f6…37cc`, equal to the release's SHA256SUMS), torch 2.14.1+cu130 / torchvision 0.29.1+cu130 from download.pytorch.org/whl/cu130, v0.46.0 `requirements.txt`, ComfyUI-GGUF `6ea2651e`. Writes `pip-freeze.txt`. |
| `models.py` | File-table row -> ComfyUI folder and name; rows per arm. |
| `stage.py` | Re-hashes a pass's working copies on the rig against the lock table and links them into `ComfyUI/models/`. Appends every hash to a log. |
| `build_workflows.py` | Writes `workflows/<arm>.json` (API format) and `workflows/seed_paths.json`. Lists every place the graph differs from the bundled template, and why. |
| `prompts.json` | P1, P2, P3, the SD negative prompt, and the Anima template's negative prompt (A8 only). |
| `run_arm.py` | One cell: machine state, nvidia-smi logger at 200 ms, fresh ComfyUI, warm-up (seed +99) and three scored runs, s/image from `/prompt` POST to `execution_success`, outputs hashed, swap counters. |
| `inputs/` | `up-in-1024.png` and `cn-canny-1024.png`, made by `inputs/make_inputs.py` from a CC0 Wikimedia Commons photo (source URL, author and sha1 in the script). |

**Why Python 3.13.18 came as a tarball:** uv 0.13.0 on Tamanna lists 3.13.16 as its newest 3.13. The lock pins
3.13.18 (python-build-standalone 20261110), so the script uses that exact release build, checked against the
release's SHA256SUMS, rather than self-updating uv on the rig.

**Template version check:** `pip-freeze.txt` on Tamanna shows `comfyui-workflow-templates-json==0.1.137`, the
version G4 names.

## Found before any run (decided in lock amendment A2, 2026-11-30, pre-results)

Items 1 and 2 are settled by amendment A2 (a) and (b) in the lock: `-L` twins with `--disable-dynamic-vram` for the
fit-scored cells, and `--cache-none` for the A11-ESRGAN cell only. Item 4 is A2 (c). Item 3 was fixed by Mark on 2026-12-01 before Rushuna's first cell (see `../rushuna-2026-12-01/`).

1. **The fit signal G8 scores doesn't exist in v0.46.0's default mode.** ComfyUI v0.46.0 starts with "DynamicVRAM
   support detected and enabled" (comfy-aimdo). In that mode models load through `ModelPatcherDynamic`, which logs
   "Model X prepared for dynamic VRAM loading. N MB Staged." and streams weights that don't fit on demand. The
   "loaded completely" / "loaded partially" lines that G6 step 5 reports and G8 scores fit by are printed only by the
   older estimate-based loader (`ModelPatcher.load`, `comfy/model_patcher.py` L1116-1119), which runs with
   `--disable-dynamic-vram`. `--reserve-vram` still sets the budget in dynamic mode (`main.py` L82-83 passes it to
   aimdo as `simple_vram_headroom`), so the 8 GB and reduced-budget emulation still works; only the
   "completely/partially" read-out is missing. Affects: C1-C3 (A4a, A4a-R2/R4/R6), the 8 GB variants and A2-8G (the
   offload note), and the A4b-3060 / A12 load predictions.
2. **A11 ESRGAN has no seed.** Only the seed and filename prefix vary between runs (G4), so scored runs 2-4 would be
   served from ComfyUI's execution cache and time nothing. It needs either `--cache-none` for that cell or a cache
   clear between runs, which G4 doesn't name.
3. **Machine state on Rushuna (G6):** the Ollama system service is active and persistence mode is off. Both need
   sudo, which this session doesn't have.
4. **A11 is split into two cells,** `A11-ESRGAN` and `A11-SeedVR2`, each with its own fresh start, so each model
   cold-loads alone (G6 step 1).
