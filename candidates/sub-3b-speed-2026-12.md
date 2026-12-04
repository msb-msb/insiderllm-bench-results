# Sub-3B speed run: CPU, GTX 1650 4 GB and RTX 3060 (pre-registration)

**LOCKED on commit, 2026-12-02.** Written before any download of the eight-model set to a rig, any engine build for
this run and any measured request. The sha256 of this file is in the lock commit message and in
`sub-3b-speed-2026-12.md.sha256` next to it, and the file is published byte-exact to the public mirror
(`candidates/`) before the first measurement. Mark approved the model list and predictions 2026-12-02 with four
decisions: keep M8 as the anchor; Q4_K_M on all four rigs and Q8_0 only on luvia and Rushuna; luvia in, clear of
story-ladder-02b and confirmed with the story-ladder session first; the 1650 only in a window Mark gives (proposed:
tonight, after he's done on Miu).

**Rule 3 timing (stated before the lock):** 11 of the 16 files aren't downloaded yet, so the load test of every
pinned file on the pinned stack happens after this lock and before the first scored cell. A file that fails it is
handled by a dated amendment appended below, before any scored cell on any rig. Feeds the REWRITE of `best-models-under-3b-parameters` (`docs/drafts/refresh-plan-2026-12.md` §7:
"a pre-registered CPU + Rushuna 3060 run of 5-6 sub-3B models at Q4/Q8 ... the refresh waits for it").
Follows `docs/bench-prereg-template.md`: every approximate claim has a tolerance, every prediction names its signal.
Machine names only (this file goes public byte-exact if locked).

Prior record this builds on: **storyteller-tier-01** (`docs/storyteller/storyteller-tier-01/RESULTS.md`, 623d29d4):
llama-bench, CPU only, llama.cpp `94be107a`, Qwen3.5 0.8B/2B/4B Q4_K_M on luvia (dual-channel) and uncho
(single-channel). Gen tok/s at 8 threads, luvia / uncho: 0.8B 37.47 / 23.30, 2B 17.52 / 10.58. Implied effective
read bandwidth during generation: luvia about 24.4 GB/s, uncho about 14.5 GB/s (2B and 4B rows).

## G1 Claims under test

All from `insiderllm-hugo/content/guides/best-models-under-3b-parameters.md` (lastmod 2026-03-17).

| # | Claim | Says | Source | Tolerance (holds if …) |
|---|---|---|---|---|
| C1 | Desktop i7 CPU speed | "Intel i7/Ryzen 7 (desktop) ~30-60 tok/s" for 1B Q4, "~12-25 tok/s" for 3B Q4 | Speed Expectations table, L367 | luvia (i7-6700T, dual-channel DDR4-2133) Q4 short-prompt gen median falls inside 30-60 for every model ≤ 1.0B and inside 12-25 for every model of 3.0-3.9B params. A 35 W T-series chip is the low end of "desktop i7"; the article reports that alongside the score. |
| C2 | Single-channel penalty | "Single-channel RAM can cut throughput by 50-70%" | L373 | Cut = 1 − uncho/luvia gen median (Q4, short prompt). Holds if the median cut across models is in [50%, 70%]. |
| C3a | RAM, 3B | "3B ... ~1.7 GB" weights, "~2.5 GB" total with context | RAM table, L337 | CPU `VmHWM` at `-c 4096` within ±20% of 2.5 GB (2.0-3.0 GB) for at least 3 of the 4 models of 3.0-3.9B params. |
| C3b | RAM, Qwen3.5 2B | "~2.0 GB" total with context | RAM table, L335 | Qwen3.5 2B Q4 `VmHWM` within ±20% of 2.0 GB (1.6-2.4 GB) on both CPU rigs. |
| C4 | Old 4 GB GPU | "a 4GB GPU fully offloads a 3B Q4 model" and is "2-3x faster than CPU-only" | Old GPUs, L392 + L396 | (a) every 3.0-3.9B Q4 model loads at `-ngl 99 --fit off -c 4096` on the 1650 (4 GB, display attached); (b) 1650 / luvia gen ratio for those models has a median in [2.0, 3.0]. |

Not scored, reported only: the phone and Raspberry Pi rows (no owned hardware), Apple rows (no Mac; community-sourced
per memory), "you'll be reading slower than the model generates" (no read-aloud source fixed yet).

## G2 Questions

1. What do current sub-3B models generate (tok/s) and how long to first token, on a single- and dual-channel desktop
   CPU, an old 4 GB card and a 12 GB card, at a short and a ~1,700-token prompt?
2. How much RAM / VRAM does each actually take at `-c 4096` with the prompt cache off?
3. Does file size predict CPU speed for the non-transformer and embedding-heavy designs (LFM3's conv layers, Gemma 4
   E2B's per-layer embeddings) as well as it does for dense transformers?
4. Which models fit fully on a 4 GB card with a desktop on it, at Q4 and at Q8?

## G3 Rigs (machine names only) and state each needs

| Rig | Hardware | Role | Owner check 2026-12-02 |
|---|---|---|---|
| **uncho** | i7-6700T 4C/8T, 1 × 8 GB DDR4 (single channel), CPU only | CPU tier, single channel | Free (insiderllm-27, -62, -96 hold nothing on it) |
| **luvia** | i7-6700T 4C/8T, 2 × 8 GB DDR4-2133 (dual channel), CPU only | CPU tier, dual channel | **Reserved by the story-ladder session for story-ladder-02b** (not scheduled, days away). Use only with Mark's OK and never while 02b runs. |
| **Miu** (GTX 1650 4 GB GDDR5, about 128 GB/s, PCIe 3.0 x16) | 4 GB card **driving Mark's desktop** (697 MiB in use at idle, 2026-12-02 10:2x PT) | old-small-GPU tier | Free. Mark's daily machine: run only when Mark says the desktop can be idle. |
| **Rushuna** | RTX 3060 12 GB, i7-7700, 32 GB DDR4-2133, PCIe 3.0 | 12 GB tier | Free (insiderllm-27 finished its ComfyUI run 10:15 PT; GPU idle) |

Tamanna is not in this run. It may be used for downloads only (memory: HF pulls run 12-13 MiB/s there against Miu's
~2 MiB/s), and only after insiderllm-96 releases it (in use 2026-12-02 for an Ollama check).

**State per rig** (from `docs/bench-run-checklist.md`; sudo steps are Mark's):
- All: apt timers held for the window (Mark, sudo); no other session's process on the rig; driver/kernel recorded;
  `MemAvailable` recorded at idle; CPU governor recorded (luvia/uncho run `powersave` intel_pstate as in tier-01,
  not changed).
- luvia: Ollama stopped (Mark, sudo); mycoswarm daemon idle, recorded. uncho: mycoswarm daemon idle, recorded.
- Miu: browsers and other GPU clients closed by Mark; `nvidia-smi` idle VRAM recorded before each model; lightdm
  stays up (display attached is the condition under test, C4); persistence mode as found, recorded.
- Rushuna: `ollama` stopped (Mark, sudo); persistence on; power limit at default, recorded; PCIe link read at load
  (gen 3 x16 expected).

## G4 Software and files

**llama.cpp:** commit `94be107ac2f2069d8751950487fa7c117242111f` on every rig (tier-01's pin, so the Qwen3.5 rows
can be compared directly). CPU builds: the existing native builds in `~/bench/llama.cpp` on luvia and uncho
(`-DGGML_NATIVE=ON -DGGML_CUDA=OFF`). CUDA builds: Miu `CMAKE_CUDA_ARCHITECTURES=75`, Rushuna `=86`, both CUDA 12.8,
`-DLLAMA_USE_PREBUILT_UI=OFF` (memory: source builds need it). Build logs into the record. **If `94be107a` cannot
load any pinned file (rule 3), the lock moves every rig to one newer commit that loads all of them; it does not mix
commits.**

**Models (proposed, for Mark's approval).** One quantizer (bartowski) wherever one exists; LFM3 has no bartowski
GGUF, so LiquidAI's own. Revisions, sizes and sha256 are the Hugging Face LFS records, read unauthenticated
2026-12-02. "In LLM_repo" = canonical copy already at `Storage_Disk_1/LLM_repo/<dir>`; the rest are downloaded,
hashed against these values, and added to LLM_repo with a README before any rig gets a working copy (invariant ae).

| # | Model | Params (HF safetensors) | Licence | GGUF repo @ revision | Quant | Bytes | sha256 | In LLM_repo |
|---|---|---|---|---|---|---:|---|---|
| M1 | Qwen3.5 0.8B | 0.77B | apache-2.0 | bartowski/Qwen_Qwen3.5-0.8B-GGUF @ `f36b1ea4` | Q4_K_M | 579,615,840 | `fb044e93939a70469c905781334f5de1e6c8b608ced6cbc8c9249bd4127d9526` | yes |
| | | | | | Q8_0 | 835,325,024 | `7182e2362766bb9569209bbc24cf1a4cdfbb8ab161babdb2080c84fa62c08c2f` | no (LLM_repo's Q8_0 is unsloth's, `0ad885ff…`; not used) |
| M2 | Qwen3.5 2B | 1.94B | apache-2.0 | bartowski/Qwen_Qwen3.5-2B-GGUF @ `7d266954` | Q4_K_M | 1,396,198,496 | `57a1085840f497d764a7fc5d346922dbde961efb54cc792ea81d694fd846a1d8` | yes |
| | | | | | Q8_0 | 2,080,140,384 | `be647507ce6cde229b838924d47bfff9763171105563f7f908670dae57c4dbe2` | no |
| M3 | LFM3-1.7B (conv + attention hybrid) | 1.73B | LFM Open License v1.0 ("other") | LiquidAI/LFM3-1.7B-GGUF @ `cd0c74c5` | Q4_K_M | 1,099,627,808 | `3793e1e6e2266919d6e015287221b41100175a98eddaba92e111aed3b05c93c4` | no |
| | | | | | Q8_0 | 1,846,238,496 | `8f6b24182258205e9e01e21f1f24a1f208c1e8115578825d202ce39976af20b6` | no |
| M4 | Gemma 4 E2B (2B effective, 5.1B with per-layer embeddings) | 5.1B total | apache-2.0 | bartowski/google_gemma-4-E2B-it-GGUF @ `81012ba3` | Q4_K_M | 3,462,680,032 | `923c4c86177d2ee173a7f5b4fa3d0ac65f5962ab15e6d6a5bc250aec4fd7bf7e` | yes |
| | | | | | Q8_0 | 4,967,497,184 | `bb145c0e8c2ede3b6992b881f7eefe6b33275eeb9998f450b5c72f4eb1d78732` | no |
| M5 | SmolLM3-3B | 3.08B | apache-2.0 | bartowski/HuggingFaceTB_SmolLM3-3B-GGUF @ `86b3536e` | Q4_K_M | 1,915,305,792 | `519732558d5fa7420ab058e1b776dcfe73da78013c2fe59c7ca43c325ef89132` | yes |
| | | | | | Q8_0 | 3,275,575,104 | `32056df2ec827a1f7c14b6b7f48239fe1d288aba086c811c96a61a8c9df6c733` | no |
| M6 | Ministral-3 3B Instruct 2512 | 3.85B (incl. vision encoder; the GGUF is text-only) | apache-2.0 | bartowski/mistralai_Ministral-3-3B-Instruct-2512-GGUF @ `0a903530` | Q4_K_M | 2,146,498,528 | `fec9d28c7f8dab7c6857d54b56c8264cce57d6f6d9003bd4110f6457f071c65a` | no |
| | | | | | Q8_0 | 3,651,680,224 | `28d3ed224a1dc2995f3ca2a2414dbbbeddf17a5796efe7d3bfa588ddc81d9957` | no |
| M7 | Granite 4.1 3B | 3.40B | apache-2.0 | bartowski/ibm-granite_granite-4.1-3b-GGUF @ `5be73162` | Q4_K_M | 2,172,615,648 | `d5c3d3d2442cd398331548df3e2f7059225bf097dfe03d9135586e31e43f9465` | no |
| | | | | | Q8_0 | 3,619,691,488 | `69b3aef4cc576457417db283504dd67a721cdc3e3591538472011b3283ec725c` | no |
| M8 | Llama 3.2 3B Instruct (legacy anchor, optional) | 3.21B | llama3.2 | bartowski/Llama-3.2-3B-Instruct-GGUF @ `5ab33fa9` | Q4_K_M | 2,019,377,696 | `6c1a2b41161032677be168d354123594c0e6e67d2b9227c84f296ad037c728ff` | yes |
| | | | | | Q8_0 | 3,421,899,296 | `b5607b5090a8280063fff2d706bb3408ca6542341b06aab39c3eca0a28575921` | no |

Full revisions: M1 `f36b1ea49a332ede8fe5f389bbf5b3575ef71f48`, M2 `7d26695454df6de5fbcce2e58681e62dae06ce43`,
M3 `cd0c74c575b5c416f3011b5b4c298077f26ca8c2`, M4 `81012ba3538e061d5ee003f11f25335b17f82e2d`,
M5 `86b3536ed1ca0dcb4716745642db4e6804bf3d32`, M6 `0a9035302dea19872c96076896304552890a73c2`,
M7 `5be73162814b85640fef800a8759dd534038a782`, M8 `5ab33fa94d1d04e903623ae72c95d1696f09f9e8`.

Downloads needed: 11 files, about 29.1 GB (Q8_0 of M1, M2, M4, M5, M8; Q4_K_M and Q8_0 of M3, M6, M7). Q8_0 runs on
luvia and Rushuna only, but both still need every Q8_0 file, so the total is the same as with Q8 on all four rigs.
Working copies: uncho and the 1650 get the 8 Q4_K_M files only.

**Considered and left out:** Phi-4-mini (3.8B, in LLM_repo; the plan makes it an edge note, over the cap with no
vision excuse); LFM3-VL-2B and LFM3-Omni-2B (the speed question is the text model; VL adds an mmproj path); Gemma 3
1B (superseded by Gemma 4); SmolLM2 1.7B (superseded by SmolLM3); LFM2.5-1.2B (superseded by LFM3); Qwen3.5 4B
(over the cap; tier-01 already has it on CPU); Granite 4.1 3B "llmon-preview" and Aion-1.0-2.3B (preview /
unverified, per the plan). BitNet b1.58 2B4T needs its own runtime (bitnet.cpp), not llama.cpp: out of scope.

**Prompts (fixed, committed with the harness):**
- **P-S (short):** one user turn, "Explain in three short paragraphs how a refrigerator keeps food cold." through each
  model's own chat template (`--jinja`), thinking off. Prompt tokens are whatever each tokenizer gives (recorded).
- **P-L (long):** the first 7,000 characters of `docs/bench-results/tamanna-llamacpp-v1-mtp-2026-11/long-context.txt`
  (the homebrewserver text, already in a public record), prefixed "Summarize the following text in five bullet
  points:", same template. About 1,700 tokens, per tokenizer, recorded.
- Thinking off: `"chat_template_kwargs": {"enable_thinking": false}` where the template has the switch (Qwen3.5,
  SmolLM3); `--reasoning-budget 0` on the server as well. Models without a thinking mode run as-is.

## G5 Arms and settings

Cells: model × quant × rig × prompt.
- **uncho:** all 8 models × Q4_K_M × {P-S, P-L}.
- **luvia:** all 8 × {Q4_K_M, Q8_0} × {P-S, P-L}.
- **Rushuna 3060:** all 8 × {Q4_K_M, Q8_0} × {P-S, P-L}.
- **Miu 1650:** all 8 × Q4_K_M × {P-S, P-L} at `-ngl 99 --fit off`. A load failure is a result (scored by
  G8-F), and that cell is not retried with partial offload inside the scored set. One reported-only arm: the models
  that fail to load are re-run once with `--fit on` (llama.cpp's automatic partial offload) to show what a reader
  gets by default.

**Server (every cell):**

    llama-server -m FILE -c 4096 -np 1 --jinja --cache-ram 0 --reasoning-budget 0 --host 127.0.0.1 --port 8081 \
      [CPU: -t 8 -ngl 0]   [GPU: -ngl 99 -fa on -t 4 --fit off]

- `--cache-ram 0` on every server: in story-ladder-02 the default host prompt cache took a 2B to 10.8 GB and a 4B to
  13.1 GB of RSS (ladder-02 RESULTS-DRAFT, amendment A2), which would swamp the RAM measure here. Requests also send
  `cache_prompt: false`.
- `-t 8` on CPU: tier-01 found +4-5% gen on luvia at 8 threads and no change on uncho.
- mmap left at the default (what a reader gets). RAM is reported as `VmHWM`, with `RssAnon` and `RssFile` split.
- Flash attention on GPU only (`-fa on`); CPU at the build default.

**Request** (OpenAI-compatible `/v1/chat/completions`, streaming): `max_tokens 256`, `ignore_eos: true` (every
cell generates exactly 256 tokens), `temperature 0`, `seed 42`, `cache_prompt: false`.

## G6 Per-arm protocol

- Fresh `llama-server` per model × quant × rig. Machine state logged at start (driver, kernel, governor,
  `MemAvailable`, idle VRAM, PCIe link at load on GPUs, temperatures).
- Per cell: 1 warm-up request (discarded), then **3 scored requests**, P-S cells then P-L cells.
- **Signals:** gen tok/s = server `timings.predicted_per_second`; TTFT = client time from request send to first
  streamed content token (wall clock, `time.monotonic`), with server `timings.prompt_ms` logged beside it; RAM =
  `VmHWM` / `RssAnon` / `RssFile` from `/proc/<pid>/status` read after the last request; VRAM = the server pid's
  `used_memory` from `nvidia-smi --query-compute-apps` sampled every 200 ms, peak kept, plus whole-card
  `memory.used` peak minus the idle reading.
- **Void rules:** gen spread (max−min)/median > 5% across the 3 scored requests → re-run the cell once; still over
  → reported, not scored. Any swap-in/out during a cell (`vmstat` si/so > 0) → void, re-run once. `predicted_n` ≠
  256 → void. On GPUs, PCIe link below gen 3 x16 at load → void (memory: cool-down drops the link to gen 1).
  Thermal: CPU package over 90 °C during a cell → void.
- Record: per-request JSON lines, server logs, build logs, machine state, sha256 of every working copy on the day,
  in `docs/bench-results/sub-3b-speed-2026-12/` (mirrored like other records).

## G7 Order

Rigs run in parallel (separate machines). Within a rig: M1 → M8 in table order, Q4_K_M before Q8_0. uncho and
Rushuna start once their go conditions are met. luvia starts after the story-ladder session confirms it's clear of
02b (Mark's OK given 2026-12-02). Miu runs last, only in a window Mark gives (proposed: the evening of 2026-12-02).

## G8 Predictions and scoring

Basis: CPU generation is read-bandwidth bound, so gen tok/s ≈ effective bandwidth ÷ bytes read per token. Effective
bandwidth from tier-01: **uncho 14.5 GB/s, luvia 24.4 GB/s.** For the Qwen3.5 models the prediction is tier-01's
llama-bench figure (the server path may read slightly lower; the band allows for that). Each band is
"holds if the median of the 3 scored requests is inside". All figures are Q4_K_M, P-S unless stated.

### G8-A CPU generation, Q4_K_M, P-S

| Model | uncho pred (band) | luvia pred (band) | Basis |
|---|---|---|---|
| M1 Qwen3.5 0.8B | 23.3 (±10%: 21.0-25.6) | 37.5 (±10%: 33.8-41.3) | tier-01 |
| M2 Qwen3.5 2B | 10.6 (±10%: 9.5-11.7) | 17.5 (±10%: 15.8-19.3) | tier-01 |
| M3 LFM3-1.7B | 13.2 (±25%: 9.9-16.5) | 22.2 (±25%: 16.7-27.8) | file size; wide for the conv layers |
| M4 Gemma 4 E2B | 7.5 (±30%: 5.3-9.8) | 12.5 (±30%: 8.8-16.3) | per-layer embeddings are looked up, not streamed, so faster than its 3.46 GB file implies (file-size model would give 4.2 / 7.0) |
| M5 SmolLM3-3B | 7.6 (±15%: 6.5-8.7) | 12.7 (±15%: 10.8-14.6) | file size |
| M6 Ministral-3 3B | 6.8 (±15%: 5.8-7.8) | 11.4 (±15%: 9.7-13.1) | file size |
| M7 Granite 4.1 3B | 6.7 (±15%: 5.7-7.7) | 11.2 (±15%: 9.5-12.9) | file size |
| M8 Llama 3.2 3B | 7.2 (±15%: 6.1-8.3) | 12.1 (±15%: 10.3-13.9) | file size |

- **G8-A-Q8:** on luvia (the only CPU rig with Q8_0), Q8_0/Q4_K_M gen ratio per model = Q4 bytes ÷ Q8 bytes, ±10% (e.g. M5: 0.585,
  band 0.526-0.643).
- **G8-A-ratio:** luvia/uncho gen ratio per model in [1.50, 1.75] (tier-01: 1.61-1.69 at 8 threads).

### G8-B CPU time to first token, P-L

Prompt processing on these 4 cores is compute bound; tier-01 gives pp ≈ 175 / params(B) tok/s at 128 tokens. At
~1,700 tokens, attention cost lowers that; predicted **TTFT (s) = prompt_n × params(B) / 150, ±30%**, scored for the
dense transformers M1, M2, M5, M7, M8; reported only for M3, M4 and M6 (M6's text-only parameter count isn't
stated on its card).
Example: M5 at 1,700 tokens → 34.9 s (24.4-45.4). luvia/uncho TTFT ratio in [0.85, 1.05] (tier-01 prompt ratio
1.03-1.06).

### G8-C Rushuna RTX 3060, Q4_K_M

Small models on a 360 GB/s card are only partly bandwidth bound; fixed per-token overhead dominates the smallest.

| Model | Pred (band) |
|---|---|
| M1 | 300 (±30%: 210-390) |
| M2 | 190 (±25%: 143-238) |
| M3 | 245 (±30%: 172-319) |
| M4 | 120 (±30%: 84-156) |
| M5, M6, M7, M8 | 125 (±20%: 100-150) each |

- Q8_0/Q4_K_M ratio per model = byte ratio ±15%.
- **P-L TTFT ≤ 1.0 s** for every Q4_K_M model (holds per model if the median is ≤ 1.0 s).
- VRAM peak (pid `used_memory`) ≤ file size + 1.0 GiB for every model.

### G8-D Miu GTX 1650 4 GB, Q4_K_M (where it loads)

Effective bandwidth about 90 GB/s (70% of 128).

| Model | Pred (band) |
|---|---|
| M1 | 130 (±30%: 91-169) |
| M2 | 64 (±20%: 51-77) |
| M3 | 82 (±30%: 57-107) |
| M5, M6, M7, M8 | 43 (±20%: 34-52) each |

- 1650 / luvia gen ratio for M5-M8: median in [3.0, 4.5] (so **C4(b) "2-3x" is predicted to fail on the high side**).

### G8-F Fit on the 1650 (`-ngl 99 --fit off -c 4096`, desktop attached, ~3.3 GiB free)

Scored by: server log reaches "server is listening" and the warm-up request completes = loads; any CUDA OOM /
allocation failure in the log = does not load.

| | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 |
|---|---|---|---|---|---|---|---|---|
| Q4_K_M | loads | loads | loads | **fails** | loads | loads | loads | loads |

Each cell scores separately (8 calls). No Q8_0 on the 1650 (Mark, 2026-12-02). C4(a) is predicted to **hold** (all four 3B-class Q4 load).

### G8-G RAM (CPU `VmHWM`, Q4_K_M, after the P-L requests)

- M5-M8: 2.3-3.1 GB each → **C3a predicted to hold** (≥3 of 4 inside 2.0-3.0 GB). Basis: file size + KV at 4,096
  tokens (e.g. M8: 28 layers × 8 KV heads × 128 × 2 × 2 bytes × 4,096 ≈ 0.47 GB) + compute buffer ~0.3 GB.
- M2: 1.6-2.2 GB → **C3b predicted to hold**.
- With `--cache-ram 0`, `VmHWM` after the 4th request is within 5% of `VmHWM` after the 1st (checked by reading it
  after the warm-up and again at the end).

### G8-H Article claims, summary of predicted verdicts

| Claim | Predicted |
|---|---|
| C1 (luvia: 1B 30-60, 3B 12-25) | **Fails** on the 3B side: M5-M8 predicted 11.2-12.7, two of four under 12. The 1B side has only M1 (37.5, holds). |
| C2 (single channel cuts 50-70%) | **Fails**: predicted cut 33-43% (tier-01: 38-41%). |
| C3a, C3b (RAM) | Hold. |
| C4(a) (4 GB GPU fully offloads 3B Q4) | Holds, with a desktop attached. |
| C4(b) (2-3x faster than CPU) | Fails high: 3.0-4.5x vs luvia, about 6x vs uncho. |

## G9 What changes on the site for each outcome

- Speed tables in the rewrite carry only these measured rows (rig named, record linked) plus the sourced Pi table.
  Every unsourced CPU/GPU row goes.
- C1 fails → the desktop-CPU row becomes our measured luvia and uncho rows, named as a 35 W T-series i7 with DDR4-2133.
- C2 fails → "single-channel RAM costs about 40%" with the measured range, replacing "50-70%".
- C3 holds → keep the RAM figures, with our measured `VmHWM` next to them; fails → replace with measured.
- C4(a) fails for any 3B → the "4 GB fully offloads" line gets the models that do and don't fit. C4(b) → the
  measured ratio replaces "2-3x".
- Model ranking: the record supplies speed and memory only. Quality ranking stays sourced (model cards, independent
  evals), labelled.

## G10 Limits

- One CPU generation (Skylake, DDR4-2133). No DDR5, no AMD, no laptop. The article says so.
- The 1650 drives a desktop, so its free VRAM is lower than a headless card's; that's the reader case, but it's
  one card.
- 256 tokens at temperature 0 with `ignore_eos`; real replies vary in length and sampling. Context fixed at 4,096.
- Speed only: no quality scoring in this run.
- Gemma 4 E2B and Ministral-3 3B include parts (per-layer embeddings, vision encoder) that make "3B" fuzzy; the
  table states params as the model card does.

## G11 Go conditions

- [x] Mark approved the model list (M8 kept) and the predictions, 2026-12-02. Lock = this commit + sha256 file.
- [ ] Lock added to the mirror's LOCKS allowlist and published byte-exact before the first scored cell.
- [ ] Harness committed (`sub3b_bench.py`: server launch, requests, `/proc` and `nvidia-smi` sampling, void checks).
- [ ] All 11 downloads hashed against G4 and added to LLM_repo with READMEs; working copies hashed on each rig on the day.
- [ ] Every file load-tested on `94be107a` on one CPU rig and one GPU rig (rule 3); if any fails, a single new pin
      for all rigs, by amendment before any scored cell.
- [ ] CUDA builds at the pin on Miu (sm_75) and Rushuna (sm_86).
- [ ] Rig state per G3, set by Mark where sudo is needed. Peer sessions checked on the day (no other session on the rig).
- [ ] luvia: Mark's OK given; story-ladder session confirms on the day; never during 02b. Miu: Mark's window.
- [ ] Downloads via Tamanna only after insiderllm-96 releases it.

## G12 Amendments after the lock

The lock hash in `sub-3b-speed-2026-12.md.sha256` and in the lock commit stays the hash of the file as locked
(37725671); everything below was appended after it, dated, and committed before the cells it governs.

**A1. uncho: re-run of three cells lost to leftover swap, and swap off for the rest of uncho** (Mark approved
2026-12-03; appended and committed before any re-run).

*What happened.* Rule 3 passed on every file (40/40, before any scored cell). The first scored start
(2026-12-02 20:25Z) voided uncho M1 P-S on 194 swap-ins with nothing swapped out and ~7 GB available: pages parked in
swap earlier (mostly the mycoSwarm daemon, 82 MB on uncho, 93 MB on Rushuna) being read back. Both rigs were stopped
before any other cell, Mark drained swap (`swapoff -a && swapon -a`) on both, and both restarted from M1 at
23:39:30Z; the aborted files are kept in `aborted-2026-12-02-swap/`. Rushuna then scored 32/32 (one swap void,
M8 Q8_0 P-L, clean on its re-run). On uncho (8 GB) the page cache refilled with model files and, at swappiness 60,
the kernel moved idle anonymous pages, including part of the running M6 server (47 MB), back out to swap. From
23:56Z the session dropped the page cache of idle model files with `posix_fadvise(DONTNEED)` (no root; logged in
`uncho/evict.log`), but pages already in swap kept coming back. Swap-in counts are system-wide, so any process
paging in voids the cell.

Voids on uncho under G6 (gen median, void reason):

| Cell | Attempt 1 | Attempt 2 | Outcome |
|---|---|---|---|
| M1 P-L | 20.94, spread 5.4% | 20.96, clean | scored on re-run |
| M3 P-L | 11.95, swap 0/90 | 11.94, clean | scored on re-run |
| M4 P-L | 7.89, swap 2/0 | 7.89, clean | scored on re-run |
| M6 P-S | 6.22, swap 43/0 | 6.08, swap 16/0 | unscored |
| M6 P-L | 4.55, swap 171/0 | 4.53, swap 159/0 | unscored |
| M7 P-S | 6.49, swap 1/0 | 6.42, swap 2/0 | unscored |

uncho was paused at 2026-12-03 00:39:22Z with M7 P-L, M8 P-S and M8 P-L not yet attempted.

*Cause.* Leftover swap on the rig, not the model or the protocol: the voids come from pages of other processes
(and of a server that had been running while the cache was full) returning from swap, at 1-171 pages per cell,
with over 3 GB free at the time of most of them.

*Change.*
1. Rig state for every remaining uncho cell: swap off (`swapoff -a`, Mark, 2026-12-03; verified `Swap: 0` at
   16:54Z), with nothing running on uncho when it was turned off. Turned back on (`swapon -a`) by Mark after the
   last uncho cell. With swap off the swap void can't fire; every other G6 void rule applies unchanged.
2. Re-run, as a third run of each, **M6 P-S, M6 P-L and M7 P-S** on uncho under that rig state, with G6 as written
   (fresh server, 1 warm-up, 3 scored requests, one re-run if void). Run in G7 order together with the three
   unattempted cells: M6 (both prompts, A1), M7 (P-S A1, P-L first attempt), M8 (both, first attempt).
3. Each re-run invocation writes an `{"event": "amendment", "id": "A1"}` line to the cell's JSONL before it starts;
   attempt numbers restart at 1 after it. The voided attempts stay in the same files and in the record. Results
   mark A1 cells as such and give the voided attempts' medians beside them.
4. Scoring is unchanged. The A1 cells count toward G8-A, G8-B and G8-G like any other uncho cell, with the swap-off
   condition stated next to them. `VmHWM` with swap off can't be lower than it would have been with pages swapped
   out, so the RAM checks (C3a) aren't made easier by it.
