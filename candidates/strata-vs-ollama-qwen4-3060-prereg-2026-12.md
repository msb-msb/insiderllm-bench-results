# Pre-registration: Ollama, llama.cpp and Strata on Qwen 4 35B-A3B, RTX 3060 12 GB

**Status: LOCKED 2026-12-27.** Mark approved the final text in advance on 2026-12-27, on the condition that the five checks in G11 came out clean. They did. No scored run had started. Written 2026-12-26 and
revised on 2026-12-27 with Mark's decisions and the load tests (G12). Predictions P1 to P8 were written before any load and haven't changed since. Earlier plan: `strata-vs-ollama-qwen4-3060-2026-12.md`.
The kit's `SHA256SUMS` has sha256 `8c3277346b03864929f6263ab96588c7cdb4e871a0dd44c0adb91abdb30aa7c0` and covers the runner, client, prompts, quality items, scorer and file hashes.

## G1 Claims under test

1. Strata is much faster than Ollama on this model on a 12 GB card. (Lead: a video. None of its numbers are used here.)
2. The lead comes from the engine, not from Strata using a smaller file.

## G2 Questions

- **Q1.** On this card, how much faster is Strata with the file it offers today (Compact v3, E3) than Ollama with its default file (A), for prefill and for decode?
- **Q2.** How much of that is Ollama's file recipe, Ollama against tuned llama.cpp, Strata's engine, and the smaller file?
- **Q3.** Do the smaller files lose enough quality to show up in 60 simple tasks?
- **Q4.** Which Compact file is faster on this card, v3 or v2, and does the answer change with prompt length?
- **Q5.** For the site's VRAM calculator: what do VRAM, RAM and decode do as more expert layers move to system RAM?

## G3 Rig and state

Rushuna: RTX 3060 12 GB at 170 W, PCIe 3.0, i7-7700, 32 GB DDR4-2133 (31 GiB seen), 4 GiB swap, driver 580.196.07. One rig only.

- Headless; no other GPU process; no other session on the rig; no `LLM_repo` copy or hash job during a run.
- Mark stopped the system Ollama service on 2026-12-27 (checked: inactive, card at 1 MiB). It must still be stopped when a stage starts. This run never edits it.
- Recorded at the start of each stage: driver, power limit, PCIe generation and width under load, kernel, free RAM, swap used, free disk.

## G4 Software and files

| Engine | Version | Commit or file | Licence | On Rushuna |
|---|---|---|---|---|
| llama.cpp | v1.2.0 (2026-12-16) | source at `7b923e60af99`, built on Rushuna for sm_86 with CUDA 12.8 | MIT | Yes, commit checked |
| Strata, app and tools | v0.2.44 (2026-12-25), **frozen 2026-12-27** | `strata-control-0.1.96-linux-x86_64`, sha256 `44ed657d2937d18c…`; source at `464a7bde8c67` | MIT | Yes, hashes match |
| Strata, engine | 0.1.94, CUDA 13, the `strata-q4-lite` package its setup downloads for this model | release v0.2.42, package sha256 `80857f3009a51ae5…`, program sha256 `fbff104dc36a5ece…` | MIT | Yes, installed by its setup |
| Ollama, for this test | v0.40.26 (2026-12-24) | `e26e8ad74e54`; linux-amd64 archive sha256 `af4d3fd9162092b2…` | MIT | Yes, checksum matches |
| Ollama, installed | 0.17.5, sha256 `962b55bcd48dbf0f…` | the system service, left as it is | MIT | Not used in this test |

- **Strata v0.2.44 runs this model on engine 0.1.94.** Its signed feed still points to the v0.2.42 package; the 0.1.96 engine in v0.2.44 is for Mistral 5 Nano only. Both numbers go on
  the page.
- **The engine is the one Strata's setup installs.** We had first downloaded v0.2.42's general engine package (`67a45d7d…`). Its program is a different file (`364ea12c…`), so it isn't used.
- Strata comes from github.com/Niko1221/Strata only, llama.cpp from github.com/ggml-org/llama.cpp only.
- **Ollama for this test** came from github.com/ollama/ollama only. It sits in `/mnt/llmdata/engines-2026-12-27/ollama-0.40.26` (`app/`, and an empty
  `models/`). The program inside has sha256 `e9bad463f7d2416b…`. When started, it gets `OLLAMA_HOST=127.0.0.1:11500` and
  `OLLAMA_MODELS` pointed at the current stage's own folder, set for that process only.
- **The installed Ollama 0.17.5 can't run this model** (it needs 0.40.21 or later). It keeps port 11434 and its own models, and nothing about it changes.

| File | Bytes | sha256 | Used by |
|---|---:|---|---|
| Unsloth UD-Q4_K_M, shard 1, 2026-12-07 | 23,664,328,800 | `d37d19099ff3c2ee…` | A2, B, C, D |
| Unsloth lookup table, shard 2 | 11,520,258,240 | `419b9385…` | A2, B, C, D, F3, F2 |
| Strata lookup table, `PLE-Q4.gguf`, repo `7075570a` | 11,520,226,288 | `2d98fe1c307fa804…` | E3, E2 |
| Strata picture reader, `Vision.strata`, repo `7075570a` | 893,190,144 | `950cf1924f70cc70…` | E3, E2, drafting on |
| Unsloth UD-IQ2_XXS, shard 1, repo `3260a77d` | 11,876,524,128 | `a3279790ac5ed524…` | F2 |
| Unsloth UD-IQ2_M, shard 1, repo `3260a77d` | 15,092,736,096 | `8d1e8959bfc6d831…` | F3 |
| **Strata Compact v3**, repo `7075570a` | 15,262,613,504 | `8719b8a8062958b2…` | E3 |
| Strata Compact v2, repo `7075570a` | 11,489,329,152 | `57bd0ebba1813cbb…` | E2 |
| Strata MTP, 2026-12-07 | 375,226,368 | `33251c4b0d37c7f1…` | E3, E2, drafting on |
| Ollama `qwen4:35b-a3b`, model | 36,078,191,648 | `daea797ee6a0390b…` | A |
| Ollama `qwen4:35b-a3b`, vision projector | 902,822,112 | `fa3362663e3f003b…` | A |

- All model files are Apache-2.0. The full hashes are in the kit's `hashes.json`. Each is re-hashed on Rushuna before its stage.
- **Shard 1 is the 12-07 file, not the 12-04 one behind our published 33.7 tok/s.** They're byte-identical outside the draft layer, so drafting-off
  speed should match.
- **Strata's own table of known files lists this exact UD-Q4_K_M shard 1 hash**, so D doesn't need the UD-Q4_K_XL fallback unless setup fails.
- **What a new user with a 12 GB card is offered: Compact v3.** Read from v0.2.44's source, not from a run. Its rule gives Compact to any card
  under 22 GB. Its file list pins Compact to v3's size and hash. With 31 GiB of RAM it picks the 11.52 GB table. The README in the same release still
  says 11.49 GB for Compact, which is v2's size, so the page has to explain that. Someone who already has v2 keeps it and is offered v3 as an update.
- **MTP file:** v0.2.44 pins the 2026-12-07 one. We first had the older `a88c15d2…`, which Strata now replaces, so it isn't used.
- **Strata won't take Unsloth's copy of the table for Compact.** Its setup accepts one exact size and hash. So E3 and E2 use Strata's own copy, and the labels say so. D does take Unsloth's copy.

**File pairs, and how far apart they are.** Unsloth's file has its draft layer inside (0.49 GB). Strata's is a separate file. So there are two honest gaps:

| Pair | Strata file | Unsloth file | Whole file | Without the draft layer |
|---|---:|---:|---|---|
| E3 and F3 | v3, 15.26 GB | UD-IQ2_M, 15.09 GB (14.59 without) | Unsloth's is 1.1% smaller than v3 | 4.4% smaller than v3 |
| E2 and F2 | v2, 11.49 GB | UD-IQ2_XXS, 11.88 GB (11.38 without) | Unsloth's is 3.4% bigger than v2 | 1.0% smaller than v2 |

The next size up, UD-Q2_K_XL (16.16 GB), is 5.9% bigger than v3 as a whole file and 2.6% bigger without the draft layer. UD-IQ2_M is the closer whole
file. The two pairs use different recipes, so equal size doesn't mean equal quality.

## G5 Arms and settings

| Arm | Engine | File | Settings |
|---|---|---|---|
| **A** | Ollama | its default, 36.08 GB | as installed; context set to 32,768 |
| **A2** | Ollama | UD-Q4_K_M, imported | same |
| **B** | llama.cpp | UD-Q4_K_M | defaults, automatic fit |
| **C** | llama.cpp | UD-Q4_K_M | lowest `-ncmoe` that loads and answers at 32K, `-ngl 99 -b 4096 -ub 4096 -fa on --cache-ram 0` |
| **D** | Strata | UD-Q4_K_M, prepared by its own tool | as its own setup tool configures it |
| **E3** (main) | Strata | Compact v3 + table | defaults, engine route not forced |
| **E2** | Strata | Compact v2 + table | defaults, engine route not forced |
| **F3** | llama.cpp | UD-IQ2_M + table | tuned the same way as C |
| **F2** | llama.cpp | UD-IQ2_XXS + table | tuned the same way as C |

- Common to all: 32,768 context, one request at a time, thinking off, greedy, 256 tokens out. No engine is told to ignore end-of-text, because
  Ollama's and Strata's chat endpoints can't be. The prompts ask for a long continuation, and a cell with a reply under 256 tokens is flagged.
- **Drafting off is the like-for-like set: 16-bit K/V cache in every arm and no picture reader.** Drafting on uses each project's own defaults.
  Read from each engine's start log in the load tests:

| | Drafting off: K/V and picture reader | Drafting on: project defaults |
|---|---|---|
| llama.cpp (B, C, F3, F2) | f16, its default; no reader loaded | f16; no reader unless asked for |
| Ollama, A2 | f16, its default; imported without a reader | no such run: Ollama doesn't use the draft layer in the imported file |
| Ollama, A | f16; the same model file under a second name, without its reader | f16; the reader is on the GPU |
| Strata (D, E3, E2) | 16-bit, `--kv fp16`; `--vision off` | E3 and E2: `--kv int8`, picture reader on. D: `--kv int8`, no picture reader, no draft layer |

- Every arm's row records K/V precision, and whether a picture reader is loaded and where. **If an engine can't match, that's said beside its result.**
- 8-bit K/V matters for prefill: Strata's own notes give 3,604 tok/s against 2,841 at 32K on an RTX A6000. So Strata's drafting-on prefill includes that gain.
- Context is set by hand because Ollama's default on a card this size is 4K.
- **Draft layer off is the main comparison.** llama.cpp: no speculative type set; its log says "no implementations specified". Ollama: `draft_num_predict: 0` in the
  request turns drafting off for A. Its docs say "Set to 0 to disable", its source then leaves out every drafting flag, and a load test on 2026-12-27 confirmed it in the
  log. So A stays in the drafting-off set and the split starts at A, as written. Left at its default, A drafts (`draft-mtp`, up to 4 tokens). A2 never drafts.
- **llama.cpp, drafting on** (B, C, F3, F2): `--spec-type draft-mtp`, which uses the draft layer inside Unsloth's file, at llama.cpp's own default of up to 3 tokens. C, F3 and F2 get their own
  `-ncmoe` search for it, because the draft layer takes VRAM. llama.cpp doesn't draft unless asked, so this isn't a default, and the page says so.
- `--cache-ram 0` on C, F3 and F2 stops llama.cpp keeping old prompts in RAM, which this 32 GB machine needs for the model. B and Ollama keep their default.
- **Ollama runs llama.cpp's own server** with `-b 512 -ub 512`, automatic fit and flash attention on auto. So A2 against B mostly tests Ollama's settings and its bundled llama.cpp version.
- **Ollama's file has a bigger lookup table,** 13,428 MiB against 10,986 MiB in Unsloth's. Both engines read it from disk through the page cache, not into VRAM.
- **Strata, drafting off: `--kv fp16 --vision off --mtp off --set suffix-draft=0`, through `strata launch`.** `--mtp off` alone isn't enough: Strata still guesses from repeated text, and in the load
  tests it got up to 100 of 159 guesses right on one code prompt. With `suffix-draft=0` it made no guesses at all (D and E3, all eight prompts). It keeps `--spec 2`, which its engine requires.
- **Drafting off always runs first, in a data folder where drafting has never been on.** Once a folder has been used with drafting on, v0.2.44 finds the draft files there and loads them even with
  `--mtp off`. We saw it on E3 and E2. So each Strata arm goes: drafting-off cells, quality items, then drafting on, and never back.
- **Drafting off means zero guesses, not few.** After every drafting-off cell the runner reads the engine's log. It must show no draft layer loaded and 0 guesses. One guess voids the cell and
  stops that arm, which is reported and rerun in a clean folder only after the rest of the run.
- **Drafting on** is a second set, reported as what users get. It isn't used in the split. Strata's flags are whatever its own setup writes. For E3 and E2
  that's its draft layer with `--spec 3 --spec-long-ctx 3072`. **For D it isn't:** on Unsloth's file, Strata's defaults load no draft layer and only guess from repeated text (`--spec 2`). So D's drafting-on row
  is labelled "guesses from repeated text only".
- **Engine route.** Strata used to have two: its main engine and `strata-q4-lite`. **In v0.2.44 both v3 and v2 should take the main engine on NVIDIA.** Its
  docs say so, and the 0.1.94 package lists no `strata-q4-lite` program. Every run still records the route: program name, sha256, full
  command and engine startup lines. Nothing is forced. If E3 and E2 turn out to use different routes, E3 against E2 is labelled "file and route together".
- **v3 and v2 share a local file name**, so each gets its own folder and its hash is checked. Strata's offer to update v2 to v3 is declined.
- If Strata's setup still refuses UD-Q4_K_M, then A2, B, C and D all move to UD-Q4_K_XL (24.72 GB + table). Never D alone.

## G6 Protocol and what is recorded

- **Cells:** prompts of 128 ("very short"), 1,024, 4,096 and 16,384 tokens, on one prose text and one code text. Drafting off, then on.
- **A fresh server for every cell, for all engines.** Strata moves experts in and out of VRAM as it runs, so an earlier cell could otherwise help or hurt the next one. Its
  option to keep what it learned across restarts stays off.
- **Warm-up:** requests repeat until two in a row are within 5% of each other, on decode and prefill speed, up to 5. Then 5 scored requests. At 128 tokens only decode has to settle. The number of
  warm-ups is logged. A cell that hasn't settled after 5 is still scored, and flagged.
- **The first request is reported too,** in its own column, because that's what a new chat feels like. The scored figure is a warmed-up server.
- Every request starts with 16 fresh digits, so no prompt cache can answer.
- **Token counts** come from one tokenizer for all arms. If an engine reports a prompt count more than 1% different, its prefill is recomputed on the
  common count and flagged.
- **Prefill** = prompt tokens ÷ time to first token. **Decode** = (output tokens − 1) ÷ time from first to last token. Both are timed by the same client over HTTP
  for all three engines. Each engine's own figures are logged beside them and not scored.
- **128-token prefill is shown but not used for any claim.** So little is read that start-up time swamps it.
- **Sampled every second:** VRAM, engine RAM, total page cache, swap in and out, disk reads, GPU power and clocks, free disk. The page cache held by each model file is read at the start and end of every cell.
- **Calculator sweep (llama.cpp, all three files):** `-ncmoe` at the lowest that loads, +2, +4, +8 and 40, at 4K and 32K context; 3 repeats of a 512-token prompt after one discarded.
  In December the lowest for UD-Q4_K_M was 24 at 4K and 25 at 32K, with llama.cpp's default batch. `-ub 4096` takes about 1.2 GB more VRAM, and 25 doesn't load with it, so these will be higher. The runner finds each
  one by binary search: it has to load, then answer a 4K and a 16K prompt (1K at 4K context).
- **Quality:** 60 items, the same prompts for every file, on A, C, D, E3, E2, F3 and F2. 30 grade-school maths problems with one numeric answer; 30 short Python tasks scored by
  running their tests in a sandbox with no network. Greedy, thinking off, drafting off. No contest text. The item list and scorer are hashed in the lock.

**The runner.** `run_bench.py` in the kit does all of this unattended on Rushuna, in G7's order, and is hashed with the rest. It never compares a speed with anything except the warm-up and
rerun rules here. It can be started again after a power cut and skips what's finished. An engine that crashes is recorded, and three errors in a row end that arm's set.

**Fit gate, each arm, before its scored cells.** The arm loads and answers a 4K prompt twice. It's marked **"doesn't fit cleanly"** if swap grows by more than
256 MiB, or the disk reads more than 1 GB on the second pass. It's still timed and reported under that label. If A2 or B fails, the shared file becomes
UD-IQ4_XS (20.52 GB + table) for A2, B, C and D. That needs a new download and Mark's OK, so the runner skips the other shared-file stages, finishes A, E3, F3, E2 and F2, and reports it. A stays as it is, because that's what readers get.

**Storage: one stage at a time.** The hard drive holds every canonical file. The NVMe only ever holds the files for the current stage:

1. **Check** the NVMe's free space. Stop if this stage would leave under 30 GiB.
2. **Copy** the stage's files to one staging folder on the NVMe. Ollama's import is made on the hard drive first.
   Strata ties its prepared files to their path, so for D, E3 and E2 that happens in the staging folder. It's in the table below. For D it reads shard 1 from the hard drive once, while preparing, and never while running.
3. **Verify** the sha256 of each NVMe copy against the recorded one. Resolve every path with `readlink -f` and log it. At every start the runner also checks each file the engine has open or mapped. A model path on the hard drive stops the run.
4. **Run** the stage. Free space is logged every second; under 30 GiB stops it.
5. **Remove** the staged copies, and nothing else, by exact path, one at a time. `run_bench.py plan` prints every one: they're all under `/home/minotaur/qwen4-bench-2026-12/stage/`. First the
   canonical file is re-hashed; if it doesn't match, the copy stays and the run stops. Strata's prepared files aren't deleted. They're moved to `/mnt/llmdata/qwen4-bench-2026-12/kept/`.
6. **Confirm** free space is back to where it started.

**Peak space, from 88.97 GB (82.86 GiB) free on 2026-12-27,** after the Dory test's Qwen 3.6 file was replaced with a link:

| Stage | On the NVMe | Size | Left free |
|---|---|---:|---:|
| 1 and 7: C, B | UD-Q4_K_M + table | 35.18 GB | 53.78 GB (50.1 GiB) |
| 2: D | Strata's prepared copy + table, plus up to ~2 GB of draft files | up to 37.5 GB | 51.5 GB (47.9 GiB) |
| 3: A2 | Ollama's import | 35.18 GB | 53.78 GB (50.1 GiB) |
| 4: A | Ollama's default with its vision file | 36.98 GB | 51.98 GB (48.4 GiB) |
| 5: E3 | v3 + table + MTP + reader, plus up to 6.5 GB Strata prepares | 34.6 GB | 54.4 GB (50.6 GiB) |
| 5: F3 | UD-IQ2_M + table | 26.61 GB | 62.35 GB (58.1 GiB) |
| 6: E2 | v2 + table + MTP + reader, plus up to 6.5 GB Strata prepares | 30.8 GB | 58.2 GB (54.2 GiB) |
| 6: F2 | UD-IQ2_XXS + table | 23.40 GB | 65.57 GB (61.1 GiB) |

**Every stage passes.** The tightest leaves about 47.9 GiB (51.5 GB), against a floor of 30 GiB. The 6.5 GB is what we measured
in the load tests, drafting on included. The 2 GB for D is ours. Engines stay on the hard drive. If they're copied to the NVMe too, that's under 10 GB, and the tightest stage still leaves over
38 GiB. The check in step 1 uses the real figure on the day.

## G7 Order

One model's files are on the NVMe at a time, so arms run in stages, not interleaved. Each stage is copy, verify, run, remove:

1. Shared file: **C** (first), **B**, then the sweep.
2. Strata's prepared copy: **D**.
3. Imported copy: **A2**.
4. Ollama default: **A**.
5. v3 pair: **E3**, then **F3** and its sweep.
6. v2 pair: **E2**, then **F2** and its sweep.
7. Shared file, copied again: **C** (last), as the drift check.

Quality items for an arm run after its drafting-off cells and before drafting is turned on, on their own fresh server. Within an arm, the cell order is shuffled with a fixed seed written in the lock.

**Estimated run time.** These are estimates, not measurements. They assume 3 warm-ups per cell, about 400 tok/s prefill and 34 tok/s decode for tuned llama.cpp and Strata (from our
December readings on this card), 150 and 20 for Ollama and default llama.cpp, 1.5 to 3 minutes per server start, and 15 minutes per stage to copy, hash and remove.

| Stage | Arms | About |
|---|---|---:|
| 1 | C, B, sweep | 5 h |
| 2 | D, with preparation | 2 h |
| 3 | A2, with import | 3 h 15 min |
| 4 | A | 3 h 15 min |
| 5 | E3, F3, sweep | 3 h 30 min |
| 6 | E2, F2, sweep | 3 h 30 min |
| 7 | C again, drafting off | 1 h |
| | **Total** | **about 21 to 22 h** |

If every cell needs 5 warm-ups, add about a quarter: 27 h. Reruns are extra.

## G8 Scoring and predictions

**The split, for prefill and decode separately, drafting off:**

E3÷A = (A2÷A) × (C÷A2) × (D÷C) × (E3÷D)

That's Ollama's recipe, Ollama to tuned llama.cpp, Strata's engine, and the smaller file. Each step's share is log(step) ÷ log(E3÷A), so the shares add to 100%. A step
can be negative. **If any step is below 0.95, the page shows the plain ratios and no percentages.** The same split is shown for E2 as a second line. If E3÷A is under 1.10, no shares are given.

**The engine, for claim 2, is Ollama to Strata on the same file: D÷A2 = (C÷A2) × (D÷C).** The four causes are still reported one by one:

| Cause | Ratio |
|---|---|
| Ollama's own file | A2÷A |
| Ollama to tuned llama.cpp | C÷A2 |
| Strata's engine | D÷C |
| Smaller file | E3÷D |

**Cross-check:** the smaller file measured in llama.cpp (F3÷C) and the engine measured at the small size (E3÷F3). Here the engine for claim 2 is
(C÷A2) × (E3÷F3). If either share differs from the first route by more than 15 points (or, where no percentages are given, either ratio by more than 15%), the answer is "engine and file size interact", with both routes shown. The same check runs on E2 and F2. The size gaps in G4 are printed beside
each pair, so small differences mean nothing. F3 is 4.4% smaller than v3 without the draft layer, which slightly favours llama.cpp, and the page says so. C÷B is reported as what the flags are worth.

**v3 against v2:** E3÷E2 at each of the four lengths, prefill and decode apart. A gap under 10% at any length is "about the same", not a win. It only counts as a flip if one file wins by 10% or more at one length and the
other does at another. Strata's source notes do record a flip with length on a 12 GB RTX 5070, but between its two *engines*, both running v2: the main engine was
slower on very short prompts and faster at 4K and 16K. With one route left, that flip may be gone. F3÷F2 shows what file size alone does in llama.cpp.

**Headline cell:** the 4,096-token prompt, median of 5, geometric mean of prose and code. The other lengths are shown beside it.

**Tolerances**
- A difference counts at 10% or more with ranges that don't overlap. Otherwise it's "about the same".
- The two C runs must agree within 5% on every headline figure. If not, the arms are rerun once; if it fails again, results ship with that stated. The runner doesn't start that rerun itself.
- A cell with more than 10% between its fastest and slowest repeat is rerun once, then reported with its range. Both runs are kept.
- D must match C's answer on at least 5 of 6 fixed sanity prompts before it's timed. They're in `extra_prompts.json`; answers are compared as lower-case letters, digits and commas. If not, D is reported as not comparable.
- A crash or out-of-memory is a result, not a void.

| # | Prediction | Passes if |
|---|---|---|
| P1 | C decodes at 30 to 37 tok/s (we published 33.7) | C's lowest-`-ncmoe` sweep reading at 32K (512-token prompt), drafting off, in band |
| P2 | Tuning helps long prompts | C prefills 16K at least 1.5x as fast as B |
| P3 | Strata reads prompts faster | D prefills 4K at least 1.5x as fast as C |
| P4 | For decode, the smaller file is worth more than the engine | E3÷D > D÷C |
| P5 | For prefill, the engine is worth more | D÷C > E3÷D |
| P6 | The smallest file nearly fits the card | F2 loads at 4K with `-ncmoe` 4 or less |
| P7 | The small files score lower | E3, E2, F3 and F2 all below C, out of 60 |
| P8 | On one engine route, v2 decodes faster than v3, with no flip | E2 ÷ E3 is 1.10 or more on decode at all four lengths, drafting off. Any length under 1.10 is "about the same" and P8 fails |

P7 passing isn't proof of a quality loss. With 60 paired items, a gap under about 15 points could be chance, so the page only claims a loss if an exact paired test gives
p < 0.05. C against D checks that the engine alone doesn't change the score.

## G9 What changes on the site

- **A new article** with measured figures only, whichever way it goes. Result boxes in `qwen-4-35b-a3b-rtx-3090-3060` and `strata-vs-llama-cpp-rtx-3060`.
- **Claim 2 holds** if D÷A2 is larger than (A2÷A) × (E3÷D), on both routes. That's the same as an engine share over 50%, and it still works when no percentages are shown. **Fails**
  otherwise. **Interact:** we say it can't be split cleanly.
- **The headline names the largest of the four causes,** whatever claim 2's result. If the top two are within 10% of each other, it names both. "Mostly the smaller file" is only used if E3÷D is the
  largest cause and its share is over 50%. An engine share under 50% isn't enough.
- F3 is shown as the way to get the smaller-file gain in llama.cpp.
- **An arm that doesn't fit cleanly** is named as such in the first table that shows it.
- Calculator step 4 uses the sweep. `benchmarks.json` gets rows only for figures the page quotes.
- Everything is staged for Mark's review first.

## G10 Limits

- One card, one PC, one model. DDR4-2133 and PCIe 3.0 are slower than many builds, and this model runs partly in system RAM, so ratios may differ elsewhere.
- One user, one request at a time.
- Stages aren't interleaved. Drift is only checked with C.
- **v3 against v2** is answered for this card and the locked Strata version only.
- A warmed-up server has seen the same text several times, which suits an engine that adapts. The first-request column is the check on that.
- A and E3 are what each project ships, so their files differ in recipe as well as size.
- 60 easy items can't rank these files. They can only catch a large drop.
- Strata's published figure for Compact (same next word as the original 89.3% of the time) is theirs, not ours.

## G11 Before the lock

**Mark's five checks, 2026-12-27**

| Check | Result |
|---|---|
| a. Ollama's drafting off on its own file | Yes. Docs, source and log agree (G5). The split starts at A |
| b. Strata's drafting-off means zero guesses | Rule is zero, not under 5%. D and E3 made none |
| c. D with drafting on | Works. It guesses from repeated text only (G5) |
| d. Strata version | v0.2.44, frozen. #11906 re-read, below |
| e. 30 GiB free at every stage | Yes. The tightest leaves about 47.9 GiB, and the runner checks before each stage and every second |

**Strata version: closed.** v0.2.44 is still the newest release and is frozen. Issue #11906, re-read at the freeze: still open, one user's report, nothing new since 04:55 UTC on 12-27. It
reports 20-26 tok/s with engine 0.1.94 on a 12 GB RTX 5070, against 80-114 with 0.1.79. A contributor traced the slow start to little free RAM: Strata's expert cache shrank and its 10 GB of
experts in RAM weren't built at all. The reporter's normal start, with 22 GiB free, looked healthy but was never timed. So it isn't confirmed upstream, and **E3-old isn't run**. Our guard: log Strata's
expert cache size and free RAM at every start. In our load tests the cache filled normally (G12).

**Closed 2026-12-27**
- Quality items, scorer, client and shuffle seed (20261227) are written and hashed in `strata-vs-ollama-qwen4-3060-kit/SHA256SUMS`. The scorer passes its self-test here and on Rushuna: 60 right
  answers pass, 60 wrong ones fail, and scored code can't open a socket.
- Lookup table for Compact: Strata's own copy (G4). Hashes matched on Rushuna and Miu.
- Ollama imports the two-part file without merging, if it's given a real folder holding both parts. It refuses the first part alone, and it refuses links.
- Ollama's drafting and table questions: answered in G5.
- Prompt texts: cut to exactly 128, 1,024, 4,096 and 16,384 tokens, prose and code, and hashed in the kit (`prompts.json`, `52545c9055df3d9b…`). All three engines count the same number. Every arm's
  replies ran to the full 256 tokens on all eight. The texts stop mid-passage and most replies simply carry on.
- Compact: v3 is the main arm, v2 the second (Mark).
- Ollama v0.40.26 downloaded to its own folder, checksum matched.
- NVMe space: the Dory test's `Qwen3.6-35B-A3B-UD-Q4_K_M.gguf` is now a link to the hard drive copy. The hard drive and Miu copies were re-hashed first and both match
  (`ac0e2c1189e055fa…`).

**Load tests** (Mark approved them on 2026-12-27) check that files load and that switches work: 16 tokens out, all experts in system RAM where the engine allows it, no
speeds used to set or move a prediction. Predictions were written on 2026-12-26. P1's cell, P7's file list and P8 date from 2026-12-27. All before any load.

**Go conditions**
- Ollama's system service still stopped. Nobody else on the rig.
- Every file hash-matched, and the space check in G6 passes for every stage. The Strata load through a symlink that rule (ai) asks for is done (D, E3 and E2).
- Load tests and rehearsals pass. Every engine version is frozen: a release that comes out after the lock isn't used. Then this text is hashed and locked, and the scored runs start.

## G12 Load-test results, 2026-12-27

16 tokens out, then one 256-token reply to each of the eight prompts. **No speeds are recorded here and none changed a prediction.** Strata and Ollama print speeds in their own logs, so some were seen
while reading those logs for settings. Predictions P1 to P8 are word for word as they were before.

| Arm | Loads, answers "Paris", no thinking | Prompt counts exact and 256 tokens out | Draft layer with drafting off | K/V | Card |
|---|---|---|---|---|---:|
| C, all experts in RAM | yes | 8 of 8 | not used | 16-bit | 4,863 MiB |
| D | yes | 8 of 8 | not loaded | 16-bit | 11,365 MiB |
| A2 | yes | 8 of 8 | not used | 16-bit | 10,871 MiB |
| A, without its reader | yes | 8 of 8 | not used | 16-bit | 10,813 MiB |
| E3 | yes | 8 of 8 | not loaded | 16-bit | 11,329 MiB |
| E2 | yes | 8 of 8 | not loaded | 16-bit | 11,319 MiB |
| F3, all experts in RAM | yes | 8 of 8 | not used | 16-bit | 3,991 MiB |
| F2, all experts in RAM | yes | 8 of 8 | not used | 16-bit | 3,909 MiB |

- **Strata with all guessing off** (`suffix-draft=0`, clean folder): D and E3 each passed 8 of 8 again, with 0 guesses and no draft layer loaded. E2 wasn't repeated in a clean folder; the runner checks it on every cell.
- **Engine route:** D, E3 and E2 all ran the same program, with the same package hash.
- **Added in the evening, all from the hard drive:**
  - **A, drafting off on Ollama's own file:** with `draft_num_predict: 0` the log says "no implementations specified for speculative decoding" and the start command has no drafting flag. The same request
    without it loads `draft-mtp`, and 10 of 15 guesses were accepted.
  - **D with drafting on:** loads, answers "Paris" with no thinking, exact prompt counts and 256 tokens on 8 of 8 prompts, card 11,367 MiB, in the folder that had just run with drafting off. Settings are in G5. Drafting off, before it: no draft layer, 0 guesses.
- **Unscored rehearsals of the runner,** 16 tokens out: C and B from the NVMe; A2, A, E3 and D from the hard drive. Every one that should run with drafting off made 0 guesses, and drafting on made some.
  All six passed the fit gate. C's lowest `-ncmoe` at 32K came out at 27 with drafting off and 29 with it on. The scored run searches again. D matched C on 5 of 6 sanity prompts, the minimum: C answered one in a full sentence and D in one word. During one
  D start, swap reached about 1.1 GB, so D is tight on this PC's RAM. A first try at the gate failed for C and B because an unrelated copy of ours was reading the
  hard drive at the same time, so it was repeated on a quiet machine.
- **Strata's expert cache at start:** D 3,856 of 10,240 experts (29.5 GiB of RAM free), E3 6,617 (29.3 GiB free), E2 9,655.
- **Strata's defaults on this card:** `--mtp`, `--spec 3 --spec-long-ctx 3072`, `--kv int8`, picture reader on. Its help text says the draft layer isn't used on a card of 12 GB or less. It is.
- **Files read through links:** Strata and llama.cpp accept them.
- Ollama's shared-file table came from the NVMe through a link; its model part came from the hard drive.
