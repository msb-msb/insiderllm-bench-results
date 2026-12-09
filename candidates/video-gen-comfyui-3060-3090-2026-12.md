# Video generation in ComfyUI on an RTX 3060 12 GB and an RTX 3090 24 GB: seconds per clip, peak VRAM and whether it runs at all (pre-registration)

**LOCKED on commit, 2026-12-07,** before any scored arm (Mark's decisions D1-D7 recorded 2026-12-04, D8-D11 2026-12-07; F1 filled 2026-12-04; files transferred and verified 2026-12-05, F2; rig state re-read after upgrades 2026-12-07, G3; harness, staging re-hash and load tests 2026-12-07, F3). Before lock, the only GPU use was the reduced G11 item 4 load tests and the V3-Q4 `--reserve-vram` diagnostic in F3; no scored arm has run. Written 2026-12-04 at the desk on Miu. When it was written, nothing had
been downloaded, installed or run for this pre-reg, and neither rig had been touched. Built from `docs/bench-prereg-template.md`. The pins in G4 were read
on 2026-12-04 from the public HF API (unauthenticated), GitHub (`git ls-remote`, raw files) and the ComfyUI
workflow-templates repo. Machines are named, never addressed.

**Decisions recorded 2026-12-04 (Mark), before lock:**
- **D1:** FramePack runs the original FramePackI2V_HY through kijai's ComfyUI wrapper (no F1).
- **D2:** The LTX-2.5 Q4_K_M GGUF is **unsloth's** (13.6 GB), not agosh's (thin provenance). **Every GGUF in the set is
  vetted with `scripts/vet_gguf.py` before any load**, and the results are recorded (G4, G11).
- **D3:** Mark is accepting the LTX-2.5 licence on HF. The five Lightricks sha256 are appended as fill-in F1 afterwards.
- **D4:** Rushuna V2-F is skipped.
- **D5:** ComfyUI **v0.47.0**, not v0.47.2. (For the record: the image-gen lock ran v0.46.0. v0.47.0 is the release
  the Rushuna quick-start ran on 2026-12-02.)
- **D6:** PyTorch 2.14.1+cu130, as in the image-gen record.
- **D7:** The fisherman photo is the input for every scored arm.
- **Canonical store:** model copies go to the **LLM_repo on Rushuna's `/mnt/llmdata`**, which Mark has confirmed is
  becoming canonical. Miu's LLM_repo is the mirror (G4).
- No staging or runs until insiderllm-a8 releases the rigs and Mark gives the go.

**Decisions recorded 2026-12-07 (Mark), at lock, after the load tests (F3):**
- **D8 (V3-Q4 on Rushuna, both cells):** **Cell A** runs V3-Q4 and V3-Q4-L at defaults, as G5 has them; an OOM scores
  V-C7 "overstates" per G1. **Cell B** runs the same two arms (V3-Q4-RV, V3-Q4-L-RV) with a pre-declared
  `--reserve-vram` ladder of **2 → 3 → 4 GB**; the smallest N that completes is scored, and if none does, that's the
  result. The ladder rules are in G5.
- **D9 (V3 settings):** keep 768×512 / 97 frames. G5 now calls them "our fixed settings"; the template's own 16:9
  0.9 MP / 121 frames are untested here. No band changes.
- **D10:** no trim; N = 3 scored runs for every arm on both rigs.
- **D11 (order):** Tamanna and Rushuna run at the same time, each on its own, not Tamanna first (G7). Each rig runs
  from a launcher in screen/tmux on the rig, writing locally, so the runs don't depend on Miu (Miu is upgraded and
  rebooted the night of 2026-12-07). The two rigs share nothing a timed path reads. **Rushuna's Ollama** service
  (`ollama serve`, no model loaded, 0 MiB) was running at lock; G3 says no Ollama, and stopping it needs Mark's sudo,
  so Rushuna's launcher waits until `systemctl is-active ollama` is no longer `active` before its first arm.
  **Voids** are checked by the launcher (`harness/run_scored.sh`, `41d5e28f`) after each arm (`harness/void_check.py`: a non-result error, a scored run more
  than 25% from the median, swap-in over 64 MiB, the PCIe gate), and a void arm is re-run once (G6).

**Lineage.** The image-gen lock (`image-gen-comfyui-3060-3090-2026-11.md`, `eaf6324d`) moved A10 video "to a later
session with its own lock" and left C12 open. This is that lock. It folds in the A10 arms suggested in
`image-gen-refresh-2026-12.md` and the parked anime arms in `anime-video-arms-proposal-2026-12.md` (V-AN1–V-AN4).
Two changes from those: HunyuanVideo 1.5 is dropped (not in scope for this run), and **MiniMax H3 is excluded.**
Its community licence grants nothing in the United States (LICENSE definitions 3 and 5, §V.4; research note
`video-models-wan22-minimax-h3-2026-12-02.md`), so we can't run it.

**Rig coordination.** The Qwen 4 session (insiderllm-a8, 2026-12-04) has Tamanna and Rushuna first. No transfer,
staging, load test or run for this lock starts until that session reports both rigs released *and* Mark gives the go.
Both rigs were released on 2026-12-04, and Mark gave the transfer go on 2026-12-05. A GPU held by another session
(Tamanna's for CC#2's MTP recheck during the transfer) still blocks every load and arm on that rig.

## G1. Claims under test (`local-ai-video-generation`, live version `e826bd71`, 2026-12-02)

Every claim has a tolerance or a pass rule fixed here. "Completes" means every warm-up and scored run finishes with
a saved clip, without a VRAM or system-RAM OOM and without a crash.

| # | Claim | Source (line) | Arm | Holds if … |
|---|---|---|---|---|
| V-C1 | Wan 2.2 TI2V-5B: a 5-second 720p clip "in under 9 minutes on a single consumer-grade GPU" (publisher; their script, 50 steps, RTX 4090 example) | L62, L354 | V1-P (3090) | V1-P median ≤ 540 s on the 3090. A miss is reported as "not on a 3090"; it doesn't refute a 4090 figure |
| V-C2 | TI2V-5B (GGUF) on 8 GB: "Likely, with offload"; ComfyUI docs: "should fit well on 8GB vram with the ComfyUI native offloading" | L183 | V1-8G | completes |
| V-C3 | TI2V-5B Q8 GGUF on 12 GB: "Yes" | L195 | V1-Q8 | completes |
| V-C4 | TI2V-5B: "a 12GB card is plausible in ComfyUI" | L66 | V1 (3060, fp16) | completes. Reported alongside V-C3, since L66 doesn't name a quant |
| V-C5 | A14B Q4/Q5 GGUF on 12 GB: "Yes, with text encoder in RAM"; "the cheapest way to run Wan's best open model" | L194, L66, L201 | V2-Q4 (3060) | completes |
| V-C6 | A14B Q8 GGUF on 24 GB: "Yes" | L219 | V2-Q8 (3090) | completes |
| V-C7 | LTX-2.5 Q4 GGUF on 12 GB: "Marginal" (the page's figure is agosh's 12.2 GB file; this lock runs unsloth's 13.6 GB Q4_K_M, D2, and the record says so) | L199 | V3-Q4-L (3060) | completes **and** the `-L` twin logs the LTX transformer as "loaded partially". Logged "loaded completely" = **understates** (it fits). OOM or not completing = **overstates**. If the line isn't printed on the pinned stack (checked at load test, G11), V-C7 is reported, not scored, and that's recorded before any run |
| V-C8 | LTX-2.5 int8 (21.5 GB) on 24 GB: "Yes, with the encoder offloaded" | L221 | V3-I8 (3090) | completes |
| V-C9 | AnimeGen-I2V Q4_K_M on 12 GB, arithmetic: "about 3 GiB" left, encoder in RAM; Q8_0 on 24 GB: "about 9.6 GiB" left | L294 | V4-Q4 (3060), V4-Q8 (3090) | each completes |
| V-C10 | Wan 2.2 I2V A14B "same as AnimeGen (same architecture)" | L295 | V2 vs V4 | V4 median within ±10% of V2's, same rig and quant |
| V-C11 | FramePack: "the minimal required GPU memory is 6GB" (publisher, for 60 s at 30 fps) | L296 | V5-6G (3060) | completes under the 6 GB emulation (G5). FramePack's working set doesn't grow with clip length (README), so a 5 s clip is a fair test of the memory claim, not of 60 s wall time |

**Reported, not scored** (no tolerance, decided here): FramePack's speed line (4090 at 1.5 s/frame with TeaCache;
"3060 laptop … 4x to 8x slower"), since a desktop 3060 isn't the laptop part; all peak-VRAM figures; the 3060/3090
ratio; L208/L209 (16 GB rows, no 16 GB card); L185 (A14B Q3 on 8 GB, community).

## G2. Questions

1. **Does it run?** For each model and card: does the clip complete, and does ComfyUI offload weights?
2. **Seconds per clip** at fixed settings, plus the cold first run (model load included).
3. **Peak VRAM and peak system RAM.** Rushuna has 32 GB of RAM, and several arms stage 25-30 GB of weights in it.
4. **What the 4-step LoRA buys:** A14B at 4 steps (Lightning) vs the publisher's 40 steps (3090 only).
5. **Fine-tune cost:** does AnimeGen-I2V run at the same speed as the Wan 2.2 base it's built on?
6. **3060 vs 3090 ratio,** reported only.

## G3. Machines and state each needs

- **Tamanna (3090):** RTX 3090 24 GB, Ryzen 7 5700X, 64 GB DDR4-3000, PCIe 4.0 x16. Power limit 420 W (default,
  record `4804b3d6`), persistence on (drop-in since 2026-11-23). Files on `/mnt/models` (731 GB free on 2026-12-05,
  after the five gated files were staged there; re-read before working copies go on).
  **Kernel, driver, persistence (read by this session 2026-12-07, after Mark's upgrade and reboot that morning):**
  kernel `7.0.0-48-generic`; NVIDIA driver **580.196.07** (`nvidia-driver-580` 580.196.07-0ubuntu0.26.04.1, the
  kernel module reports 580.196.07); persistence mode **Enabled** (`nvidia-persistenced` enabled and active, the
  2026-11-23 drop-in). `/` is at 95%: nothing is written there.
- **Rushuna (3060):** RTX 3060 12 GB, i7-7700, 32 GB DDR4-2133, PCIe 3.0 x16. Power limit re-read at the G6 check
  (170 W last recorded). **Kernel, driver, persistence (read by this session 2026-12-07, after Mark's upgrade and
  reboot that morning):** kernel `6.8.0-155-generic`; NVIDIA driver **580.196.07** (`nvidia-driver-580-server` /
  `nvidia-dkms-580-server` 580.196.07-0ubuntu0.24.04.1; was 580.173.02; the 550- and 570-server packages are also
  installed but not loaded, and the kernel module reports 580.196.07); persistence mode **Enabled**, newly
  (`nvidia-persistenced` with Tamanna's drop-in copied to
  `/etc/systemd/system/nvidia-persistenced.service.d/persistence.conf`, `--persistence-mode`; the unit is `static`
  and was active after the reboot). **LAN:** `eno1` ran at 100 Mb/s through the 2026-12-05 transfer because of a
  cable with a broken latch tab; Mark replaced it on 2026-12-07 and it reads 1000 Mb/s (the LAN only carries model
  copies and control here, never a timed path). `/` had 19 GB free (insiderllm-a8, 2026-12-04), so working copies go on the HDD
  (`/mnt/llmdata`) and are symlinked into `models/` (park-on-HDD pattern). Cold times include HDD reads; warm times
  don't.
- **State, both rigs** (`docs/bench-run-checklist.md`): GPU at idle baseline with no compute process; no Ollama, no
  other ComfyUI, no other session on the GPU; swap and free RAM recorded. Neither rig has sudo, so apt timers can't be
  held: the record notes them, as the image-gen record did. No sudo is needed for anything here.
- **Rig state is fixed from here:** the kernel, driver and persistence state above is the state the arms run on. Any
  change before the last arm (an unattended upgrade included) is recorded as an amendment before the next arm, and
  the G6 check re-reads all three on each rig before each pass.
- **Cross-rig limits:** CPU, DDR4 speed and PCIe differ. Every arm that offloads mixes card and platform, and the
  record says so on each such row (DDR4 confound).

## G4. Software and files

- **ComfyUI v0.47.0** (tag, D5), commit `4ff9e8438fef74e5953a852e9ce22b738f0c837a`. Its `requirements.txt` pins
  `comfyui-workflow-templates==0.11.123` (repo tag `v0.11.123`, `62cb4f85d34b0656b5c6a8ee1c2ea644ca44b2a2`) and
  `comfyui-frontend-package==1.59.15`. The three templates used here (`video_wan2_2_5B_ti2v`, `video_wan2_2_14B_i2v`,
  `video_ltx2_5_i2v`) have the same nodes, files and settings at 0.11.123 as at 0.11.125, apart from random seeds.
  The Rushuna quick-start ran v0.47.0 (master `82994d9c`, `comfyui_version.py` 0.47.0) on 2026-12-02. Any move after
  lock is a labelled amendment.
- **Python and PyTorch:** CPython 3.13.18 (uv-managed) and **torch 2.14.1+cu130 / torchvision 0.29.1+cu130**, as in the
  image-gen lock, so the two records share a stack. Both rigs run driver 580.196.07 (G3). Everything else comes from v0.47.0's
  `requirements.txt`; `pip freeze` per rig goes in the record. The lock pins named packages, not the full environment.
  Pinned by D6. A plain pip install now pulls 2.15.0+cu132 (quick-start), so the install pins the index and version.
- **Install:** fresh venv per rig under `~/video-2026-12/` (Rushuna: venv on `/`, about 7 GB; models on the HDD.
  Tamanna: `~/video-2026-12` is a symlink to `/mnt/models/video-2026-12`, so nothing lands on its `/`).
  `harness/install_video.sh`. **diffusers is pinned to 0.42.1** (F3): FramePackWrapper won't import with the 0.43.0
  an unpinned install pulls.
- **Custom nodes:**
  - city96/ComfyUI-GGUF @ `6ea2651e7df66d7585f6ffee804b20e92fb38b8a` (the image-gen pin; still HEAD on 2026-12-04).
    Its `IMG_ARCH_LIST` includes `wan` and `ltxv`. A 2 MB header read of every pinned GGUF shows
    `general.architecture` = `wan` (rows 2, 3, 7-10, 13-16) or `ltxv` (row 18). That's a metadata check, not a load
    test (G11), and not the vetting below.
- **GGUF vetting (D2):** `scripts/vet_gguf.py` at commit `2a60aab1` (file sha256
  `4a3b605d97a3c54c85b5cca8d3c92b3bc3e13535e632e7a746b7c6d62f606ef7`; the copy under `insiderllm-hugo/static/tools/` is
  identical). It needs the `gguf` package, installed in the harness venv and recorded in its freeze.
  - It runs on all 11 GGUFs (rows 2, 3, 7-10, 13-16, 18), on the canonical copy, after transfer and **before any
    load, including the load test**: `vet_gguf.py --no-template --compare-hash <table sha256> <file>`. The template
    text is printed in a second pass for the record. These are diffusion GGUFs, so a chat template is not expected,
    and any template found is itself reported.
  - Results go in the record: exit code, findings, trailing-bytes check and sha256, one JSON line per file
    (`vet-gguf-<date>.jsonl`), plus the full text output.
  - **Exit 1 (flagged) or 2 (unparseable):** that file is not loaded anywhere, and its arms wait for Mark's decision,
    recorded as an amendment before they run.
  - kijai/ComfyUI-FramePackWrapper @ `a0eeaa6993e835e158062cfa1c436a19ab332b2c` (2026-01-13, HEAD). The model folder is
    pre-filled, so its `snapshot_download` path is never taken; the single-file loader is used.
  - Everything else is native.
- **Launch:** `python main.py --port 8188 --disable-auto-launch --preview-method none`, default VRAM mode
  (DynamicVRAM on in v0.47.0). Extra flags only where G5 names them (`--reserve-vram 4` for V1-8G, `--reserve-vram 6`
  for V5-6G, and `--disable-dynamic-vram` for V3-Q4-L). The attention backend is read from the startup log.
- **Workflows:** one API-format JSON per arm, built from the named template and committed with the harness before any
  arm. Only the seed and filename prefix vary between repeats.
- **Inputs:** one CC0 photo, the image-gen source (Wilfredor, "Fisherman pulling a seine net…", Commons sha1
  `dc96a2efe9b46a7f85af814d690e2fae5208db05`), centre-cropped to each arm's aspect and Lanczos-resized to 1280×704,
  832×480 and 768×512 by a committed `make_video_inputs.py`. Hashes go in the harness README.

**Model files.**
- **Canonical copies** go to the **LLM_repo on Rushuna's `/mnt/llmdata`**, under
  `video-gen-2026-12/<publisher>/<repo>/<path>`, before any arm. Mark confirmed 2026-12-04 that this store is becoming
  canonical. **Miu's LLM_repo** (`Storage_Disk_1/LLM_repo`) holds the mirror.
- **Route (as run 2026-12-05; replaces the draft's Tamanna-streams-through-Miu route).** Three hops, each resumable
  and verified on its own, by `transfer/stream.py` at commit `2bf023ac` (sha256 `9a721f24…aabe2e`):
  - **Ungated rows (22, row 25 included) → canonical:** Rushuna fetches `resolve/<commit>/<path>` from HF itself,
    in tmux on Rushuna, over its own uplink (not through Miu), with an HTTP Range from the current `.part` size.
    A resumed response must be 206 with a Content-Range that matches the offset and the table size. Rushuna hashes
    the stream as it lands (seeded from the partial on resume), fsyncs, drops it from page cache and hashes it again
    from disk. No token is used.
  - **Gated rows (17, 19-22) → canonical:** Mark's `fetch_gated_ltx.sh` downloads them on Tamanna under his own HF
    login into `/mnt/models/video-gen-2026-12/staging` and checks them against F1 there (`sha256sum -c`). After the
    ungated set finished, so the two never shared Rushuna's 100 Mb/s LAN link, Miu piped them Tamanna → Rushuna
    (`stream.py push-staged`; Rushuna can't ssh to Tamanna), with the same stream and disk hashes on Rushuna.
  - **Canonical → Miu mirror:** only rows with a verified Rushuna marker, resumed the same way, hashed as they land
    and again from Miu's disk (`stream.py mirror`).
  - A file is renamed from `.part` and marked `.sha256-verified` (read-only) only when the stream hash, the disk hash
    and the size all equal the table. A `.part` is never deleted; one that fails the hash is kept as
    `.part.mismatch-<time>`. Nothing is written to Tamanna's `/` or Rushuna's `/`.
- **Working copies:**
  - **Tamanna** copies from Rushuna's canonical store, or from its hash-verified Miu mirror (as done 2026-12-07,
    over gigabit; F3), to `/mnt/models/video-gen-2026-12/repo` and re-hashes each file on Tamanna's disk against the
    table before it's linked. The five gated rows are hardlinks to Mark's staging copies (checked against F1). The
    copies are deleted after the run, after a same-day match against the canonical store.
  - **Rushuna** runs straight from its canonical copies, symlinked read-only (`chmod a-w`) into `models/`, so there's
    no second copy on the same disk. Every one of those files is re-hashed before the first Rushuna arm and after
    the last.
  - A copy that doesn't match is kept and reported, not deleted.
- **Invariant (ae)** in the open-threads file still names Miu's LLM_repo as canonical. The record cites the Rushuna
  path plus the sha256, and Mark updates the invariant's text.
- **Gated:** Lightricks/LTX-2.5 (rows 17, 19-22). The commit fixes the bytes, but the sha256 can't be read until Mark
  accepts the LTX-2.x Community License on HF (D3). It's then appended as fill-in **F1** before the transfer, and the
  table isn't edited. unsloth/LTX-2.5-GGUF (row 18's repo) re-hosts the audio VAE (row 21's name) ungated, with
  sha256 `c52733d3…37a5`. F1 records whether Lightricks' pointer matches it. Only Lightricks' bytes are used.
- **Row 25** (`clip_l`) has the same sha256 as image-gen row 7, already in Miu's LLM_repo. The draft planned to copy
  it from there. Rushuna can't read Miu's disk in the rig-side route, so it was fetched from HF at the pinned commit
  like the other ungated rows (same bytes, same sha256).
- **Same bytes, two names:** rows 11-12 (lightx2v Lightning Seko-V1, which the AnimeGen card loads) have the same
  sha256 as Comfy-Org's `wan2.2_i2v_lightx2v_4steps_lora_v1_{high,low}_noise.safetensors`, which the ComfyUI A14B
  template loads. One pair serves both.
- **Repo renames:** Comfy-Org's Wan and Hunyuan repacks now resolve as `Comfy-Org/Wan-2.2` and `Comfy-Org/Hunyuan-Video`.
  The table gives the resolved id.
- **Totals:** 27 files, **210,272,198,708 B (210.3 GB)**, all on Rushuna's `/mnt/llmdata` as canonical copies. The
  subset Rushuna's own arms use (no rows 9, 10, 15, 16, 17) is 127,122,047,364 B (127.1 GB). Miu's mirror had 2.0 TB
  free on 2026-12-04. Rushuna's `/mnt/llmdata` had **6.9 TB free** on 2026-12-05, before the transfer (read by this session). It must hold
  210.3 GB, and it's a go condition (G11).

**File table (fixed at lock; read 2026-12-04).** The sizes and sha256 come from the LFS pointers at each commit.

| # | Arms | Publisher / repo @ commit | Path | Bytes | sha256 |
|---|---|---|---|---:|---|
| 1 | V1 | Comfy-Org/Wan-2.2 @ `5df3a4a3ed0628002308022198249dbbbd045d09` | `split_files/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors` | 9,999,658,848 | `456f901338bd9eadbded3828b819109a9b68e8a525ca5cf8d0049a69fcfeca1e` |
| 2 | V1-Q8 | QuantStack/Wan2.2-TI2V-5B-GGUF @ `57437632ddd08bdcbd1508c866aa22e126ed51d2` | `Wan2.2-TI2V-5B-Q8_0.gguf` | 5,400,179,040 | `57bece983817ab2f957546683bb670f13be7d99022d45674840cd999a050ea8f` |
| 3 | V1-8G | QuantStack/Wan2.2-TI2V-5B-GGUF @ `57437632ddd08bdcbd1508c866aa22e126ed51d2` | `Wan2.2-TI2V-5B-Q4_K_M.gguf` | 3,433,116,000 | `95b19697b7f98e65b0a543640e9ca7b4dfec32e2a6e3731e8e10708be52655e2` |
| 4 | V1*,V2*,V4* | Comfy-Org/Wan-2.2 @ `5df3a4a3ed0628002308022198249dbbbd045d09` | `split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors` | 6,735,906,897 | `c3355d30191f1f066b26d93fba017ae9809dce6c627dda5f6a66eaa651204f68` |
| 5 | V1* | Comfy-Org/Wan-2.2 @ `5df3a4a3ed0628002308022198249dbbbd045d09` | `split_files/vae/wan2.2_vae.safetensors` | 1,409,400,960 | `e40321bd36b9709991dae2530eb4ac303dd168276980d3e9bc4b6e2b75fed156` |
| 6 | V2*,V4* | Comfy-Org/Wan-2.2 @ `5df3a4a3ed0628002308022198249dbbbd045d09` | `split_files/vae/wan_2.1_vae.safetensors` | 253,815,318 | `2fc39d31359a4b0a64f55876d8ff7fa8d780956ae2cb13463b0223e15148976b` |
| 7 | V2-Q4,V2-F | QuantStack/Wan2.2-I2V-A14B-GGUF @ `6c6717459277b9cd1f72579d78a0fd62a79e57dc` | `HighNoise/Wan2.2-I2V-A14B-HighNoise-Q4_K_M.gguf` | 9,651,728,896 | `836250abfaa3411694e2c9cf3a0cc18265329d5156d81aa116d5366b0f8f02e7` |
| 8 | V2-Q4,V2-F | QuantStack/Wan2.2-I2V-A14B-GGUF @ `6c6717459277b9cd1f72579d78a0fd62a79e57dc` | `LowNoise/Wan2.2-I2V-A14B-LowNoise-Q4_K_M.gguf` | 9,651,728,896 | `e2f98d834af009d035c6b0918268f2eba0aa8a63025ce942277e2384d40b0866` |
| 9 | V2-Q8 | QuantStack/Wan2.2-I2V-A14B-GGUF @ `6c6717459277b9cd1f72579d78a0fd62a79e57dc` | `HighNoise/Wan2.2-I2V-A14B-HighNoise-Q8_0.gguf` | 15,406,608,896 | `619a66032c28e1b27882dfccc0bf93e51edb1491e8d4e4c6f291726abe4de8aa` |
| 10 | V2-Q8 | QuantStack/Wan2.2-I2V-A14B-GGUF @ `6c6717459277b9cd1f72579d78a0fd62a79e57dc` | `LowNoise/Wan2.2-I2V-A14B-LowNoise-Q8_0.gguf` | 15,406,608,896 | `029c7adc74de4f7804905c5e4fb9335d0862cd2fc37191df526aeac13b64425e` |
| 11 | V2-Q4,V2-Q8,V4* | lightx2v/Wan2.2-Lightning @ `18bccf8884ec0a078eed79785eb4ef13ea16ce1e` | `Wan2.2-I2V-A14B-4steps-lora-rank64-Seko-V1/high_noise_model.safetensors` | 1,226,977,424 | `d176c808d6fc461999b68e321efcb7501b20b8c3797523ed0df14f7d1deff11e` |
| 12 | V2-Q4,V2-Q8,V4* | lightx2v/Wan2.2-Lightning @ `18bccf8884ec0a078eed79785eb4ef13ea16ce1e` | `Wan2.2-I2V-A14B-4steps-lora-rank64-Seko-V1/low_noise_model.safetensors` | 1,226,977,424 | `024f21de095bc8fad9809ded3e9e49a2e170dcf27075da8145ba7d60d8aab7f9` |
| 13 | V4-Q4 | NullpoLab/AnimeGen-I2V-GGUF @ `fa6e65aa71021f96cba36eda1979114b7495e562` | `I2V_high_noise_Q4_K_M.gguf` | 9,661,569,664 | `75faa2aee1b2a9a6d0dfd6b84524b7c0eaa0aaacee08706f98f358118f254c20` |
| 14 | V4-Q4 | NullpoLab/AnimeGen-I2V-GGUF @ `fa6e65aa71021f96cba36eda1979114b7495e562` | `I2V_low_noise_Q4_K_M.gguf` | 9,661,569,664 | `02c32e0ff47463344c7bfe0b4bda371405a25e41d112f1732ae58267b707bd69` |
| 15 | V4-Q8 | NullpoLab/AnimeGen-I2V-GGUF @ `fa6e65aa71021f96cba36eda1979114b7495e562` | `I2V_high_noise_Q8_0.gguf` | 15,416,449,664 | `22ea8522078d7192bada3524c3ee47ff60f55ddfc71d4ccf43eef454243db1c0` |
| 16 | V4-Q8 | NullpoLab/AnimeGen-I2V-GGUF @ `fa6e65aa71021f96cba36eda1979114b7495e562` | `I2V_low_noise_Q8_0.gguf` | 15,416,449,664 | `09e4373dc65d2d8aab34fc8ae0fae83558b53a974b8642e0fc99f99642fc1dd5` |
| 17 | V3-I8 | Lightricks/LTX-2.5 @ `69ecadd4932572caf956135d41cbcdbd697aa442` | `diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors` | 21,504,034,224 | gated: fill-in F1 (read from this commit's LFS pointer after the licence is accepted) |
| 18 | V3-Q4 | unsloth/LTX-2.5-GGUF @ `ac3c540c6025903784336e99b2dc179385c4c3b7` | `distilled/ltx-2.5-22b-distilled-Q4_K_M.gguf` | 13,584,703,872 | `ba40d53770314e69e88361661e55c6cc3b12a363646ba2ea53c8bcd459b66747` |
| 19 | V3* | Lightricks/LTX-2.5 @ `69ecadd4932572caf956135d41cbcdbd697aa442` | `text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors` | 15,372,969,374 | gated: fill-in F1 (read from this commit's LFS pointer after the licence is accepted) |
| 20 | V3* | Lightricks/LTX-2.5 @ `69ecadd4932572caf956135d41cbcdbd697aa442` | `vae/ltx-2.5-video-vae-bf16.safetensors` | 1,472,223,346 | gated: fill-in F1 (read from this commit's LFS pointer after the licence is accepted) |
| 21 | V3* | Lightricks/LTX-2.5 @ `69ecadd4932572caf956135d41cbcdbd697aa442` | `vae/ltx-2.5-audio-vae-bf16.safetensors` | 364,866,540 | gated: fill-in F1 (read from this commit's LFS pointer after the licence is accepted) |
| 22 | V3* | Lightricks/LTX-2.5 @ `69ecadd4932572caf956135d41cbcdbd697aa442` | `latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors` | 995,778,752 | gated: fill-in F1 (read from this commit's LFS pointer after the licence is accepted) |
| 23 | V5* | Kijai/HunyuanVideo_comfy @ `b0bb3f4f83cbdce6d2c11c6db7d527749ae75c05` | `FramePackI2V_HY_fp8_e4m3fn.safetensors` | 16,331,849,976 | `42e1a92cd497e6a94ba396f10e7fea016fa84cf626a93f0d55b0beb00a9971b0` |
| 24 | V5* | Comfy-Org/Hunyuan-Video @ `533a43813f01517d9e624f9e824a85bb94094120` | `split_files/text_encoders/llava_llama3_fp8_scaled.safetensors` | 9,091,392,483 | `2f0c3ad255c282cead3f078753af37d19099cafcfc8265bbbd511f133e7af250` |
| 25 | V5* | Comfy-Org/Hunyuan-Video @ `533a43813f01517d9e624f9e824a85bb94094120` | `split_files/text_encoders/clip_l.safetensors` | 246,144,152 | `660c6f5b1abae9dc498ac2d21e1347d2abdb0cf6c0c0c8576cd796491d9a6cdd` |
| 26 | V5* | Comfy-Org/Hunyuan-Video @ `533a43813f01517d9e624f9e824a85bb94094120` | `split_files/vae/hunyuan_video_vae_bf16.safetensors` | 492,984,198 | `e8f8553275406d84ccf22e7a47601650d8f98bdb8aa9ccfdd6506b57a9701aed` |
| 27 | V5* | Comfy-Org/sigclip_vision_384 @ `5421dab31229df19801c8e3af446b5a8bc71a3bc` | `sigclip_vision_patch14_384.safetensors` | 856,505,640 | `1fee501deabac72f0ed17610307d7131e3e9d1e838d0363aa3c2b97a6e03fb33` |
TOTAL 208,908,359,444

**Licences** (recorded, not a gate except H3): Wan 2.2, the QuantStack GGUFs, lightx2v, AnimeGen-I2V and its GGUF
are Apache 2.0. The LTX-2.x Community License is free under $10M revenue (gated). FramePack is Apache 2.0, and
Kijai's repack carries `license: other`, inheriting HunyuanVideo's. That licence excludes the EU/UK/South Korea, not
the US, so it's recorded but doesn't bar the run. The unsloth GGUF repo is `license: other` (LTX-2.x terms carry
over).

## G5. Arms and settings

Fixed for every arm: seed **20261204** (+1, +2 scored; +99 warm-up), batch 1, one clip per run. Settings come from
the named source, at the template tag or card commit in G4.

**Repetitions and what is held fixed (stated 2026-12-07, before lock):** every arm is **1 warm-up + 3 scored runs;
the score is the median of N = 3** (G6). The same four seeds are used for every arm on both rigs, and only the seed
and filename prefix change between an arm's runs. Each arm's **resolution, frame count, fps, step count and split,
sampler and scheduler, CFG/guidance, shift, prompt pair and input image** are the ones in its row below, fixed in its
committed API-format workflow (G4) before the first run. **Peak VRAM** is reported for every arm and scored for none
(G6 step 4, G8).

| Arm | Model and files (#) | Settings (source) | 3060 | 3090 | Claims |
|---|---|---|---|---|---|
| **V1 TI2V-5B fp16** | #1 + umt5 fp8 #4 + wan2.2 VAE #5 | I2V from `vid-in-1280x704.png`: 1280×704, 121 frames, 24 fps, 20 steps, CFG 5, uni_pc / simple, shift 8 (template `video_wan2_2_5B_ti2v`) | ✓ | ✓ | V-C4 |
| **V1-P publisher settings** | as V1 | as V1 but **50 steps, CFG 5, shift 5** (Wan2.2 `wan/configs/wan_ti2v_5B.py` @ `1ea34ff4`: steps 50, guide 5.0, shift 5.0, 121 frames, 24 fps) | — | ✓ | V-C1 |
| **V1-Q8** | QuantStack Q8_0 #2 (UnetLoaderGGUF) + #4 + #5 | as V1 | ✓ | — | V-C3 |
| **V1-8G** | QuantStack Q4_K_M #3 + #4 + #5 | as V1; ComfyUI started with `--reserve-vram 4` (≈8 GiB usable) | ✓ | — | V-C2 |
| **V2-Q4 A14B I2V, 4-step** | QuantStack Q4_K_M high #7 / low #8 + Lightning LoRAs #11/#12 (strength 1.0) + umt5 #4 + wan 2.1 VAE #6 | 832×480 from `vid-in-832x480.png`, 81 frames, 16 fps, 4 steps (high 0-2, low 2-4), CFG 1, euler / simple, **shift 3**, prompt pair P-AN. The graph is template `video_wan2_2_14B_i2v` with GGUF loaders. Resolution, frames, fps, shift and prompts follow the AnimeGen card, so V2 and V4 differ only in the experts (the template's 640×640 and shift 5 are not used) | ✓ | ✓ | V-C5, V-C10 |
| **V2-Q8** | Q8_0 #9/#10, else as V2-Q4 | as V2-Q4 | — | ✓ | V-C6 |
| **V2-F A14B, publisher steps** | #7/#8 + #4 + #6, **no LoRA** | as V2-Q4 but **40 steps (high 0-20, low 20-40), CFG 3.5, shift 5** (Wan2.2 `wan_i2v_A14B.py`: steps 40, guide (3.5, 3.5), shift 5.0, boundary 0.900; the boundary is approximated by the half-way split, as ComfyUI's two-sampler graph does) | — (skipped, D4) | ✓ | G2 Q4 |
| **V3-I8 LTX-2.5 distilled int8** | Lightricks int8 #17 + Gemma int8 encoder #19 + video VAE #20 + audio VAE #21 + x2 spatial upscaler #22 | I2V from `vid-in-768x512.png`, graph from template `video_ltx2_5_i2v` at **our fixed settings** (D9): 768×512, 97 frames, 24 fps (the template's own
16:9 0.9 MP / 121 frames are untested here); stage 1 euler_ancestral with the template's 8-step manual sigmas, CFG 1; x2 latent upscale; stage 2 with 3 manual sigmas; audio latent included. **The prompt enhancer (`TextGenerateLTX2Prompt`, Gemma 4 E2B) is bypassed**: the page says it adds 1-2 minutes, and its file isn't in G4 | — | ✓ | V-C8 |
| **V3-Q4** | unsloth Q4_K_M #18 (UnetLoaderGGUF), else as V3-I8 | as V3-I8 | ✓ | ✓ | (ratio) |
| **V3-Q4-L** | as V3-Q4 | as V3-Q4, with `--disable-dynamic-vram` so the loader prints "loaded completely/partially" (image-gen A2 precedent) | ✓ | — | V-C7 |
| **V3-Q4-RV** (Cell B, D8) | as V3-Q4 | as V3-Q4, ComfyUI started with `--reserve-vram N`, N from the ladder below | ✓ | — | (Cell B) |
| **V3-Q4-L-RV** (Cell B, D8) | as V3-Q4 | as V3-Q4-L (`--disable-dynamic-vram`) plus `--reserve-vram N`, N from the ladder below | ✓ | — | V-C7 (Cell B) |
| **V4-Q4 AnimeGen-I2V** | NullpoLab Q4_K_M high #13 / low #14 + #11/#12 + #4 + #6 | identical to V2-Q4 (AnimeGen card @ `6278659f`: Lightning Seko-V1 LoRAs, 4 steps, guidance 1.0, shift 3.0, 832×480, 16×5+1 = 81 frames, 16 fps, "Japanese anime style, " prefix, negative "3d, cg, photo, stop, wait") | ✓ | ✓ | V-C9, V-C10 |
| **V4-Q8** | Q8_0 #15/#16, else as V4-Q4 | as V4-Q4 | — | ✓ | V-C9 |
| **V5 FramePack (I2V_HY)** | Kijai `FramePackI2V_HY_fp8_e4m3fn` #23 + llava_llama3 fp8 #24 + clip_l #25 + HunyuanVideo VAE #26 + SigCLIP #27 | wrapper example `framepack_hv_example.json` defaults: base dtype bf16, quant fp8_e4m3fn, load to offload_device, sdpa; FramePackFindNearestBucket from `vid-in-832x480.png` (base 640); 30 steps, TeaCache on (0.15), CFG 1, guidance 10, shift 0, latent window 9, 5.0 s total, gpu_memory_preservation 6.0, unipc_bh1 | ✓ | ✓ | (speed, reported) |
| **V5-6G** | as V5 | as V5, with ComfyUI started `--reserve-vram 6` and **gpu_memory_preservation 12**. On a 12 GB card that keeps the wrapper from parking any transformer block on the GPU beyond what a 6 GB card would at the default 6, and the native encoders get a 6 GiB budget | ✓ | — | V-C11 |

**Cell B ladder (D8, written at lock).** Each Cell B arm runs on its own ladder, N = 2, then 3, then 4 GB:
1. Start a fresh ComfyUI at N and run the arm's full G6 protocol (warm-up + 3 scored).
2. If the warm-up or any scored run hits a VRAM OOM, stop the arm and go to step 1 at the next N. The failed rung's
   files are kept and reported.
3. The first N at which all four runs complete is the arm's N; its scored runs are the cell's result. No rung above
   it is run.
4. If N = 4 also OOMs, the result is "does not complete with up to 4 GB reserved". No further rung is added.
5. A non-OOM void (G6) re-runs the same rung once after a clean restart; a second void at that rung is the result
   for that rung, and the ladder goes on.
Cell A is untouched by this: V3-Q4 and V3-Q4-L at defaults are scored as G5/G6 have them, and an OOM there is the
result (V-C7 "overstates"; for V3-Q4, "does not complete" against its band).

**Why fp8 for FramePack.** Rushuna's 32 GB of RAM can't hold the 25.7 GB bf16 transformer plus a text encoder. The
fp8 single file (16.3 GB) with the fp8 llava encoder (9.1 GB) fits, so both rigs run the same files. lllyasviel's 6 GB
figure is for his own app with bf16 weights, and the record says so.

**Prompts** (committed with the harness):
- **P-V** (V1, V3, V5): "a fisherman pulls a seine net through the surf toward the beach, waves breaking around his
  legs, the camera holds steady". Negative: each template's default negative (Wan's standard Chinese negative for V1;
  LTX template default for V3); none for V5 (CFG 1).
- **P-AN** (V2, V4): "Japanese anime style, the fisherman pulls the net through the surf." Negative: "3d, cg, photo,
  stop, wait" (AnimeGen card). The input is the same photo for every arm (D7). These runs measure speed and memory,
  not anime quality.

**Not run.** MiniMax H3 (licence excludes the US). HunyuanVideo 1.5, SkyReels-V3, Kandinsky 5, Mochi and CogVideoX
are out of scope. FramePack-F1, because the pinned wrapper has no F1 sampler (D1). Wan A14B fp8_scaled and bf16.
RIFE and SeedVR2 post-processing (V-AN5), which goes to a later session.

## G6. Per-arm protocol

**Machine state** before the first arm and between passes: as G3, plus the PCIe link at rated gen/width under load
(Rushuna 3.0 x16, Tamanna 4.0 x16), read during the warm-up.

**Per arm:**
1. Fresh ComfyUI start per arm, so every arm cold-loads.
2. **Warm-up:** one run at seed +99. Its wall time is reported as *cold time* and isn't scored.
3. **Scored:** three runs at seeds 20261204, +1, +2. **Seconds per clip** is the wall time from the `/prompt` POST to
   the websocket `execution_success`, median of 3. Also reported: s/it per sampler stage from the progress output,
   and VAE decode time if logged.
4. **Peak VRAM:** `nvidia-smi --query-gpu=memory.used --format=csv -lms 200` across warm-up and scored runs. Peak during
   the scored runs in MiB, plus any "loaded completely/partially" lines and their MB.
5. **Peak system RAM:** used RAM sampled every 1 s (`free -b`), plus swap-in/out deltas (vmstat). A cell is **void** if
   swap-in exceeds 64 MiB during the scored runs (image-gen rule). Smaller activity is reported.
6. **Run cap:** any single run over **120 min** is stopped. The arm is recorded as "did not finish under the cap",
   which is a result, not a void.
7. **Outputs:** clips saved (`SaveVideo`, h264 mp4) and hashed. **Smoke check:** first, middle and last frames have
   mean pixel 5-250, and the mean absolute difference between first and last frame is > 1.0 (not a frozen clip).
   A failure voids quality, not timing, and is reported.

**Void rules:** crash; OOM in VRAM or system RAM (except where completing *is* the question, V-C2 to V-C9 and
V-C11, where OOM is the result); a scored run more than 25% from the median; PCIe gate fails; swap rule. A void arm
is re-run once after a clean restart. A second failure is the result.

## G7. Order

- **Tamanna first:** V1 → V1-P → V2-Q4 → V2-Q8 → V2-F → V4-Q4 → V4-Q8 → V3-I8 → V3-Q4 → V5. All files fit
  `/mnt/models` at once.
- **Then Rushuna:** V1 → V1-Q8 → V1-8G → V2-Q4 → V4-Q4 → V3-Q4 → V3-Q4-L → V3-Q4-RV → V3-Q4-L-RV → V5 → V5-6G.
  (D11: both rigs now run at the same time, each in this order; Cell B arms added by D8.) Staged on the HDD in passes if
  `/mnt/llmdata` free space requires it (re-read before each pass).
- **Rough wall time** (from the G8 band midpoints, warm-up + 3 scored, plus loads): Tamanna about 4-5 h, about half
  of it V2-F and V1-P; Rushuna about 8-10 h. Mark can trim repeats on the long Rushuna arms (D4).
- **Re-estimated from the revised G8 bands (2026-12-07):** warm-up + 3 scored at the band midpoints, plus restarts
  and loads. Tamanna about 6-7 h, half of it V2-F (about 3 h) and V1-P (about 1 h). Rushuna about 11-12 h. As
  written, N = 3 for every arm; a trim would be Mark's decision before lock, recorded at the top.

## G8. Predictions and scoring (bands written 2026-12-04; revised 2026-12-07 before any load or run)

**Revised 2026-12-07, before any load test and before any arm** (Mark: one-line basis per band, no band wider than
about 2.5× unless the basis can't support it, and those marked low confidence). The 2026-12-04 bands are in git at
`79e361b0`. A band prediction **hits** if the measured median (of 3 scored runs, G6) falls inside it; a ratio
prediction hits if the ratio of the two medians does.

**How the bands are built.** Transformer FLOPs per sampler pass come from the configs (Wan2.2 `wan/configs` @
`1ea34ff4`: TI2V-5B d 3072, 30 layers, FFN 14336, VAE stride 4×16×16, patch 1×2×2; A14B d 5120, 40 layers, FFN 13824,
VAE stride 4×8×8, patch 1×2×2): linear ≈ 2 × (6d² + 2·d·FFN) × layers per token, attention ≈ 4·T²·d × layers.
- **TI2V-5B at 1280×704×121:** 31×40×22 = 27,280 tokens, ≈ 0.51 PFLOP per pass, 2 passes per step (CFG 5).
- **A14B at 832×480×81:** 21×52×30 = 32,760 tokens, ≈ 1.66 PFLOP per pass, 1 pass per step at CFG 1.
- **LTX-2.5:** 13 latent frames, 4,992 tokens in stage 1 and 19,968 in stage 2. Its video/audio split isn't readable
  without a token (gated card), so about 16B of the 22B is assumed to be in the video stream.
- **Throughput comes from our image-gen records** (`image-gen-comfyui-2026-11`), FLUX.1-dev 12B at 1024² (≈ 74 TFLOP
  per step by the same count):
  - Tamanna A4b, 22.34 s for 20 steps, ≈ 65-70 TFLOPS effective. Attention at 27-33k tokens is taken at 45-60.
  - 3060/3090 time ratio: 2.62-2.81 across ten compute-bound cells (A2, A3, A4b, A4c, A4d, A5, A6-INT8, A7, A7b,
    A8), A4b included, which offloads on the 3060.
  - GGUF Q4_K_S/Q5_K_S cost 1.25×/1.39× FLUX fp8 on the 3090 (A4d, A4c vs A4b), 1.22×/1.36× on the 3060.
  - int8 convrot ran 2.33× faster than bf16 on the 3090 (A6).
  - The 8 GiB emulation cost 0-4% (A2-8G, A4d-8G, A5-8G, A6-INT8-8G, A7-8G).
- **Fixed costs** (text encode, model swaps, VAE decode) are estimated per arm and named in the basis.

| Arm / claim | 3060 band | 3090 band | Conf. | Signal | Basis (one line) |
|---|---|---|---|---|---|
| V1 TI2V-5B fp16, 20 steps | **800-1,800 s**; completes (**V-C4 holds**) | **300-600 s** | medium | wall time | 3090: 20 × 1.02 PFLOP at 50-70 TFLOPS = 290-410 s + 40-90 s VAE decode (121 frames at 720p) + TE. 3060: × 2.65-2.95 (image-gen ratio plus partial offload of a 10 GB transformer over PCIe 3), VAE decode tiled |
| V1-P, 50 steps, shift 5 | — | **700-1,300 s**; **V-C1 (≤ 540 s) predicted to miss** | medium | wall time | 50 × 14.6-20.4 s per step + fixed. The publisher's ≤ 540 s is a 4090, about 2× a 3090 in bf16 tensor throughput |
| V1-Q8 | **900-2,100 s**; **V-C3 holds** | — | medium | wall time | V1 (3060) × 1.0-1.3: Q8_0 dequant (cheaper than the image-gen K-quants' 1.22-1.36×) against the fp16 arm's offload; 5.4 GB fits |
| V1-8G (Q4_K_M, 8 GiB) | completes, **V-C2 holds**; **0.95-1.35× V1-Q8** | — | medium | completion; ratio | image-gen 8 GiB emulation cost 0-4%; Q4_K_M vs Q8_0 dequant plus more VAE tiling under 8 GiB |
| V2-Q4, 4-step | **330-750 s**; **V-C5 holds** | **120-260 s** | 3060 **low**, 3090 medium | wall time | 3090: 4 × 1.66 PFLOP, linear at the image-gen GGUF 1.25× plus on-the-fly LoRA = 110-180 s + expert/TE swaps (19.3 + 6.7 GB > 24 GB) + VAE. 3060: × 2.65-3.0; low because 32 GB RAM must stage 26 GB of experts + encoder |
| V2-Q8 | — | **0.85-1.12× V2-Q4**; **V-C6 holds** | medium | ratio of medians | Q8_0 dequant cheaper than Q4_K_M; 2 × 15.4 GB experts can't both stay resident, so two loads per run (≈ 5-12 s) |
| V2-F, 40 steps, CFG 3.5 | — | **2,000-3,400 s** | medium | wall time | 80 passes (40 steps × CFG) × 26-40 s per pass (V2-Q4's per-pass cost without the LoRA) + fixed |
| V4 vs V2 (V-C10) | V4-Q4 within ±10% of V2-Q4 | V4-Q4 ±10% of V2-Q4; V4-Q8 ±10% of V2-Q8 | high | ratio of medians | same A14B architecture, quant, LoRAs and settings; only the weights differ |
| V4-Q4 / V4-Q8 completes (V-C9) | **holds** | **holds** | high | completion | same file sizes as V2-Q4 / V2-Q8 |
| V3-I8 LTX int8 | — | **60-150 s**; **V-C8 holds** | **low** | wall time | 3.2 PFLOP linear at int8 (≥ 2.3× bf16, A6) + 1.1 PFLOP attention = 36-51 s sampling + TE/transformer swap (36.9 GB > 24 GB) + VAE decode at 1536×1024. Low: video/audio split assumed |
| V3-Q4 | **300-750 s**; completes | **1.3-2.3× V3-I8** | **low** | wall time; ratio | Q4_K_M linear ≈ 2.9× int8 (1.25 × 2.33), attention unchanged, less swapping on the 3090. 3060: × 2.7-3.0 plus partial offload of 13.6 GB and tiled decode. Low: split assumed, and 29 GB of weights in 32 GB RAM may page from the HDD |
| V3-Q4-L (V-C7) | **"loaded partially" → V-C7 holds** | — | high | ComfyUI loader line | 13.6 GB file ≈ 12.65 GiB, more than the whole card |
| Cell B V3-Q4-RV / V3-Q4-L-RV (D8) | no new band: the V3-Q4 3060 band and the V-C7 signal above are applied to the ladder's N and reported as "with `--reserve-vram N`" | — | — | as above | added at lock after the F3 load test; bands unchanged (D9) |
| V5 FramePack | **1,000-2,300 s** | **380-760 s** | medium | wall time | 4090 1.5 s/frame with TeaCache (README), about 120-150 frames; 3090 1.9-2.3× slower, +10-20% for fp8 → bf16 casts (no fp8 matmul on Ampere). 3060: × 2.65-2.95 + ≈ 10 GB of blocks streamed per pass over PCIe 3 |
| V5-6G (V-C11) | completes, **holds**; **1.0-1.35× V5 (3060)** | — | medium | completion; ratio | preservation 12 streams about 6 GB more per pass (≈ 30-60 s per clip with TeaCache skips); the llava encoder is partly offloaded under 6 GiB, once per run |

**Peak system RAM (reported, one prediction):** Rushuna V3-Q4 peaks at ≥ 26 GiB used (13.6 + 15.4 GB of weights
staged, plus VAEs). **3090/3060 ratio (reported only):** 2.5-3.1× where neither card offloads weights (image-gen
2.62-2.81); up to 3.5× where the 3060 does.

**Reported for every arm, not scored:** peak VRAM in MiB over the scored runs (G6 step 4), the "loaded
completely/partially" lines, cold (warm-up) time, s/it per sampler stage, VAE decode time if logged, peak system
RAM and swap deltas.

## G9. What changes on the site for each outcome

- Each prediction is scored hit or miss in the record, with no rescoring. Each V-C claim holds or fails against its
  cell.
- **Holds:** the tier-table row gains the measured figure and a link to the record, e.g. "Yes: measured on our 3060,
  N min per 5 s clip". The "None of these figures is measured on our cards yet" line (L290) and the
  "We're scheduling a measured run" line (L358) are replaced by the results.
- **Fails:** the row is corrected, with an Updated line naming the original wording.
- **V-C1 miss:** the page keeps the publisher figure as the publisher's, and adds our 3090 time next to it.
- **V-C7:** "Marginal" stays (holds), becomes "Yes" (understates) or becomes "No, not at 12 GB" (overstates).
- **`benchmarks.json`:** video rows need a seconds-per-clip unit that the schema doesn't have yet. Mark decides the
  schema change before any row is added. Until then the page links the record directly.
- **Page edits ship only on Mark's approval,** as always. Nothing in this lock edits a page.

## G10. Limits stated in advance

- One build of one tool (ComfyUI v0.47.0, default DynamicVRAM, ComfyUI-GGUF for GGUF). Kijai's WanVideoWrapper,
  Wan2GP, SwarmUI or the publishers' own scripts give different speed and memory.
- Peak VRAM is what ComfyUI chooses to keep resident, not a minimum. The 8 GB and 6 GB arms emulate a memory budget,
  not a smaller card's bandwidth or compute.
- One input, one prompt per family, three seeds. This is not a quality comparison, and the smoke check only rules out
  broken output. No claim about anime quality comes from V4.
- The 4-step arms use a distillation LoRA. Their times are not "Wan 2.2 speed" without that label. V2-F is the
  publisher-steps reference.
- V1-P tests the publisher's step count on a 3090 through ComfyUI, not the publisher's script on a 4090.
- FramePack runs Kijai's fp8 repack through the wrapper, not lllyasviel's app with bf16 weights, and the original
  model, not F1.
- Cold times on Rushuna include HDD reads.
- Cross-rig ratios mix card and platform.

## G11. Go conditions

1. **Lock:** Mark's decisions D1-D7 are recorded at the top (done 2026-12-04). Every "at lock" field is filled. The file is locked,
   with its sha256 in the commit message and `.sha256`, and it's added to the mirror's LOCKS allowlist.
2. **F1:** Mark accepts the LTX-2.x licence on HF. The five Lightricks sha256 (rows 17, 19-22) are read from the
   pointers at `69ecadd4` and appended as F1 before any transfer. If the repo has moved, the pinned commit still
   fixes the bytes.
3. **Files:** Rushuna's `/mnt/llmdata` free space is read and holds 210.3 GB. All 27 files are in the canonical store
   with the stream and disk hashes at each hop all equal to the table (G4 route as run; row 25 fetched from HF, not copied
   from Miu). Nothing runs during another session's transfer or run.
3a. **GGUF vetting:** `vet_gguf.py` has run on all 11 GGUFs, clean (exit 0, sha256 equal to the table), with the
    results committed, before any GGUF is loaded anywhere. That includes the load test. A flagged file follows the
    G4 rule.
4. **Load test (template rule 3), on each rig, before any scored arm:** every pinned file is loaded to its loader node
   on the pinned stack. That covers both GGUF architectures through ComfyUI-GGUF, the int8 convrot files, and the
   FramePack single file through the wrapper. The check also confirms that `--disable-dynamic-vram` prints the
   "loaded completely/partially" line for the LTX transformer (V-C7's signal) and that `SaveVideo` writes a playable
   mp4. A failure becomes an amendment or a dropped arm, decided before any scored run.
5. **Harness committed:** workflows, `run_arm.py`, `make_video_inputs.py`, inputs and prompts, before the first arm.
6. **Rigs:** the Qwen 4 session (insiderllm-a8) has reported Tamanna and Rushuna released, no other session holds a
   GPU, and Mark gives the go. No transfer or staging happens before this either.
7. **Amendments** (A1, A2, …) are appended before the affected arm runs, and results never justify one.

## Fill-ins and amendments

**F1 (fill-in, 2026-12-04 10:49 PST, before any transfer and before any run).** Mark accepted the LTX-2.x Community License on
Lightricks/LTX-2.5. He read the LFS pointers himself, under his own HF login, at the pinned commit
`69ecadd4932572caf956135d41cbcdbd697aa442`, using the tree API (metadata only, no weights; script
`ltx_f1.py`). This session didn't use any token. All five sizes equal the file table.

| # | Path | Bytes | sha256 |
|---|---|---:|---|
| 17 | `diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors` | 21,504,034,224 | `c4279eeff115cbeaca494bd2183e7d768c38fe85a184dc6afbb7159157c44334` |
| 19 | `text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors` | 15,372,969,374 | `6ce688a0aa98a5fa36a9f1e6c3f42152a498cc2b53ee8c15674c64244f91487f` |
| 20 | `vae/ltx-2.5-video-vae-bf16.safetensors` | 1,472,223,346 | `847e14ca7f3355debca0cea4eaa24ac0fbcdf0061da054ac89ca638a869ddba3` |
| 21 | `vae/ltx-2.5-audio-vae-bf16.safetensors` | 364,866,540 | `c52733d37f6a7fb7949c3dc0fb468c6cb2169e4d836983a73babb9f0d54837a5` |
| 22 | `latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors` | 995,778,752 | `eb5a71fe4068ee87ccdb1c3aa635e547ca76bd2d30ae20ae889f2c325c0677e8` |

- **Cross-check (G4):** row 21 has the same sha256 as unsloth/LTX-2.5-GGUF's ungated `vae/ltx-2.5-audio-vae-bf16.safetensors`
  (@ `ac3c540c`, `c52733d3…37a5`). Only Lightricks' bytes are used.
- **Transfers need Mark's login.** The Lightricks files are gated, so they can't be fetched without a token. This
  session won't use stored tokens. Mark runs the five Lightricks fetches himself, or authorises the method,
  before G11 item 3.
- The file table above is left unedited. These rows are the sha256 for its "gated: fill-in F1" cells.

**F2 (fill-in, 2026-12-07, before lock and before any load or run). Transfer, re-verification after the rig upgrades,
GGUF vetting.** Record files are in `docs/bench-results/video-gen-comfyui-2026-12/transfer/` (Rushuna's under
`rushuna/`). Times are PST; Rushuna's own logs are in UTC.

| Hop (G4 route as run) | Rows | When | Result |
|---|---:|---|---|
| HF → Rushuna canonical (`stream.py canon`, tmux on Rushuna) | 22 ungated | 2026-12-05 11:24-16:30 | 22/22 verified (stream = disk = table); 15 read timeouts, each resumed from its `.part` |
| Tamanna staging (Mark's `fetch_gated_ltx.sh`, `sha256sum -c` vs F1: 5/5) → Rushuna canonical (`push-staged`) | 5 gated | 2026-12-05 16:30-17:34 | 5/5 verified; no interruptions |
| Rushuna canonical → Miu mirror (`mirror`) | 27 | 2026-12-05 17:34-22:58 | 27/27 verified; no interruptions |

- **Resume test before the run** (2026-12-05, row 6, 253,815,318 B): the canonical download was SIGKILLed at
  99,614,720 B and the rerun resumed there; the mirror copy was SIGKILLed at 77,594,624 B and resumed. Both ended with
  stream = disk = table sha256 (commit `2bf023ac`).
- **Known logging gap:** a resume inside the same process (after a timeout) isn't written to the marker's
  `resumed_at` field, so canonical markers show `resumed_at=[]` even for rows that resumed. The interruptions are in
  `stream-rushuna-2026-12-05.log`. Both hashes cover the whole file either way.
  **Fixed 2026-12-07** (stream.py sha256 `99c12217…f8c3`): every attempt that starts past byte 0 is now recorded,
  including a retry inside the process. Tested offline with a simulated timeout at 2,000,000 B: `resumed_at=[2000000]`,
  stream = disk = expected sha256. The 2026-12-05 markers are left as written; the log is the record of those
  resumes.
- **After Mark's upgrades and reboots (2026-12-07 morning; G3 has the new kernel, driver and persistence state):**
  all 27 canonical files re-hashed from Rushuna's disk equal the table (`sha256sum -c`, rc 0,
  `rushuna/rehash-canonical-2026-12-07.txt`); all 27 markers name the table sha256, all 27 files are still read-only
  and their sizes equal the table (`rushuna/markers-2026-12-07.txt`). The five staged gated files on Tamanna re-hash
  equal to F1 (`tamanna-staging-rehash-2026-12-07.txt`). Miu's mirror wasn't re-hashed (Miu wasn't rebooted).
- **GGUF vetting (G4, G11 3a), 2026-12-07, on the canonical copies on Rushuna:** `vet_gguf.py` (sha256
  `4a3b605d…606ef7`, equal to the G4 pin) via `vet_all.py` (sha256 `b0c5f322…336d9357`). Pass 1
  `--no-template --compare-hash <table sha256>`, pass 2 `--no-hash` for the template text. **All 11 exit 0:**
  sha256 equal to the table, 0 trailing bytes after the last tensor, no chat template in any file,
  `general.architecture` = `wan` (rows 2, 3, 7-10, 13-16) or `ltxv` (row 18). Results in
  `rushuna/vet-gguf-2026-12-07.jsonl` and `.txt`.
- **Deviation from G4's wording:** the ComfyUI harness venv doesn't exist yet, so `gguf` came from a vet-only venv at
  `/mnt/llmdata/transfer/vet-venv` (CPython 3.12.3, gguf 0.19.0; freeze in `rushuna/vet-venv-freeze-2026-12-07.txt`),
  not the harness venv. vet_gguf uses only gguf's constants (value types, quant block sizes).

**F3 (fill-in, 2026-12-07, before lock and before any scored run). Harness, stack, load test.** Harness committed at
`16dd46ac` (`docs/bench-results/video-gen-comfyui-2026-12/harness/`, README lists every file). The G8 bands were
committed at `9039f67e`, before anything here touched a GPU.
- **Stack, both rigs, identical freezes (113 packages):** ComfyUI `4ff9e843` (v0.47.0), CPython 3.13.18 (the image-gen
  python-build-standalone build, reused), torch 2.14.1+cu130 / torchvision 0.29.1+cu130, comfyui-workflow-templates
  0.11.123, frontend 1.59.15, ComfyUI-GGUF `6ea2651e`, FramePackWrapper `a0eeaa69`, gguf 0.19.0, av 19.0.2.
- **diffusers pinned to 0.42.1 (not in the draft):** an unpinned install pulls 0.43.0, which removed
  `diffusers.models.normalization.LayerNorm`; the wrapper imports it and failed to load. 0.36.0-0.39.0 need
  huggingface-hub < 2.0, which breaks v0.47.0's transformers 5.27. 0.42.1 is the newest release with `LayerNorm`
  that accepts hub < 3.0 (huggingface-hub 2.6.0, transformers 5.27.0).
- **Workflows:** 13 arm graphs + 12 load-test graphs, built by `build_workflows.py` and validated against the pinned
  stack's `/object_info`. Differences from the templates, all listed in its docstring: the TI2V template's
  LoadImage is bypassed (it runs T2V), so the image is connected for G5's I2V; the A14B lightning switch is resolved
  by hand; the FramePack example's unpinned helper nodes (VideoHelperSuite, essentials, KJNodes) are replaced by
  native nodes with the same settings, and its end frame = start frame is kept.
- **Resolved at lock by D9:** **For Mark at lock (G5 wording, V3):** G5 calls 768×512 / 97 frames the LTX template's defaults. They aren't: the
  template's inputs are a 16:9 0.9 MP ResolutionSelector and 5 s (121 frames), and 768/512/97 are only
  EmptyLTXVLatentVideo's stored values. The workflows run G5's numbers as written (stage 1 768×512, stage 2
  1536×1024, 97 frames), which is what the G8 V3 bands assume. Either keep them and fix the word "defaults", or
  switch V3 to the template's real defaults and re-derive the V3 bands before lock.
- **Working copies:** Tamanna's ungated rows came from Miu's hash-verified mirror over gigabit (G4 amended wording);
  25/25 re-hash equal to the table on Tamanna's disk. Rushuna runs its 22 canonical rows in place, read-only;
  22/22 re-hash equal to the table.
- **Rushuna load test (G11 item 4), 2026-12-07, reduced graphs, one run each, nothing scored:** V1, V1-Q8, V1-8G,
  V2-Q4, V4-Q4, V5, V5-6G: every file loads, and each saves a playable h264 mp4 that passes the G6 smoke check.
  **V3-Q4 and V3-Q4-L run out of VRAM in sampling** even at the reduced size (384×256 → 768×512, 25 frames):
  ComfyUI puts 10.5 GB of the 13.6 GB LTX Q4 transformer on the card ("loaded partially; 10470.95 MB loaded,
  2750.99 MB offloaded"), leaving about 1 GB, and the first 576 MiB activation fails. GGUF models go through the
  classic loader even with DynamicVRAM on, so the "loaded partially" line prints without `-L` too.
  **Diagnostic (not scored):** the same reduced graph with `--reserve-vram 2` or `3` completes (playable clip with
  its audio stream, smoke OK), and the transformer still logs "loaded partially" (8.8 GB / 4.4 GB offloaded at 2).
  **Resolved at lock by D8 (both cells).** **Decision for Mark before lock (G11 item 4: a failure becomes an amendment or a dropped arm):** (a) run V3-Q4 and
  V3-Q4-L on Rushuna with `--reserve-vram N` (named N), with V-C7 scored on that and the record saying a flag was
  needed; or (b) keep default settings and score the OOM as the result (V-C7 "overstates" as written in G1); or
  (c) both, as two cells. A full-size run may need more than the reduced graph's headroom.
- **Tamanna load test (G11 item 4), 2026-12-07, after CC#2 released the GPU (7 MiB, no compute apps), reduced
  graphs, one run each, nothing scored:** V1, V2-Q4, V2-Q8, V2-F, V4-Q4, V4-Q8, V3-I8, V3-Q4, V5 all load every
  file, and each saves a playable h264 mp4 that passes the G6 smoke check. Both V3 clips carry their audio stream.
  On the 3090 the LTX Q4 transformer logs "loaded completely" (13,222 MB). V1-P uses the same files and graph as V1
  (50 steps, shift 5), so V1's run covers its load. Records: `docs/bench-results/video-gen-comfyui-2026-12/
  loadtest-tamanna-2026-12-07/`, Rushuna's in `loadtest-rushuna-2026-12-07/`.
