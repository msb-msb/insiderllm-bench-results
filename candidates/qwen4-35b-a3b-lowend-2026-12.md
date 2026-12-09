# Qwen4-35B-A3B on low-end hardware: a 4 GB GTX 1650 and two CPU-only boxes (pre-registration)

Status: **LOCKED 2026-12-09 10:35 PT** (Mark's go, on draft `322535ea`; only this status line changed). No scored invocation
has run. Anything added from here goes at the end as a dated amendment. The sha256 of this file is in `qwen4-35b-a3b-lowend-2026-12.md.sha256`. Builds and load tests done 2026-12-08 (Miu) and 12-09 (luvia, uncho) (G11; amendments marked 12-08 and 12-09). Bands and predictions were written on 2026-12-07 between 10:45 and
11:30 PT and committed in `993ce6f3`, before any Qwen 4 invocation on Miu, luvia or uncho and before any load test on them. Their only inputs are:
- the GGUF headers (per-token bytes, computed from tensor offsets);
- published records: the 09-11 GTX 1650 page, the sub-3b CPU run, and the 12-04 Qwen 4 3090/3060 run and its explorations;
- the stream bandwidth reference.

Mark's decisions on G12 (2026-12-07) are recorded there. Machine names only: this file goes public byte-exact if locked.

Machines:
- **Miu:** GTX 1650 4 GB (TU117, 128 GB/s, PCIe 3.0 x16, drives the desktop). i7-8086K 6C/12T, 64 GB DDR4-2667 dual channel,
  Samsung 980 PRO NVMe. **It's the same GTX 1650 the 09-11 page measured in Rushuna's box** (Mark, 2026-12-07), so against that page
  only the host changed: RAM, CPU, board, driver and desktop.
- **luvia:** i7-6700T 4C/8T, 2 × 8 GB DDR4-2133 dual channel (15 GiB usable), CPU only, 128 GB DRAM-less NVMe.
- **uncho:** i7-6700T 4C/8T, 1 × 8 GB DDR4 single channel (7.6 GiB usable), CPU only, same NVMe model.

Tamanna and Rushuna are not in this run (CC#3's video run).

Records this builds on:
- `docs/bench-results/qwen4-35b-a3b-2026-12/`: lock 09b413cd + A1, A2, its explorations, and the b13012 MTP recheck.
- `docs/bench-results/rushuna-1650-qwen36-ncmoe-2026-09-11/`: the GTX 1650 page,
  `/guides/qwen3-6-35b-a3b-gtx-1650-4gb-vs-rtx-3060/`. Measured **in Rushuna's slot** (i7-7700, 31 GB DDR4-2133), with the same card that is now in Miu.
- `docs/candidates/sub-3b-speed-2026-12.md` and its results: luvia and uncho CPU figures.
- `docs/bench-rigs-memory-bandwidth.md`: stream read bandwidth for Miu and Rushuna.

## G1 Claims under test

| # | Claim | Source | Scored by |
|---|---|---|---|
| C1 | "The table doesn't need your GPU": Qwen 4 runs on a 4 GB card with the n-gram table off the card | our 12-04 article (24 and 12 GB cards only) | P-M4, P-M5 (fit), P-M2 |
| C2 | Lazy mode means the 11.5 GB table costs no RAM: Qwen 4's resident need is the model proper only | our 12-04 article, llama.cpp v1.1.1 `--lazy-mode` | P-L1, P-L2, P-U1 |
| C3 | "Don't use `-lzm off` when RAM is short: the table crowds the model out of the page cache" | our 12-04 article (3060 box, 31 GiB) | P-L2 |
| C4 | Qwen 4 is about as fast as Qwen 3.6 when the experts live in RAM (3060 box: 0.87×) | our 12-04 article | P-M2, P-L4 |

## G2 Questions

1. Does Qwen 4 fit a 4 GB card at UD-Q4_K_M and at UD-IQ1_S, with every expert in RAM and the desktop running?
2. What does a 16 GB and an 8 GB CPU-only box get from Qwen 4 IQ1_S with the table lazy, against Qwen 3.6 Q4, which doesn't fit either box?
3. Where should the table live on each tier: lazy from NVMe, or in RAM?

## G3 Rigs and state each needs (sudo steps are Mark's)

| Rig | State needed | Owner check 2026-12-07 |
|---|---|---|
| **Miu** | **Not before Mark's apt upgrade and reboot this afternoon**, after the newsletter ships. After the reboot: driver recorded (580.196.11 before the upgrade); apt timers held for the window; lightdm stays up (display attached is the condition, as in sub-3b C4); browsers and other GPU clients closed by Mark; `nvidia-smi` idle VRAM and `MemAvailable` recorded before every invocation; swap cleared before the run and gated (12-08, below the table). | Mark's daily machine: 43 GiB RAM in use and 299 MiB VRAM at 10:45. Runs only when Mark says the desktop can be idle. |
| **luvia** | Disk done: Mark extended the root LV on 12-07, leaving 64 GB free on `/`. Models are staged one model at a time; the largest set is the IQ1_S shard 1 plus the Q4 pair, 44.9 GB. **Ollama stopped** before the first scored invocation: it's an enabled system service running as user `ollama`, and stopping it needs sudo, so Mark runs `sudo systemctl stop ollama` on request and the stop is noted in the record. Load tests may run with it idle. It's re-enabled after the run. mycoswarm idle, recorded. apt timers inactive (they read inactive 12-07). Swap is off for the scored window (Mark: `swapoff -a` before, `swapon -a` after; approved 12-09). Governor `powersave`, as found. | **Free.** Mark released the story-ladder-02b hold on 2026-12-07: 02b waits on his held-out set, which isn't coming soon. |
| **uncho** | Disk done: Mark extended the root LV on 12-07, leaving 71 GB free on `/`. Both models (43.4 GB) are staged together. mycoswarm idle. apt timers inactive. Swap is off for the scored window (Mark, as on luvia). Governor `powersave`. | Free (no session holds it). Held by insiderllm-1f 23:06–23:21 UTC for an LM Studio error-reproduction run (Mark's go), then released: "LM Studio installed, stopped". That is llmster 0.1.4+1 in `~/.lmstudio` (3.9 GB), with no daemon, server or autostart. `~/bench/qwen4-lowend` was never written to; the 3 staged files re-verified OK 23:18Z (the IQ1_S shard 2 is the stage script's symlink to the shared table). `/` is 27 GB free (was 31). Swap was 87 MiB after teardown; Mark ran `swapoff -a && swapon -a` on 2026-12-07 and it read 0 B then; superseded by the swap-off rule. |

**Miu after the reboot (2026-12-08, 11:54 PT):**
- Booted 2026-12-07 18:53 PT, kernel 6.8.0-155. Driver **580.196.11**: the 12-07 apt upgrade didn't touch the NVIDIA packages.
- apt timers are **still active** (apt-daily next 15:37 today, apt-daily-upgrade 06:56 tomorrow). Holding them for the scored window is
  still Mark's step.
- **NVIDIA driver and kernel held back from unattended upgrades (12-09):** Mark installed `/etc/apt/apt.conf.d/51unattended-upgrades-nvidia`,
  the same nine-pattern blacklist as Tamanna's. `apt-config` shows all nine, and Mark's dry run applies them as -32768 pins, with NVIDIA's CUDA repo (the
  source of 580.196.11) already excluded. It doesn't stop a manual `apt upgrade` or other packages' upgrades, so the timer hold above still applies.
- GPU clients at idle: Xorg 429 MiB and Thunderbird 20 MiB, so the idle reading is 522 MiB. Brave was open, with MemAvailable at
  30.7 GiB. PCIe idles at gen 2 x16 (P5).
- **Swap during the load tests:** swap was 0 B at 11:54. M-Q4-c40-lazy wrote 9.9 GiB to swap (pswpout delta) and M-IQ1-c40-ram another
  1.4 GiB, which left swap at 9.8 of 10 GiB, at swappiness 10 with MGLRU on. MemAvailable never dropped below 30 GiB. Named
  processes account for about 3 GiB of the swapped pages (Brave 1.6 GiB). The cause isn't established. Those swap writes go to the
  same NVMe the arms read from, so the scored run gets the gate below.
- **Miu swap gate (added 12-08, approved by Mark 12-09):** before the scored run, Mark closes the browsers (as above) and runs `swapoff -a && swapon -a`. Each
  invocation records swap used before and after, plus the pswpout delta. An invocation with pswpout above 1 GiB is void and runs again
  once, after another swap clear. A second void is reported as "not scored (swap)".

Before 12-07 both root LVs were 58.1 GB on a 116.2 GB partition. Both now fill the partition.

## G4 Software and files

**llama.cpp:** v1.1.1, commit `1579b02545274244eb159d204218d8dfab37baf0` (b12977), the 12-04 run's pin, so the rows compare directly.
- The b13012 recheck (12-05) found no change between the two builds to CUDA GET_ROWS for IQ4_NL, table placement or lazy mode.
- **Miu:** CUDA 12.8, `CMAKE_CUDA_ARCHITECTURES=75`, `GGML_NATIVE=OFF`, `-DLLAMA_USE_PREBUILT_UI=OFF`, built after the reboot.
  - **Built 2026-12-08 12:15 PT** in `~/qwen4-lowend-2026-12/llama.cpp` by `miu/build-miu.sh` (full clone; HEAD `1579b025`, v1.1.1,
    count 12977; gcc 13.3, nvcc 12.8.93).
  - sha256: llama-bench `baa558a4…d650d`, llama-server `67a272c1…0645`, libggml-cuda.so.1.2.0 `6954d176…10f8b`. Full values are in
    `miu/build-miu.out`.
- **luvia and uncho:** CPU builds `-DGGML_NATIVE=ON -DGGML_CUDA=OFF` in `~/bench/llama.cpp-1579b025`. Their existing `94be107a`
  builds predate `qwen4exp`.
- Build logs and sha256 of the binaries go into the record.

**Files** (invariant ae). Canonical store: LLM_repo on Rushuna, which can't be touched. Copies therefore come from the Miu mirror
`/media/minotaur/Storage_Disk_1/LLM_repo/`, checked against its `SHA256SUMS`. Those match the HF-published values for the Qwen 4 files.

| file | bytes | sha256 | used as |
|---|---:|---|---|
| `unsloth-Qwen4-35B-A3B-GGUF/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf` | 23,664,328,800 | `e726deb2…7d76` | Q4 model proper |
| `unsloth-Qwen4-35B-A3B-GGUF/Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf` | 11,520,258,240 | `419b9385…dc4b4` | n-gram table (IQ4_NL), shard 2 for both quants |
| `unsloth-Qwen4-35B-A3B-GGUF/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf` | 9,752,076,384 | `83f6df72…9a96` | IQ1_S model proper. Shard 2 is a symlink named `…-UD-IQ1_S-00002-of-00002.gguf` to the table above. |
| `from-miu/bench-models/Qwen3.6-35B-A3B-UD-Q4_K_M.gguf` | 22,134,528,992 | `ac0e2c11…1a61` | control (the 09-11 page's file) |

The full hashes are in the record's `SHA256SUMS.repo`.

**Working copies:**
- **Miu:** `~/bench-models/qwen4-lowend-2026-12/` on the NVMe. Copied and verified 2026-12-07; see the copy log in the record.
- **luvia and uncho:** `~/bench/qwen4-lowend/`, staged 2026-12-07 from Miu's verified copies and sha256-checked on each rig against the
  repo values (`staging/` in the record).
  - luvia: IQ1_S shard 1, the table and Q4 shard 1 (44.9 GB). The control goes in after IQ1_S shard 1 is deleted.
  - uncho: the IQ1_S pair and the control (43.4 GB).

**Per-token bytes from the headers** (the basis of every speed band):
- Routed experts are counted at 8/256 per token.
- `token_embd` and the table are counted as row lookups, and the MTP layer (`blk.40`) is excluded.
- Script and output: `docs/bench-results/qwen4-lowend-2026-12/active_bytes.py` and `active-bytes.txt`.

| file | dense, read every token | routed, read per token | CPU-only bytes/token | resident need (all but the table) |
|---|---:|---:|---:|---:|
| Qwen4 UD-Q4_K_M | 2.560 GB | 0.630 GB | 3.190 GB | 23.06 GB |
| Qwen4 UD-IQ1_S | 1.569 GB | 0.231 GB | 1.801 GB | 9.25 GB |
| Qwen3.6 UD-Q4_K_M | 2.015 GB | 0.612 GB | 2.626 GB | 22.12 GB |

Dense tensors are mostly Q8_0, plus Q4_K and Q5_K in IQ1_S. BF16 is 0.03 GB.

## G5 Arms and settings

**Placement words** (checked in the pinned source, `llama-model-loader.cpp` and `llama-mmap.cpp`):
- **table lazy** (`-lzm on`): the table's byte range is left out of the load-time prefetch and marked `MADV_RANDOM`. Rows fault in from
  the file on first use. The log prints `tensor per_layer_token_embd.weight … lazy read enabled`.
- **table in RAM** (`-lzm off`): the whole file, table included, is pre-faulted into the page cache at load (`MAP_POPULATE`). It's page
  cache, not an anonymous copy, so it competes with the model's pages for RAM. There is no `lazy read enabled` line.
- **experts in RAM** (`-ncmoe 40`): every routed expert on the host. On the CPU rigs everything is on the host.

**`-v` on every invocation (added 12-08, approved by Mark 12-09):** llama-bench discards the loader's INFO log unless `-v` is given
(`llama-bench.cpp:2256` in the pinned source), so without it the `lazy read enabled` line never reaches stderr and rule 2 would void
every `-lazy` arm. `-v` only adds log output; every base below runs with it. The 12-04 run didn't check the line.

**Miu, llama-bench** `-ngl 99 -fa 1 -p 512 -n 128 -d 0,4096 -r 3 -t 6 -lm mmap -v`:

| arm | file | placement | flags beyond the base | RAM gate (`MemAvailable` at start) |
|---|---|---|---|---|
| M-C36-c40 | Qwen3.6 Q4 | control, all experts in RAM | `-ncmoe 40` | ≥ 26 GiB |
| M-C36-c38 | Qwen3.6 Q4 | control, the page's best fit | `-ncmoe 38` | ≥ 26 GiB |
| M-Q4-c40-lazy | Q4 | experts in RAM, table lazy | `-ncmoe 40 -lzm on` | ≥ 26 GiB |
| M-Q4-c40-ram | Q4 | experts in RAM, table in RAM | `-ncmoe 40 -lzm off` | ≥ 38 GiB |
| M-IQ1-c40-lazy | IQ1_S | experts in RAM, table lazy | `-ncmoe 40 -lzm on` | ≥ 14 GiB |
| M-IQ1-c40-ram | IQ1_S | experts in RAM, table in RAM | `-ncmoe 40 -lzm off` | ≥ 24 GiB |
| M-IQ1-fit | IQ1_S | smallest `-ncmoe N` that completes d=4096, table lazy | `-ncmoe N` (search 38, 36, … until a failure) | ≥ 14 GiB |

- **If an arm misses its RAM gate**, it is reported as "not run (RAM gate)", not scored.
- **If M-Q4-c40-lazy fails at `-ngl 99`** with the desktop's idle VRAM, a fallback arm M-Q4-ngl runs instead. It steps `-ngl` down from
  40 by 2 at `-ncmoe 40` until d=4096 completes, and M-Q4-c40-ram reruns at that `-ngl`. That outcome is a fit result for P-M4,
  not a failure of the run.

**`--repack 0` on every luvia and uncho invocation (added 12-09, approved by Mark 12-09):** on AVX2 CPUs llama.cpp by default copies Q4_K weights into
anonymous memory (`CPU_REPACK` buffer), which can't be dropped like page cache. The buffer is 0.9 GiB for IQ1_S, 6.8 GiB for Q4 and
11.3 GiB for Qwen 3.6, so U-C36 can't fit uncho's RAM and L-Q4-lazy swapped on luvia (G11). The bands assume mmap'd weights. Miu's
load-test logs show no such buffer with the experts placed by `-ncmoe`. The reason is memory; load-test speeds had been seen when this was proposed.

**luvia, llama-bench** `-p 512 -n 128 -d 0 -r 3 -t 8 -lm mmap --repack 0 -v` (CPU build):

| arm | file | placement | flags | fits in RAM? |
|---|---|---|---|---|
| L-IQ1-lazy | IQ1_S | table lazy | `-lzm on` | yes: 9.25 GB in 15 GiB |
| L-IQ1-ram | IQ1_S | table in RAM | `-lzm off` | no: the whole 21.3 GB pair is pre-faulted into 15 GiB |
| L-Q4-lazy | Q4 | table lazy | `-lzm on` | no: 23.06 GB. Same-quant control for C4; see G12 |
| L-C36 | Qwen3.6 Q4 | control | none | no: 22.12 GB |

**uncho, llama-bench** `-p 512 -n 128 -d 0 -r 3 -t 8 -lm mmap --repack 0 -v` (CPU build):

| arm | file | placement | flags | fits in RAM? |
|---|---|---|---|---|
| U-IQ1-lazy | IQ1_S | table lazy | `-lzm on` | no: 9.25 GB in 7.6 GiB, so part streams from NVMe |
| U-C36 | Qwen3.6 Q4 | control | none | no: 22.12 GB |

There is no RAM arm on uncho: the table alone (11.5 GB) is larger than its RAM. There is no Q4 arm on uncho either, because RAM
doesn't allow it.

`-d 0` only on the CPU rigs: a 4,096-token depth fill would cost 3–20 min per invocation on the streaming arms. `-t 8` is used because
tier-01 found +4–5% on luvia at 8 threads and no change on uncho.

## G6 Per-arm protocol and what is recorded

The 12-04 harness (`q4bench.py`) is reused with new rig configs, as `lowbench.py`, written after approval.

**Warm protocol:**
- Every arm's files are evicted with `posix_fadvise(DONTNEED)`, checked with mincore.
- One discarded warm-up invocation follows: `-p 0 -n 32 -r 1 -v`.
- Then the scored invocation.
- Three scored invocations per arm, rotated as on 12-04: order A, then reversed, then A.
- The resident fraction of each file is recorded before every invocation.

**Sampled at 0.5 s:**
- VRAM peak and pre-invocation idle (Miu);
- child VmHWM, RssAnon, RssFile;
- `MemAvailable` min and `Cached` max;
- pswpout delta;
- bytes read from the NVMe (`/proc/diskstats`).

**Time box:** one invocation may run 60 min. A timeout is recorded as `rc=timeout` and scores below any decode band.

**Watchdog on luvia and uncho (kept from the load tests, 12-09):** the child runs at `oom_score_adj` 1000 and is killed if its RssAnon
passes 6 GiB on luvia or 3 GiB on uncho (load tests with `--repack 0`: 163 MiB or less), or if swap-out passes 256 MiB. A kill is recorded as
`rc=watchdog` and scores as a timeout does. The 60-minute time box replaces the load tests' 20 minutes.

**Disk guard:** abort if `/` drops below 3 GiB free.

**Signals:**
- llama-bench JSON `avg_ts` per test; an arm's figure is the mean of its 3 invocations, with min..max shown.
- Sampler peaks.
- The `lazy read enabled` line in each invocation's stderr, which must be present in `-lazy` arms and absent in `-ram` arms
  (rule 2; an invocation that fails this is void).

## G7 Order

**Run order:**
- The three rigs run in parallel, since they are separate machines.
- **luvia** (order set by Mark, 12-09, because the control doesn't fit beside the IQ1_S file on its disk):
  1. the IQ1 arms, rotated L-IQ1-lazy / L-IQ1-ram, three scored invocations each;
  2. L-Q4-lazy, three scored invocations;
  3. delete luvia's working copy of IQ1_S shard 1, once step 1's results are saved to the record on Miu. The canonical copy stays in LLM_repo;
     the table and Q4 shard 1 stay on luvia;
  4. stage the Qwen 3.6 control from Miu's verified copy and check its sha256 on luvia. This waits until Miu has no invocation running, because
     the copy reads the NVMe that Miu's arms read;
  5. load-test the control on luvia (G11 item 5 settings, plus `--repack 0`). It must load and complete before any scored L-C36 invocation.
     If it fails, a dated amendment comes first;
  6. L-C36, three scored invocations.
- **uncho:** U-IQ1-lazy and U-C36 rotated.
- **Miu:** the C36 control first, then the Q4 pair rotated, then the IQ1 pair rotated, then M-IQ1-fit.

**Expected duration:**
- **Miu:** about 3 h, inside a window Mark gives.
- **luvia:** about 4 h.
- **uncho:** about 3 h, most of it U-C36.

## G8 Predictions and scoring

The model behind the bands is t/token = host bytes ÷ host bandwidth + GPU bytes ÷ GPU bandwidth (+ a Qwen 4 overhead). It is fitted to
the 09-11 page's two cards at `-ncmoe 40`:
- **Inputs:** 3060 35.6 ms, 1650 49.5 ms; 0.612 GB host and 2.015 GB GPU bytes per token; 3060 effective 300 GB/s.
- **Fitted values:** Rushuna host 21.2 GB/s (80% of its 4-thread stream read, 26.6), 1650 effective 97.8 GB/s.
- **Miu host:** 21.2 × 32.02 / 26.60 = 25.5 GB/s (6-thread stream).
- **Qwen 4 overhead:** 2.1 ms per token beyond bytes on the 3060 (40.3 ms measured vs 38.2 modelled), scaled to the 1650 as 6.4 ms.
- **CPU rigs:** effective bandwidth from sub-3b's implied generation bandwidth (luvia 24.4, uncho 14.5 GB/s), with a MoE efficiency of
  0.80–1.00.
- **NVMe streaming on the CPU rigs:** 0.4–1.0 GB/s effective for page-fault reads on a DRAM-less drive (assumed, not measured, which is
  why those bands are wide).

| # | Prediction | Band | Signal | Hit if |
|---|---|---|---|---|
| P-M1 | Qwen3.6 control on Miu's 1650, all experts in RAM | M-C36-c40 tg128 d=0 in **[19.5, 24.5]** tok/s (model: 22.4) | avg_ts | in band |
| P-M2 | Qwen 4 Q4 vs Qwen 3.6 on the 1650, experts in RAM | M-Q4-c40-lazy / M-C36-c40 tg128 d=0 in **[0.70, 0.88]** (model: 0.78; 3060 box 0.87; 3090 all-GPU 0.73) | avg_ts | in band |
| P-M3 | IQ1_S vs Q4 on the 1650, both c40 lazy | M-IQ1-c40-lazy / M-Q4-c40-lazy tg128 d=0 in **[1.45, 2.20]** (model: 1.82) | avg_ts | in band |
| P-M4 | Qwen 4 Q4's own VRAM at c40 | (peak − pre-invocation idle) in **[3,150, 3,400] MiB** (3060 box 3,337 headless; Qwen 3.6's 1650-vs-3060 gap −84). **Fit is reported** against the idle VRAM recorded: fits iff it completes d=4096 at `-ngl 99` | sampler | in band |
| P-M5 | IQ1_S's own VRAM at c40 | (peak − idle) in **[2,100, 2,550] MiB** (Q4's 3,337 minus 945–1,040 MiB of dense-weight difference, minus 84) | sampler | in band |
| P-M6 | Lazy costs little decode on Miu | M-Q4-c40-lazy / M-Q4-c40-ram **and** M-IQ1-c40-lazy / M-IQ1-c40-ram, tg128 d=0, each in **[0.95, 1.03]** (3090: 0.975 Q4, 0.976 IQ1) | avg_ts | both |
| P-M7 | Lazy costs little prefill on a slow card | the same two ratios at pp512 d=0, each in **[0.93, 1.02]** (lazy's per-token cost on the 3090 was about 62 µs, under 1% of a 1650 c40 token) | avg_ts | both |
| P-L1 | Qwen 4 IQ1_S on a 16 GB CPU box, table lazy | L-IQ1-lazy tg128 d=0 in **[8.0, 13.5]** tok/s (1.80 GB/token at 19.5–24.4 GB/s, plus IQ-kernel and hc overhead) | avg_ts | in band |
| P-L2 | `-lzm off` hurts when RAM is short (C3) | L-IQ1-ram / L-IQ1-lazy tg128 d=0 in **[0.30, 0.90]** (3060 box exploratory: 0.29 at d=0 including the ramp, 0.95 at 4K) | avg_ts | in band |
| P-L3 | Qwen3.6 Q4 doesn't fit 16 GB and streams | L-C36 tg128 d=0 in **[0.8, 4.0]** tok/s (37% of routed bytes from NVMe per token) | avg_ts | in band |
| P-L4 | Same-quant ratio when neither fits (C4) | L-Q4-lazy / L-C36 tg128 d=0 in **[0.70, 1.10]** (resident need 23.06 vs 22.12 GB; CPU bytes 0.82×) | avg_ts | in band |
| P-L5 | The headline: Qwen 4 IQ1_S on 16 GB vs Qwen 3.6 Q4 | L-IQ1-lazy / L-C36 tg128 d=0 in **[2.5, 15.0]** | avg_ts | in band |
| P-U1 | Qwen 4 IQ1_S on an 8 GB single-channel box | U-IQ1-lazy tg128 d=0 in **[1.5, 5.5]** tok/s (about 32% of routed bytes from NVMe; host 12–14.5 GB/s) | avg_ts | in band |
| P-U2 | Qwen3.6 Q4 on 8 GB | U-C36 tg128 d=0 in **[0.3, 2.0]** tok/s (about 77% of routed bytes from NVMe) | avg_ts | in band |
| P-U3 | IQ1_S vs Qwen 3.6 Q4 on 8 GB | U-IQ1-lazy / U-C36 in **[2.0, 12.0]** | avg_ts | in band |
| R1 | Reported, not scored | M-C36-c40 against the 09-11 page's 20.22 (different box: DDR4-2667 vs 2133, 6 vs 4 cores); M-IQ1-fit's N and decode; M-C36-c38 fit with the desktop up; pp512 on every arm; NVMe bytes read per invocation; load time for `-ram` vs `-lazy` arms; the default-repack finding (G9) | | |

Every ratio names its baseline (the denominator) in the text and is a mean of 3 invocations with min..max.

## G9 What changes on the site for each outcome

- **A new article** on Qwen 4 on a 4 GB card and CPU-only boxes, with measured figures only. It cross-links the 12-04 article and the
  09-11 GTX 1650 page. Neither is in the frozen 8.
- **The 12-04 article** gets one dated line pointing to it. That edit needs Mark's approval.
- **If P-M4 shows Q4 doesn't fit at `-ngl 99`** with a desktop: the article says what fits (the M-Q4-ngl result) and leads with IQ1_S
  for 4 GB cards.
- **If P-L2 holds:** the "don't use `-lzm off` when RAM is short" advice extends to 16 GB CPU boxes. **If it misses** (ratio > 0.90):
  we say the cost is small on this tier.
- **Reported finding: default weight repacking on low-RAM CPU boxes** (from the 12-09 load tests, not scored). By default llama.cpp copied Q4_K
  weights into RAM that can't be dropped like file cache: 6.8 GiB for Qwen 4 Q4 and 11.3 GiB for Qwen 3.6 Q4. On luvia (16 GB), Qwen 4 Q4
  pushed more than 1 GiB to swap before we stopped it. On uncho (8 GB), the Qwen 3.6 copy alone exceeds the RAM, and our watchdog stopped it. Both
  completed with `--repack 0`. Reader tip: on an 8–16 GB CPU-only box, turn repacking off for Q4_K models (`--repack 0` in llama-bench,
  `--no-repack` in llama-server and llama-cli). IQ1_S's copy is 0.9 GiB and loaded on both boxes by default. Qwen 3.6 at the default
  wasn't tried on luvia.
- **benchmarks.json rows** for the cells quoted.
- **No links into the frozen 8 before 12-16.** `vram-requirements-local-llms` is frozen. `what-can-you-run-4gb-vram` isn't, but edits
  there go through Mark.

## G10 Limits

- **Scope:** one build and one quant family (Unsloth UD). Speed only, no quality; IQ1_S quality isn't judged, and it's the quant most
  readers on this tier would run. Thinking off is irrelevant to llama-bench.
- **The CPU controls are not quant-matched** to IQ1_S. No Qwen 3.6 IQ1_S is in LLM_repo, so P-L5 and P-U3 compare what each model
  needs at its usable quant; see G12. L-Q4-lazy is the same-quant comparison on luvia.
- **Cross-rig comparisons are directional:** the same 1650 now sits in a different host from the 09-11 page (memory: DDR4 confound).
  M-C36-c40 against the page's 20.22 measures the host change only, and it is reported (R1), not scored.
- **The desktop on Miu's card** takes VRAM and some GPU time. That is the condition under test, recorded per invocation.
- **The NVMe streaming bands rest on an assumed page-fault read rate** for DRAM-less drives, not a measured one.
- **"Cold" isn't tested here.** Every arm is warm per G6, and the streaming arms can't be fully warm by design.

## G11 Go conditions and load tests (before the lock)

1. ~~Mark: decisions in G12.~~ Done 12-07.
2. ~~Disk~~: done 12-07. Mark ran `lvextend -r -l +100%FREE` on luvia and uncho.
3. ~~luvia cleared~~: the 02b hold was released 12-07. Ollama is stopped on luvia (Mark, sudo) before the first scored invocation.
4. ~~Builds at `1579b025` on all three rigs.~~ **Miu: done 2026-12-08** (G4). **luvia and uncho: done 2026-12-09** (`cpu/`; the two llama-bench
   binaries have the same sha256, `bd41c202…1596`).
5. **Load tests (rule 3)**, once each file is staged, at `-p 0 -n 16 -r 1` and before the lock (except L-C36, G7):
   - each file loads on each rig's pinned build;
   - on the CPU build, `-lzm on` prints `lazy read enabled` for `per_layer_token_embd.weight` and `-lzm off` doesn't;
   - on Miu, Q4 and IQ1_S load at `-ngl 99 -ncmoe 40` (or the Q4 fallback is noted).

   **Miu, done 2026-12-08 12:15–12:17 PT** (`miu/loadtest/`, run by `miu/loadtest-miu.py`). Conditions: desktop up, Brave open, files
   evicted before each invocation, `-p 0 -n 16 -d 0 -r 1 -t 6 -lm mmap -v`.
   - **All six arms loaded and completed, rc 0:** M-C36-c40, M-C36-c38, and the Q4 and IQ1_S pairs at `-ngl 99 -ncmoe 40`. Every layer
     was offloaded: 41/41 for Qwen 3.6, 42/42 for Qwen 4. The Q4 fallback (M-Q4-ngl) isn't needed at this context.
   - **The lazy line:** `per_layer_token_embd.weight (size = 10986 MiB) lazy read enabled` was present in both `-lzm on` arms and
     absent in both `-lzm off` arms. Rule 2 works on the CUDA build too.
   - **Peak VRAM** (idle 522 MiB): C36-c40 2,604, C36-c38 3,598, Q4 3,134 in both modes, IQ1_S 2,190 in both modes. At 16 tokens
     the KV cache is 6 MiB and compute is 17 MiB, so these figures are not the P-M4/P-M5 measurement. That comes from the scored
     invocation at p512 and d=4096, and so does fit, which needs d=4096. The bands are unchanged.
   - **The M-Q4-c40-ram gate** (≥ 38 GiB) passed at 40.7 GiB only because the swap-out just before had freed RAM. See the Miu swap
     gate in G3.
   - The load-test speeds are in the record and are not scored. M-IQ1-c40-ram's 12.36 tok/s follows the 1.4 GiB swap-out.

   **luvia and uncho, done 2026-12-09 09:54–10:01 PT** (`cpu/`). Files evicted first; `-p 0 -n 16 -d 0 -r 1 -t 8 -lm mmap -v`.
   - **With `--repack 0`, all five arms tried completed, rc 0:** L-IQ1-lazy, L-IQ1-ram, L-Q4-lazy, U-IQ1-lazy, U-C36. Peak RssAnon
     was 163 MiB or less.
   - **With repacking on (the default):** the three IQ1_S arms completed. A safety watchdog stopped the other two: U-C36 at 3.1 GiB of an 11.3 GiB
     `CPU_REPACK` buffer, and L-Q4-lazy twice, first at a 6 GiB cap set too low, then at 1 GiB of swap-out with a 9 GiB cap.
   - **The lazy line** was present in every `-lzm on` arm and absent in every `-lzm off` arm.
   - **L-C36 isn't load-tested yet:** its 22.1 GB file doesn't fit luvia's free disk beside the staged files. uncho's U-C36 doesn't stand in
     for it, because luvia's larger RAM changes page-cache streaming and the two have separate bands (Mark, 12-09). **It's the one load
     test that runs after the lock**, at G7 luvia step 5, before any scored L-C36 invocation.
   - **Swap:** even `--repack 0` arms wrote 60–126 MiB to swap, so swap is off on both rigs for the scored window (G3).

   No band may move after a load test. A file or arm that fails is handled by a dated amendment before any scored invocation.
6. Miu: after the reboot, the window comes from Mark; RAM gates per arm.

## G12 Decisions (Mark, 2026-12-07)

1. **The CPU-rig control: kept as drafted (a).** Each model runs at the quant a reader on that box can use: Qwen 4 IQ1_S (and Q4 on
   luvia) against Qwen3.6 UD-Q4_K_M. No Qwen 3.6 low-bit download.
2. **L-Q4-lazy on luvia: kept.** It's the same-quant CPU comparison (P-L4).
3. **Disk: the LVs were extended** on luvia and uncho by Mark on 12-07.
4. **The GTX 1650 in Miu is the card the 09-11 page measured** in Rushuna's box (Mark). Only the host changed. Miu's GPU UUID is
   GPU-6e1d7058-2369-65cb-5b21-611460dc2c31, recorded here because the 09-11 record has none.

## G13 Upstream MTP update (2026-12-07): no effect on this pre-registration

**What changed upstream:**
- Qwen pushed "Update MTP weights (1207)" to Qwen/Qwen4-35B-A3B as `e45bb9529f2e` (2026-12-07 12:22 UTC).
- Unsloth re-quanted the MTP layer the same day ("Official Qwen4 MTP update", 13:51–14:07 UTC; repo main `400b9113`). Their MTP
  README calls it the updated MTP (Dec 7) and doesn't name the source revision.
- On Unsloth's main:
  - both shard 1 files we pin have new sha256 values at unchanged sizes: UD-Q4_K_M `d37d1909…`, UD-IQ1_S `43560548…`;
  - the separate Q8_0 head is now `09ee7bbe…`;
  - shard 2 (the n-gram table, `419b9385…`) is unchanged.
- Unsloth's `MTP/graft_mtp.py` patches a file from our pinned revision `85a51187` to the new one by replacing **only the `blk.40.*`
  (MTP layer) byte range**. It refuses unless the header is byte-identical and both the old and new sha256 match. So the new shard 1
  files differ from ours only in the MTP layer's bytes.

**Effect here: none.**
- This pre-registration has no MTP arms.
- Every per-token byte figure in G4 already excludes `blk.40`.
- The MTP layer's size is unchanged, so any VRAM it takes at load (P-M4, P-M5) is the same.
- The pins stay at the 12-04 files (`e726deb2…`, `83f6df72…`), which keeps the rows comparable with the 12-04 record and needs no new
  canonical copy. Results will be described as applying to the current Unsloth files too, on the byte-range argument above.
- If Mark prefers to re-pin to the updated shard 1 files, that's an amendment before the lock. It needs the new files in LLM_repo first
  (ae), and it changes no band.

The MTP re-run itself belongs to the 12-04 bench. It ran on 2026-12-07 (`docs/bench-results/qwen4-35b-a3b-2026-12/explore-mtp1207/`).
Mark kept the low-end pins on the 12-04 files (no re-pin), 2026-12-07.
