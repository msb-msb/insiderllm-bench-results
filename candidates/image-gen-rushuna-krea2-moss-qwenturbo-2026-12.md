# Krea 2 Turbo, MOSS-Image and Qwen-Image-2.1-Turbo in ComfyUI on an RTX 3060 12 GB: seconds per image and peak VRAM (pre-registration)

Status: **LOCKED 2026-12-18T16:23:34-08:00** on Mark's go (G11.6), with ComfyUI v0.46.0 at commit
`a277b5bf213e8a44fa34817b7770b54f86ef4cea` (read from the install on Rushuna at lock: `git rev-parse HEAD`, tag v0.46.0, clean tree).
Before the lock only row 1 (the byteshape GGUF, D-b) had been downloaded, and nothing had been loaded or run. Changes after this
point are dated amendments or fill-ins at the end. Built from
`docs/bench-prereg-template.md`. Every pin below was read on 2026-12-18 from the public HF API (unauthenticated,
`?blobs=true` LFS pointers), `git ls-remote`, raw GitHub files and the Comfy-Org workflow-templates index. Machines are
named, never addressed.

**Why.** Mark, 2026-12-18: the photorealism page's 12 GB pick runs on exactly Rushuna's card, and the three newer open
models it doesn't cover yet (Krea 2 Turbo, MOSS-Image, Qwen-Image-2.1-Turbo) need measured 3060 rows before the page
can place them. Rushuna only: **Tamanna is reserved for Mistral 5 Nano.**

**Lineage.** Same harness, stack, prompt, seeds and protocol as the image-gen lock
(`image-gen-comfyui-3060-3090-2026-11.md`, run on Rushuna 2026-12-01), so the new rows sit directly beside that
record's 3060 figures. Bridge arm Z (G5) checks that the rig and stack still reproduce it.

## Decisions recorded 2026-12-18 (Mark), before lock

- **D-a: MOSS runs the native int8 file** (`moss_image_sft_int8_convrot`, the template's). Every published MOSS GGUF
  read on 2026-12-18 (unsloth, molbal, axiomofmind, nynefold) declares `general.architecture = moss_image`, which
  ComfyUI-GGUF `6ea2651e` (still its HEAD) rejects ("Unexpected architecture type": `IMG_ARCH_LIST` has no
  `moss_image`); leejet's has no metadata and the fallback `detect_arch` has no MOSS entry. unsloth's card points
  MOSS GGUFs at Unsloth Studio and stable-diffusion.cpp.
- **D-b: the Krea GGUF is byteshape's Q4_K_M** (4.93 bpw, 7.9 GB). It is downloaded to the canonical store **before
  lock** and checked with `scripts/vet_gguf.py` plus a full tensor listing compared with the official Krea 2 tensor
  set; results are appended as fill-in F1. unsloth publishes no Krea 2 GGUF. vantagewithai's (the most-downloaded) is
  excluded: every quant in that repo carries two tensors the official release doesn't have (`last.down.weight`,
  `last.up.weight`, 6144×6144 Q5_K) and undocumented `egg_*` keys describing a 6144×6144 one-channel array; see
  `docs/candidates/vantagewithai-krea2-gguf-egg-2026-12.md`.
- **D-c: ComfyUI stays on v0.46.0.** It already detects `krea2` and `moss_image`, and it's the stack behind every
  3060 figure on the photorealism page. Moving is an amendment.
- **D-d: arms are K-GG, M, Q-GG, Q-PE and Z. No int8 arms for Krea or Qwen Turbo** (K-I8 and Q-I8 are dropped, and
  so are file rows 2 and 9 and claims R-C1 and R-C2, which only K-I8 could test). Q-PE is Q-GG with Qwen Turbo's 9B
  prompt enhancer, as the template wires it. Z is the bridge run.
- **D-e: Mark stops Rushuna's Ollama** (`systemctl is-active ollama` = active on 2026-12-18). The launcher waits
  until it reports inactive, and the record notes the time. Mark restarts it after the last arm.
  At lock: `inactive` (InactiveEnterTimestamp, then time read: Fri 2026-12-18 17:05:49 UTC 2026-12-19T00:23:34Z).

## G1. Claims under test

| # | Claim | Source | Arm | Holds if … |
|---|---|---|---|---|
| R-C3 | Qwen-Image-2.1-Turbo GGUF: "`Q4_K_M` (4.20 GB) for most GPUs" | unsloth/Qwen-Image-2.1-Turbo-GGUF card | Q-GG | Q-GG completes and the transformer loads completely |
| R-C4 | Turbo models run at 8 steps, CFG 1 (Krea: card/template; Qwen: card "8 steps at CFG 1" with the shipped sigmas) | both cards; templates in G5 | K-*, Q-* | settings only; not scored |
| R-C5 | MOSS-Image-SFT card defaults: 50 steps, CFG 3; the ComfyUI template uses 25 steps, CFG 2.5 | OpenMOSS card; template `image_moss_image_t2i` | M | reported, not scored: we run the template (G5); M-50 is optional (G5) |

Licence lines (for the record and the page), each from the model's own page or licence file, read 2026-12-18:
- **Krea 2 Turbo:** Krea 2 Community License Agreement v.1 (June 22, 2026; linked from krea/Krea-2-Turbo, which is
  behind an auto-approved access gate; the PDF is public at the jsdelivr link in the card metadata). Commercial use of
  the model, derivatives or outputs only if company-wide annual revenue is under US$1,000,000 (s2.3), otherwise an
  Enterprise License; content filters required for any deployment (s4.2); AI disclosure where law or platform policy
  requires (s4.3).
- **MOSS-Image-SFT:** Apache-2.0 (OpenMOSS-Team/MOSS-Image-SFT card and repo metadata). Comfy-Org/MOSS-Image is
  Apache-2.0 too.
- **Qwen-Image-2.1-Turbo:** Qwen RESEARCH LICENSE AGREEMENT (release date September 20, 2026; LICENSE in
  Qwen/Qwen-Image-2.1-Turbo): "Non-Commercial" means research or evaluation only, and no commercial use without a
  separate licence from Qwen. unsloth's GGUF repo carries the same licence.

## G2. Questions

1. Seconds per 1024×1024 image on the 3060 for each arm, at fixed settings.
2. Peak VRAM, and whether each transformer loads **completely** or **partially** (ComfyUI log).
3. Does each 12 GB-class file set run on a 12 GB card without system-RAM OOM in 32 GB of RAM?
4. What does Qwen Turbo's prompt enhancer cost in seconds and VRAM on this card (Q-PE vs Q-GG)?
5. Is the rig still where it was on 2026-12-01 (arm Z vs the record's A7)?

## G3. Rig and state

- **Rushuna only:** RTX 3060 12 GB, i7-7700, 32 GB DDR4-2133, PCIe 3.0 x16; power limit 170 W and driver
  580.196.07, read 2026-12-18. `/` has 11 GB free; `/mnt/llmdata` 6.4 TB.
- State per `docs/bench-run-checklist.md` and the image-gen lock's G6: GPU at 1 MiB with no compute processes,
  persistence on, PCIe reaches 3.0 x16 under load, **no Ollama** (D-e), no other ComfyUI, free RAM and swap recorded.
- **Coordination:** the GPU must be idle and released by any other session; a GPU held by another session blocks
  every load test and arm. Nothing touches Tamanna.

## G4. Software and files

- **ComfyUI v0.46.0**, commit `a277b5bf213e8a44fa34817b7770b54f86ef4cea` (D-c), the existing install in
  `~/comfy-2026-11/` on Rushuna: CPython 3.13.18, torch 2.14.1+cu130, torchvision 0.29.1+cu130, as in its
  `pip-freeze.txt`. A fresh `pip freeze` goes in the record and any difference is reported.
- **ComfyUI-GGUF** `6ea2651e7df66d7585f6ffee804b20e92fb38b8a` (as installed; also its HEAD on 2026-12-18). Its
  `IMG_ARCH_LIST` includes `qwen_image`, which both pinned GGUFs declare.
- **Launch:** `python main.py --port 8188 --disable-auto-launch --preview-method none`, default VRAM mode, no
  attention overrides, as in the image-gen lock.
- **Vetting:** both GGUFs go through `scripts/vet_gguf.py` (`2a60aab1` for F1; `e3a68cd8`, which adds `--reference`, from the lock on) on the canonical copy before any load; result
  in the record (header read 2026-12-18: Krea `general.architecture = qwen_image`, 3 KV; Qwen Turbo `qwen_image`, 2 KV).
- **Store (invariant (ae), as in the video lock):** canonical copies to Rushuna's
  `/mnt/llmdata/LLM_repo/image-gen-2026-12/<publisher>/<repo>/<path>`, fetched on Rushuna from
  `resolve/<commit>/<path>` with no token (every row is ungated), hashed in-stream and again from disk with
  `docs/bench-results/video-gen-comfyui-2026-12/transfer/stream.py`; then mirrored to Miu's LLM_repo. Rushuna runs
  from the canonical copies, symlinked read-only into `models/`; every file is re-hashed before the first arm and
  after the last. Nothing is written to Rushuna's `/` except outputs and logs.
- **Same bytes as earlier files:** rows 4 and 11 are byte-identical to image-gen rows 27 and 31, and arm Z's files
  are image-gen rows 6, 14 and 23. Rushuna can't read Miu's disk, so they're fetched from HF at the pinned commits
  like every other row (same sha256), as the video lock did for its row 25.
- **Transfer tool:** `docs/bench-results/image-gen-rushuna-2026-12/transfer/stream.py`, a copy of the video-gen
  script with its paths switched to `image-gen-2026-12` (sha256 `950c29b7…a9bd`), with its own manifest
  (`0b478ef1…6c48`).

**File table (fixed at lock; read 2026-12-18 from the LFS pointers at these commits).**

| # | Arms | Publisher / repo @ commit | Path | Bytes | sha256 |
|---|---|---|---|---:|---|
| 1 | K-GG | byteshape/Krea-2-Turbo-GGUF @ `086f4b961740a430c8799cdf8441dc3bea57a47a` | `Krea-2-Turbo-Q4_K_M-4.93bpw.gguf` | 7,896,364,064 | `1b4ddd78579a2ebee4b1b5c7fddc179d5cc1c13f654ca640a502ded266152df0` |
| 2 | dropped (D-d) | ~~Comfy-Org/Krea-2 @ `588feaf955b08b9ac4723eeb751752ab045dba71` | `diffusion_models/krea2_turbo_int8_convrot.safetensors` | 13,492,686,496 | `8e4eeda70dd5037ab1ba2bef6b417f9f901e26093117cf397f741fc1fdaaf3f1`~~ |
| 3 | K-GG | Comfy-Org/Krea-2 @ `588feaf955b08b9ac4723eeb751752ab045dba71` | `text_encoders/qwen3vl_4b_fp8_scaled.safetensors` | 5,242,467,968 | `54bd5144df0bbc25dd6ccadfcb826b521445a1b06ae5a42570bdd2974ca87094` |
| 4 | K-GG | Comfy-Org/Krea-2 @ `588feaf955b08b9ac4723eeb751752ab045dba71` | `vae/qwen_image_vae.safetensors` | 253,806,246 | `a70580f0213e67967ee9c95f05bb400e8fb08307e017a924bf3441223e023d1f` (= image-gen #27) |
| 5 | M | Comfy-Org/MOSS-Image @ `2929efe3cdd506c0a430bcfca70a9a8d805cc095` | `diffusion_models/moss_image_sft_int8_convrot.safetensors` | 5,413,698,958 | `b4d1475bc7eeffd7b809e82ea13a1fba1fb85c4e18365af3813722faa5c0fe4f` |
| 6 | M | Comfy-Org/MOSS-Image @ `2929efe3cdd506c0a430bcfca70a9a8d805cc095` | `text_encoders/qwen3.5_9b_w4a8_gptq.safetensors` | 7,343,591,088 | `4cc6a1543ad2061806da46f35f90cadb4801dcba246c44782cf42ec0feb6407c` |
| 7 | M | Comfy-Org/MOSS-Image @ `2929efe3cdd506c0a430bcfca70a9a8d805cc095` | `vae/flux2-vae_small.safetensors` | 249,521,340 | `d8d52ba036475f5fb07c8b435e176d3d97ebfa82f0d1a1c317f9cc1e25bd013b` |
| 8 | Q-GG, Q-PE | unsloth/Qwen-Image-2.1-Turbo-GGUF @ `bd53e520a64472adaff780da0b2f2d7eb1605e30` | `qwen-image-2.1-turbo-Q4_K_M.gguf` | 4,199,565,120 | `8940e8b522af886e0c0f5afddf720e82dd223cb9a43580b5f61c4d740452ac20` |
| 9 | dropped (D-d) | ~~Comfy-Org/Qwen-Image-2.1 @ `aacf31a6d48e707f352ecba714cee0680da3479b` | `diffusion_models/qwen_image_2.1_turbo_int8_convrot.safetensors` | 7,256,787,829 | `8144a0182964aa8403ad6dbc011db837304167d235161b9aabaa8532e967314c`~~ |
| 10 | Q-GG, Q-PE | Comfy-Org/Qwen-Image-2.1 @ `aacf31a6d48e707f352ecba714cee0680da3479b` | `text_encoders/qwen3vl_8b_int8_convrot.safetensors` | 9,350,798,360 | `8bfd0f6e12abf2d2d697ecc888e5e90b0d6741d6708f05799f53afa560452e8f` |
| 11 | Q-GG, Q-PE | Comfy-Org/Qwen-Image-2.1 @ `aacf31a6d48e707f352ecba714cee0680da3479b` | `vae/qwen_image_2.1_vae_bf16.safetensors` | 675,509,688 | `bb21f7473051e1ac368515dd3f2e15cd44d7a11748ee8823e1ddca3e4876b7c9` (= image-gen #31) |
| 12 | Q-PE | Comfy-Org/Qwen-Image-2.1 @ `aacf31a6d48e707f352ecba714cee0680da3479b` | `text_encoders/qwen3.5_9b_qwen_image_2.1_pe_t2i_w4a8.safetensors` | 6,724,090,764 | `bdc244869e71e91f9e66638dd85872d8906ac26ce24ef9f32fecbc488e6bc708` |

Rows 1, 3-8 and 10-12: 47,349,413,596 B (47.3 GB). Arm Z adds three files, image-gen #6, #14 and #23, fetched
from Comfy-Org/Z-Image-Turbo @ `6fc90a3b1b653e935a0d175e260736de25b84df5` (`split_files/vae/ae.safetensors`,
`split_files/text_encoders/qwen_3_4b.safetensors`, `split_files/diffusion_models/z_image_turbo_bf16.safetensors`;
same sha256 as the image-gen lock), as transfer-manifest rows 13-15. Manifest total 68,039,566,432 B (68.0 GB), in
`docs/bench-results/image-gen-rushuna-2026-12/transfer/manifest.json`.

## G5. Arms

Every arm: 1024×1024, batch 1, prompt P1 (the image-gen lock's photoreal prompt), seeds as in G6. Settings come from
the ComfyUI template named in the row (Comfy-Org workflow_templates index, read 2026-12-18), minus any LoRA.

| Arm | Files | Settings | Template |
|---|---|---|---|
| **K-GG** Krea 2 Turbo, GGUF | #1 via `UnetLoaderGGUF` + #3 (CLIPLoader type `krea2`) + #4 | 8 steps, CFG 1, euler, simple; negative zeroed | `image_krea2_turbo_t2i`; its style LoRA (`krea2_darkbrush`, 0.8) is left out |
| **M** MOSS-Image-SFT, int8 | #5 + #6 (type `moss_image`) + #7 | 25 steps, CFG 2.5, er_sde, simple, EmptyFlux2LatentImage | `image_moss_image_t2i` |
| **M-50** (optional) | as M | the card's defaults: 50 steps, CFG 3; rest as M | card |
| **Q-GG** Qwen-Image-2.1-Turbo, GGUF | #8 via `UnetLoaderGGUF` + #10 (type `qwen_image`) + #11 | 8 steps by the template's ManualSigmas `1.0, 0.978453, 0.95418, 0.926626, 0.89508, 0.845148, 0.704534, 0.414568, 0`, euler, CFGGuider 1 | `image_qwen_image_2_1_turbo_t2i`, prompt enhancer left out |
| **Q-PE** Q-GG with the prompt enhancer | Q-GG + #12 (the w4a8 enhancer; the template loads the 9.5 GB int8 one, which can't share a 12 GB card) | as Q-GG; enhancer as the template wires it | as Q-GG, enhancer kept |
| **Z** bridge, Z-Image-Turbo | image-gen #23 + #14 + #6 | exactly image-gen A7 | `image_z_image_turbo` |

## G6. Per-arm protocol

As the image-gen lock's G6, unchanged: fresh ComfyUI start per arm; one warm-up at seed 20251125+99 (cold time
reported, not scored); three scored runs at seeds 20251125, +1, +2; seconds per image = `/prompt` POST to
`execution_success`, median of three; peak VRAM from `nvidia-smi -lms 200` over the scored runs; "loaded
completely/partially" lines reported; vmstat swap deltas (void if swap-in exceeds 64 MiB during scored runs); PNGs
hashed and smoke-checked. **Void rules:** crash, VRAM or system-RAM OOM, a scored run more than 25% from the median, or
the PCIe gate failing; one clean re-run, and a second failure is the result. An OOM is a result for G2 question 3.

## G7. Order

Z first (if it misses its band, stop and report before anything else runs), then K-GG, M, Q-GG, Q-PE (Mark's order at
the go, set before the lock; the draft had M last). M-50 only if Mark asks for it. All files are in place and re-hashed before Z.

## G8. Predictions (written 2026-12-18, before any download or run)

Bases: on this card in the image-gen record, Z-Image-Turbo (6B, 8 steps) took 19.4 s and FLUX.1 dev Q4_K_S (12B,
20 steps) about 3.8 s per step; byteshape quotes about 6 s end-to-end for K-GG on an RTX 5090. Bands are wide on
purpose. A prediction **hits** if the measured median falls inside its band.

| Arm | Seconds per image (3060) | Load | Basis |
|---|---|---|---|
| Z | 17.5-21.3 s (±10% of 19.4 s) | as image-gen A7 | same stack, files and settings |
| K-GG | 20-60 s | transformer **completely** (7.9 GB) | 12B, 8 steps at about 3-4 s/step plus decode |
| M | 50-180 s | completely (5.4 GB) | 5.1B, 25 steps × 2 passes at CFG 2.5 |
| M-50 | 2.0-2.4× M | completely | twice the steps, slightly higher CFG |
| Q-GG | 12-45 s | completely (4.2 GB) | 7B, 8 steps, CFG 1, GGUF dequant cost |
| Q-PE | Q-GG + 5-40 s | enhancer offloaded after use | one 9B w4a8 generation per prompt; low confidence |

- **R-C3 predicted to hold.**
- Peak MiB is reported for every arm and not scored.

## G9. What changes on the site for each outcome

- Measured rows go into `benchmarks.json` as firsthand rows (rig, ComfyUI v0.46.0, settings, median, peak) and into
  the photorealism page's 12 GB section, with the licence lines in G1. sdxl-vs and the Flux guide drop "not measured"
  for whichever models ran.
- An arm that fails to complete is reported as such on the page ("didn't run on a 12 GB card in our test").
- If Z misses its band, no new row ships until the drift is explained.
- MOSS's GGUF route stays "not in ComfyUI" on the pages unless ComfyUI-GGUF adds `moss_image`.

## G10. Limits

- One card, one tool build, one prompt, one seed set, one resolution. Not a quality comparison.
- Peak VRAM is what ComfyUI keeps resident, not the minimum.
- Rushuna's DDR4-2133 and PCIe 3.0 shape every offloading arm (Q-PE, and any arm that loads partially); cross-rig comparisons are directional.
- Template settings change between template releases; the template JSON used is committed with the harness.

## G11. Go conditions

1. D-a to D-e recorded above (done 2026-12-18); F1 (byteshape vet) appended; this file locked (sha256 in the commit message and a `.sha256` file)
   and added to the mirror's LOCKS allowlist.
2. Files transferred and verified (G4), both GGUFs vetted (byteshape's before lock, D-b).
3. **Load test before any scored arm** (template rule 3): every arm's files loaded to the loader node on the pinned
   stack and the results appended as a fill-in. A file that fails is reported, and swapping it is an amendment.
4. Harness (API-format workflows built from the named templates, launcher, void check) committed.
5. Rig state set (G3): Ollama stopped by Mark and confirmed inactive (D-e), GPU released, PCIe gate checked. Mark
   restarts Ollama after the last arm.
6. Mark's go.

## Fill-in F1 (D-b, before lock, 2026-12-18)

- **Transfer:** row 1 fetched on Rushuna by `transfer/stream.py canon --rows 1`, 17:07:17-17:15:39 UTC, 15.0 MiB/s,
  no resume; stream hash = disk hash = table sha256 `1b4ddd78…52df0`; canonical copy read-only at
  `/mnt/llmdata/LLM_repo/image-gen-2026-12/byteshape/Krea-2-Turbo-GGUF/Krea-2-Turbo-Q4_K_M-4.93bpw.gguf` with its
  `.sha256-verified` marker (log: `transfer/stream-rushuna-2026-12-18.log`).
- **vet_gguf.py** (`2a60aab1`, run with the ComfyUI venv's Python for its `gguf` package): GGUF v3, 3 keys, 430
  tensors, tensor data 27,360 → 7,896,364,064 = file size, **0 trailing bytes**, no chat template, hash matches;
  "nothing flagged" (`transfer/vet-byteshape-krea2-2026-12-18.txt`).
- **Tensor listing** (`transfer/byteshape-full-header.json`) against the official set (Comfy-Org
  `krea2_turbo_bf16.safetensors` @ `588feaf9` header, `egg/comfy-org-krea2_turbo_bf16-safetensors-header.json`):
  430 = 430, no name missing or added, every shape equal (GGUF dims reversed). KV keys are only
  `general.architecture = qwen_image`, `general.quantization_version = 2`, `general.file_type = 30`: no extra keys.
- Not loaded into anything; the loader-node load test stays a go condition (G11.3).

## Fill-in F2 (after the lock, before any file was loaded or any arm ran, 2026-12-18)

Harness choices where the lock was silent. None changes an arm, a file, a band or a rule.

- **Prompt rewriters.** Krea's and MOSS's templates also switch on a prompt rewriter by default (run on their own text
  encoder). G5 says every arm uses prompt P1 and the G8 bases contain no rewriter time, so K-GG and M send P1 straight
  to the text encoder. Only Q-PE runs a rewriter. A reader who runs those templates unchanged will wait longer.
- **Q-PE seed.** The enhancer's sampling seed is set to the run's seed, as well as the noise seed. With a fixed seed
  ComfyUI would cache the rewrite after the warm-up and the scored runs would time no enhancer. Each scored run
  therefore has its own rewritten prompt, and all of them are kept in the record.
- **M's negative prompt** is the template's own ("nsfw, worst quality, bad anatomy, watermark, jpeg artifact").
- **Load lines.** v0.46.0's DynamicVRAM loader prints "N MB Staged", not "loaded completely/partially", for native
  files (image-gen lock, A2 (a)). GGUF files still print the old line. So K-GG's and Q-GG's load predictions and R-C3
  can be scored, and M's can't from the log: M's load is reported as staged MB and peak VRAM, not scored.
- **Templates:** the installed templates (0.1.137) and the ones read for the lock have the same sampler settings; they
  differ only in the text-generation node (`TextGenerate` against `TextGenerateV2`), with the same values. The harness uses V2.
- **Transfer:** split into three `stream.py canon` processes with separate rows (3-8, 10-12, 13-15), same script and manifest.

## Fill-in F3 (go conditions, before any scored arm, 2026-12-18)

- **Transfer (G11.2):** all 13 rows on Rushuna's canonical store, stream hash = disk hash = table (finished 01:08:47 UTC
  2026-12-19); all 13 mirrored to Miu with verified markers, no partials left. Re-hashed on Rushuna before linking: 13 of 13
  match (`prep/rehash-before.jsonl`).
- **Vetting:** `vet_gguf.py` (`e3a68cd8`) with `--reference` against Comfy-Org's official bf16 headers: Krea 430/430 and
  Qwen Turbo 265/265 tensor names and shapes match, 0 trailing bytes, nothing flagged, for both.
- **Load test (G11.3):** every file of all five arms loaded to its loader node on the pinned stack, and every graph
  checked against `/object_info` with no problems (`prep/load-test.json`). No sampling was done.
- **Stack:** fresh `uv pip freeze` is identical to the 2026-12-01 one. **State:** Ollama `inactive`, GPU 1 MiB with no
  processes, persistence on, 170 W, swap 77 MiB already in use before the runs.
