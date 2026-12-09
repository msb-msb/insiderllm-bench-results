# Video-gen pre-reg: harness (G11 items 4-5)

Pre-reg: `docs/candidates/video-gen-comfyui-3060-3090-2026-12.md` (NOT locked when this was written, 2026-12-07).
Written before any arm ran. Before the load test, the only things run on either rig were the install, ComfyUI
started `--cpu` to read `/object_info` (no model loaded, no GPU), and the staging re-hashes. The bands in G8 were
committed (`9039f67e`) before any of this touched a GPU.

## Files

| File | What it is |
|---|---|
| `install_video.sh` | G4 install under `~/video-2026-12/` (Tamanna: symlink to `/mnt/models/video-2026-12`, since nothing is written to Tamanna's `/`; Rushuna: on `/`, uv cache on the HDD). CPython 3.13.18 (the python-build-standalone 20261110 build the image-gen lock checked, reused from `~/comfy-2026-11/python`, version asserted), ComfyUI `4ff9e843` (v0.47.0), torch 2.14.1+cu130 / torchvision 0.29.1+cu130, v0.47.0 `requirements.txt`, ComfyUI-GGUF `6ea2651e`, ComfyUI-FramePackWrapper `a0eeaa69`, **diffusers 0.42.1** (see below). Writes `pip-freeze.txt`. |
| `models.py` | File-table row → ComfyUI folder and name; rows per arm; launch flags per arm (G5). |
| `stage.py` | Re-hashes a rig's copies (page cache dropped) against `../transfer/manifest.json` and links matches into `ComfyUI/models/`. Mismatches are reported, never linked or deleted. `--no-link` = re-hash only. |
| `build_workflows.py` | Writes `workflows/<arm>.json` (API format), `workflows/loadtest/<arm>.json` (reduced, G11 item 4) and `workflows/seed_paths.json`; with `--object-info` it checks every graph against the pinned stack. Its docstring lists every place a graph differs from its template, and why. |
| `prompts.json` | P-V, P-AN, NEG_AN, and the two template negatives verbatim (Wan, LTX). |
| `run_arm.py` | One arm: machine state (kernel, driver, persistence, compute apps, apt timers), nvidia-smi at 200 ms, RAM at 1 s, fresh ComfyUI with the arm's flags, warm-up + 3 scored (or one load-test run), seconds from `/prompt` POST to `execution_success`, 120 min run cap, clips hashed and smoke-checked with PyAV. |
| `run_loadtests.sh` | The load test for the rig it runs on. |
| `run_scored.sh` | The scored arms for the rig it runs on, in G7 order (D11: both rigs at once), each arm through `void_check.py` with one re-run on a void (G6); Cell B arms climb the `--reserve-vram` 2 → 3 → 4 ladder (D8). Rushuna waits for its Ollama service to be stopped. Status line per event in `~/video-2026-12/runs/STATUS`. |
| `void_check.py` | G6 void check per arm: errors (an OOM where completing is the question is a result), > 25% from the median, swap-in > 64 MiB, PCIe gate. |
| `inputs/` | `vid-in-1280x704.png`, `vid-in-832x480.png`, `vid-in-768x512.png`, made by `inputs/make_video_inputs.py` from the image-gen CC0 photo (sha1 checked). |

**Input hashes (sha256):** 1280×704 `285f77e9…eac19e0`, 832×480 `81e7e2dc…3dee49`, 768×512 `61f17e69…6d957`.

## Found while building (before any load, recorded in the pre-reg's F3)

1. **FramePackWrapper didn't import on the stack as pinned.** An unpinned install pulls diffusers 0.43.0
   (2026-11-12), which removed `diffusers.models.normalization.LayerNorm`; the wrapper (2026-01-13) imports it.
   diffusers 0.36.0 (the release before the wrapper's date) needs huggingface-hub < 2.0, which breaks v0.47.0's
   transformers 5.27 (needs hub ≥ 2.4). **0.42.1** is the newest release that has `LayerNorm` and accepts hub < 3.0.
   Both rigs: diffusers 0.42.1, huggingface-hub 2.6.0, transformers 5.27.0; freezes identical (113 packages).
2. **The LTX template's defaults aren't G5's numbers.** G5 calls 768×512 / 97 frames "template defaults"; in the
   template those are only `EmptyLTXVLatentVideo`'s stored values, overridden by a 16:9 0.9 MP ResolutionSelector
   (stage 1 at half size) and 5 s × 24 fps + 1 = 121 frames. The workflows use G5's numbers as written (stage 1
   768×512, stage 2 1536×1024, 97 frames), which is also what the G8 bands assume. For Mark to confirm at lock.
3. **The TI2V-5B template runs text-to-video** (its LoadImage is bypassed); G5 is I2V, so the image is connected.
4. **The FramePack example uses unpinned helper nodes** (VideoHelperSuite, essentials, KJNodes); they're replaced by
   native nodes with the same settings (build_workflows.py docstring).
5. **Tamanna's working copies** came from Miu's hash-verified mirror over gigabit (G4 said Rushuna's canonical store,
   whose link is 100 Mb/s); every copy is re-hashed on Tamanna's disk against the table before it's linked.
