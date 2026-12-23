# cubie-a7a-llm-2026-12: results

Scored against the locked pre-registration `docs/candidates/cubie-a7a-llm-2026-12.md` (commit `495dbcb9`, sha256
`1c7d5d2f…dfe991e`). Every number below can be recomputed with `python3 harness/score.py` from this folder. The
exploratory Qwen 4 run is at the end and is **not pre-registered**.

Run window: cubie CPU cells 2026-12-23 01:28-12:20 UTC, then cold load, sustained, and Vulkan until 12:38 UTC. luvia
ran 01:28-02:05 UTC. Fan on for every cubie cell. Room 23 °C. Cooldown: both cpu zones under 40 °C before each cell.
Waits were 0-20 s.

## Verdicts

| Prediction | Result | Verdict |
|---|---|---|
| G8-A decode T2-big d512 | M1 12.28, M2 5.91, M3 2.70, M4 4.56, M1-Q8 11.12 tok/s | **HOLDS** (5 of 5 inside band) |
| G8-B d4096/d512 in [0.70, 1.00] | M1 0.639, M2 0.783, M3 0.703, M4 0.797 | **3 of 4 hold**, M1 misses |
| G8-C pp512 T2-big | M1 45.56, M2 17.84, M3 6.63, M4 23.12 | **HOLDS** (4 of 4; M4 1.1 above the band floor) |
| G8-C pp4096/pp512 in [0.55, 0.95] | 0.843, 0.935, 0.949, 0.897 | **HOLDS** (4 of 4) |
| G8-D decode T8/T2 [0.85, 1.40] | median 0.927 | **HOLDS** |
| G8-D decode T6/T2 [0.55, 1.10] | median 0.716 | **HOLDS** |
| G8-D prefill T8/T2 [1.40, 2.60] | median 1.455 | **HOLDS** (near the floor) |
| G8-D prefill T6/T2 [0.60, 1.30] | median 0.781 | **HOLDS** |
| G8-E E4B Q4_K_M fit | d512 decode completed with heavy paging, but at 2.39 tok/s (predicted < 1.6) | **MISS** |
| G8-F Vulkan fails | pipeline creation error, abort, on every step | **HOLDS** |
| G8-G no throttling over 10-12 min | cpufreq cooling devices active in 79-83% of samples, cpu zones peaked at 65 °C; rate fell only 1.0% | **MISS** (2 of 4 conditions fail) |
| G8-H card read 40-95 MB/s | 92.5, 93.7, 92.6 MB/s | **HOLDS** |
| G8-H load time ±25% of bytes/dd + 2 s | 2B 51.1 s vs 17.1; E2B 54.3 vs 39.4; E4B 99.6 vs 59.7 | **MISS** (0 of 3) |
| G8-J luvia within ±10% of sub-3b | M1 −3.2%, M2 −3.2%, M4 −6.7%, M1-Q8 −1.1% | **HOLDS** |
| G8-J cubie T2 / luvia decode [0.30, 0.50] | median 0.356 (0.354, 0.356, 0.369) | **HOLDS** |

There were no void cells in the scored set. Every spread was under 2.1%, and there were no skin stops (peak skin
37.4 °C).

## All cubie CPU cells (tok/s, `avg_ts`, default load settings)

| Model | Arm | pp512 | pp4096 | tg d512 | tg d4096 | pswpin Δ | peak VmRSS MB |
|---|---|---:|---:|---:|---:|---:|---:|
| M1 Qwen3.5 0.8B Q4_K_M | T2-big | 45.56 | 38.41 | 12.28 | 7.84 | 2 / 0 | 1,319 |
| | T8-all | 65.91 | 54.88 | 11.08 | 7.55 | 1 / 0 | 1,320 |
| | T6-little | 36.26 | 30.91 | 8.61 | 6.22 | 1 / 0 | 1,319 |
| M1-Q8 Qwen3.5 0.8B Q8_0 | T2-big | 60.00 | 50.98 | 11.12 | 7.31 | 0 / 0 | 1,807 |
| M2 Qwen3.5 2B Q4_K_M | T2-big | 17.84 | 16.68 | 5.91 | 4.63 | 2 / 1 | 2,810 |
| | T8-all | 26.44 | 24.26 | 5.60 | 4.54 | 1 / 0 | 2,809 |
| | T6-little | 13.60 | 12.77 | 4.28 | 3.58 | 2 / 0 | 2,810 |
| M3 Qwen3.5 4B Q4_K_M | T2-big | 6.63 | 6.29 | 2.70 | 1.90 | 96,492 / 14 | 5,410 |
| | T8-all | 9.56 | 8.84 | 2.58 | 1.86 | 81,315 / 2 | 5,573 |
| | T6-little | 5.08 | 4.82 | 1.99 | 1.43 | 70,115 / 2 | 5,570 |
| M4 Gemma 4 E2B Q4_K_M | T2-big | 23.12 | 20.75 | 4.56 | 3.63 | 10 / 0 | 4,996 |
| | T8-all | 33.84 | 30.87 | 4.14 | 3.34 | 27,385 / 0 | 4,992 |
| | T6-little | 19.82 | 17.94 | 3.22 | 2.59 | 17,518 / 2 | 4,995 |

pswpin Δ is prefill cell / decode cell (4 KB pages swapped in from zram). M3 swaps hard during the prefill cell and
hardly at all during decode. That's the repack second copy seen in session 0 (G13): the swapping happens at load,
not per token.

**Reported-only M3 load settings (L0-2), T2-big:**

| Setting | pp512 | pp4096 | tg d512 | tg d4096 | pswpin Δ (prefill / decode) | peak VmRSS MB |
|---|---:|---:|---:|---:|---:|---:|
| default | 6.63 | 6.29 | 2.70 | 1.90 | 96,492 / 14 | 5,410 |
| `-lm none` | 6.82 | 6.41 | 2.73 | 1.92 | 139,217 / 4 | 3,796 |
| `--repack 0` | 3.81 | 3.69 | 2.33 | 1.72 | 92 / 3 | 3,295 |

With `--repack 0` the 4B never swaps, but prefill drops 43% and decode drops 14%, both against default. Swap costs
less than losing the repacked kernels.

**Observations, not predictions:**
- Q8 against Q4 on the 0.8B: decode is 0.906× (luvia: 0.767×), and **prefill is faster on Q8** (60.0 vs 45.6).
  Two A76s look compute-limited at this size, not memory-limited.
- Weight bytes per second at T2-big d512 (file size × decode rate, an upper bound on weight reads, KV excluded): M1
  7.0, M1-Q8 9.2, M2 8.2, M3 8.1 GB/s. That's 57-74% of the measured STREAM triad on both A76s (12.4 GB/s, G13).
  E2B is left out because its per-layer embeddings aren't read every token.
- T8-all decode is slower than T2-big for every model (median 0.927×). The A55s make prefill 1.45× faster and decode
  slower. The best decode setting is `taskset -c 6,7 -t 2`.

## Throttling (reported, L0-5)

The fan was on for every cell. On this board, throttling is how the cores normally run under load:

| Arm | A76 (policy6) % samples capped | A76 median cap | A55 (policy0) % capped | A55 median cap | cpu-zone peak |
|---|---:|---:|---:|---:|---:|
| T2-big (all models) | 91-99.9% | 1,612-1,716 MHz | 0.2-7% | 1,794 (none) | 60.8-64.2 °C |
| T8-all | 91-99% | 1,404-1,508 MHz | 84-94% | 1,404-1,508 MHz | 65.1-67.1 °C |
| T6-little | 43-52% (idle cores) | 2,002 / 416 idle | 49-91% | 1,716-1,794 MHz | 56.5-57.8 °C |

The hardware maximums are 2,002 MHz (A76) and 1,794 MHz (A55). Every scored rate was measured at throttled clocks:
the A76s ran about 15-20% under their maximum on T2-big. The 60 °C passive-trip flag was set in every T2-big and
T8-all cell, and in no T6-little cell. The "lowest cap 416 MHz" values are power_allocator's idle quirk at cell start
(G3), not load throttling. Peak skin was 37.4 °C, far below the 48 °C stop. Per-cell detail is in each cell's
`check_cell.py` line in `cells/cubie/cells.jsonl`, and the median caps are in `score.py`'s output.

## G8-G sustained arm (M2, T8-all, 24 reps, 11.0 min)

- Rates 5.87-6.06 tok/s (`-p 0 -n 128`, no depth). First-minute mean 5.985, last-minute mean 5.925: **−1.0%**.
- `cpufreq-cpu0` cooling device active in 79.0% of samples, `cpufreq-cpu6` in 82.9%. Idle-injection devices 0%.
  A76 cap median 1,612 MHz, A55 median 1,404 MHz.
- Peaks: cpul 65.0 °C, cpub 65.2 °C, skin 37.0 °C. The zones level off fast: cpul within 1 °C of its plateau (61.6 °C) at 34 s,
  cpub (62.2 °C) at 37 s, skin (36.4 °C) at 28 s.
- The prediction fails on two of its four conditions: the cooling devices weren't at 0, and the cpu zones went past
  60 °C. The slowdown condition (≤5%) holds. In practice the board throttles within a minute and then holds a steady
  rate. Throttling costs clock speed but almost no decode speed over time, because decode is already capped from the
  first minute.

## G8-E E4B Q4_K_M fit test (T2-big, 15-min cap per invocation)

| Setting | Completed | pp512 | tg d512 | pswpin Δ | pgmajfault Δ | mmcblk1 MB read | VmHWM MB (anon / file) | Ended by |
|---|---|---:|---:|---:|---:|---:|---|---|
| default | pp512, d512 | 7.63 | **2.39** | 100,032 / 187,520 | 107,404 / 194,879 | 9,869 / 5,403 | 5,556 (3,189 / 5,162) | 15-min cap at pp4096 and d4096 |
| `-lm none` | nothing | — | — | 49 / 45 | 320 / 223 | 4,254 / 5,846 | 4,781 (4,729 / 8) | **kernel OOM kill (dmesg) after 65-77 s, exit 137** |
| `--repack 0` | pp512, d512 | 5.27 | **2.10** | 409 / 6 | 651 / 17 | 5,434 / 0.9 | 5,526 (376 / 5,149) | 15-min cap at pp4096 and d4096 |

- **Verdict MISS.** The default d512 decode completed, with paging rising during it, but at 2.39 tok/s (predicted
  under 1.6). luvia runs the same file at 6.77, so the ratio is 0.35, the same as the dense models.
- **`-lm none` was ended by the kernel OOM killer in both invocations, confirmed by `dmesg`** (Mark ran it with
  sudo on 2026-12-23; `dmesg_restrict=1` keeps it from the `radxa` login). There are two `global_oom` kills of
  `llama-bench`, at uptime 49,884 s and 49,961 s. The board booted at epoch 1797976671 (`btime`), so those are
  11:49:15 and 11:50:32 UTC. They match the last sampler rows of the prefill invocation (boot + 49,885 s) and the
  decode invocation (boot + 49,961 s). At the kill, anon-rss was 2.81 GB and 2.82 GB and total-vm was 5.97 GB.
  Each invocation had written about 750k pages (about 3.1 GB) to zram, which is 2.96 GB. Our 900 s cap didn't
  fire (no `CAP_KILL` line). Verbatim, from Mark's `sudo dmesg` run at 08:16 PT on 2026-12-23. These were copied
  from Mark's terminal output, not re-read from the board: a later `sudo dmesg | grep … > file` came back empty. Copy
  in `cells/cubie/oom/oom-lines.txt`.

  ```
  [49884.480114] [T1064393] Out of memory: Killed process 1064393 (llama-bench) total-vm:5971248kB, anon-rss:2807796kB, file-rss:256kB, shmem-rss:0kB, UID:1000 pgtables:11452kB oom_score_adj:0
  [49961.871624] [T1066269] Out of memory: Killed process 1066269 (llama-bench) total-vm:5971248kB, anon-rss:2818760kB, file-rss:256kB, shmem-rss:0kB, UID:1000 pgtables:11460kB oom_score_adj:0
  ```

  Why it happens: with `-lm none` the weights are read into anonymous memory, not mapped from the file. The kernel
  can't drop anonymous pages and re-read them from the card. All it can do is compress them into zram, and once
  zram fills, the OOM killer ends the process. With the default mmap, the weight pages are file-backed, so the
  kernel evicts them and pages them back in from the card. That is slow, but it's not a kill.
- **With `--repack 0`, E4B Q4_K_M fits.** Decode at d512 ran at 2.10 tok/s with 6 swap-ins, 17 major faults and
  0.9 MB of card reads across the whole decode invocation. The session-0 fit check on Q3_K_M with `--repack 0` still
  failed. This is the first clean E4B fit on the board, and it is 12% slower than default, where default swaps.
- **Lock design flaw (disclosed):** the 15-minute cap couldn't be met by the 4K tests at these rates, even with a
  clean fit. pp4096 at about 7 tok/s is about 9.8 min per repetition, and llama-bench runs a warm-up plus three.
  Decode at d4096 first fills 4,096 tokens of depth untimed on every repetition. So the 4K cap kills say nothing
  about memory fit. The d512 and pp512 results carry the finding.

## G8-F Vulkan (PowerVR BXM-4-64, `GGML_VK_VISIBLE_DEVICES=0`, M1 `-ngl 99`)

The GPU was found, then every step aborted (rc 134, `ggml_abort`) during compute pipeline creation, verbatim:
- prefill: `compute pipeline creation failed for matmul_quant_f32_f16acc_aligned_1: vk::Device::createComputePipeline: ErrorUnknown`
- decode: `compute pipeline creation failed for mul_mat_vec_q6_k_f32_f32: vk::Device::createComputePipeline: ErrorUnknown`
- llama-cli text run: the same abort during model load.

The CPU text run completed (prompt 47.9 t/s, generation 12.9 t/s). No kernel messages were captured (the dmesg tail
is empty, restricted). Prediction **holds**.

**Reported-only `-ngl 1` follow-up (G5), run 2026-12-23 16:18 UTC** (Mark asked for it after the results were
written; board idle, all zones 30-32 °C). One command, from `cells/cubie/vulkan/vk-ngl1.cmd`:

```
GGML_VK_VISIBLE_DEVICES=0 timeout 600 llama.cpp-7b923e60/build-vk/bin/llama-bench -m models/Qwen_Qwen3.5-0.8B-Q4_K_M.gguf -ngl 1 -t 8 -p 512 -n 128 -r 3
```

rc 134 after 13 s, no rate printed. Verbatim from `vk-ngl1.err` (the backtrace lines between are in the file):

```
ggml_vulkan: Found 1 Vulkan devices:
ggml_vulkan: 0 = PowerVR B-Series BXM-4-64 MC1 (PowerVR B-Series Vulkan Driver) | uma: 1 | rebar: 1 | fp16: 1 | bf16: 0 | fp8: 0 | fp4: 0 | warp size: 1 | shared memory: 16384 | int dot: 0 | matrix cores: none
ggml_vulkan: compute pipeline creation failed for matmul_quant_f32_f16acc_aligned_1: vk::Device::createComputePipeline: ErrorUnknown
terminate called after throwing an instance of 'vk::UnknownError'
  what():  vk::Device::createComputePipeline: ErrorUnknown
```

One offloaded layer hits the same shader as `-ngl 99` prefill. The failure doesn't depend on how many layers go to
the GPU.

## G8-H cold load (eviction confirmed: `fincore` 0.000% resident for every file, first try)

| File | Bytes | dd MB/s | Predicted load (bytes/dd + 2 s) | Measured `llama-server` to `/health` | Ratio |
|---|---:|---:|---:|---:|---:|
| M2 Qwen3.5 2B Q4_K_M | 1,396,198,496 | 92.6 | 17.1 s | 51.1 s | 2.99 |
| M4 Gemma 4 E2B Q4_K_M | 3,462,680,032 | 92.5 | 39.4 s | 54.3 s | 1.38 |
| M5 Gemma 4 E4B Q4_K_M | 5,405,170,144 | 93.7 | 59.7 s | 99.6 s | 1.67 |

The card's sequential read is at the top of the UHS-I band. Load takes 1.4-3× longer than reading the file. The 2B's
server log puts about 50.7 s inside `load_model` (0.26 s → 50.93 s). Where that time goes is **untested**: CPU
repacking on load and mmap's page-sized reads against dd's 4 MB reads are candidates, and nothing here separates them.

## G8-J luvia baseline (`-t 8`, v1.2.0, Ollama stopped)

| File | pp512 | pp4096 | tg d512 | tg d4096 | sub-3b reference | Δ |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3.5 0.8B Q4_K_M | 236.73 | 202.67 | 34.71 (re-run, spread) | 27.02 | 35.87 | −3.2% |
| Qwen3.5 0.8B Q8_0 | 188.43 | 165.03 | 26.63 | 21.68 | 26.94 | −1.1% |
| Qwen3.5 2B Q4_K_M | 98.90 | 92.06 | 16.58 | 14.67 | 17.12 | −3.2% |
| Qwen3.5 4B Q4_K_M | 37.37 | 35.27 | 7.57 | 6.15 | (reported only) | |
| Gemma 4 E2B Q4_K_M | 222.66 | 184.65 | 12.36 | 10.87 | 13.24 | −6.7% |
| Gemma 4 E4B Q4_K_M | 57.18 | 53.60 | 6.77 | 5.87 | (reported only) | |

The 0.8B Q4 decode cell had a 6.6% spread, so it was re-run once as G6 allows; the re-run passed and is scored. luvia
had no swap in any cell.

## Record notes

- No result was edited. One E4B fit setting (`-lm none`) produced no rates. All spreads ≤ 2.1% on cubie.
- **Command checks for the article (2026-12-23, after the results; not measurements):** every command printed on the
  page was run once on cubie. Output is in `command-check/`. Also recorded there: `llama-bench` with no `-t` picks
  8 threads on this board (`default-threads.txt`), and `vulkaninfo` reports `driverInfo` 24.2@6603887,
  `driverVersion` 1.588.1135, API 1.3.277, with `img-bxm-dkms` 1.4.9-1 installed (`vulkan-driver-strings.txt`).
- Working copies of the four E4B candidates (Q3_K_M, IQ3_M, IQ3_XS, IQ2_M) were deleted from the card on 2026-12-23 at
  04:39 PT (Mark's OK). Canonical copies stay in LLM_repo. Log: `EXPLORATORY-…/driver.log`.

---

## EXPLORATORY, NOT PRE-REGISTERED: Qwen 4 35B-A3B UD-IQ1_S on 6 GB from microSD

Mark asked for this after the lock. Nothing in the lock changed, and none of it is scored. Files are in
`EXPLORATORY-not-preregistered-qwen4-35b-a3b-iq1s/` (`board/` has the run, and `driver.log` has the copy, hash and delete).

- **Files:** shard 1 `Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf` (9,752,076,384 B, sha256 `43560548…25ee`, LLM_repo
  `unsloth-Qwen4-35B-A3B-GGUF-400b9113/`). Shard 2 is the shared n-gram table, `…-00002-of-00002.gguf`
  (11,520,258,240 B, sha256 `419b9385…4dc4b4`). Both were hashed on the board against the README values before the
  run (05:07 PT, both match). llama-bench reports `qwen4exp 35B.A3B IQ1_S`, model_size 21.26 GB, 56.4 B parameters
  counting the n-gram table.
- **Did it load:** yes, mmap on, T2-big. The llama-bench invocation ran 386 s in total and exited 0, well inside the
  20-minute cap.
- **Decode:** `-p 0 -n 32 -d 512 -r 1` → **0.83 tok/s** (32 tokens in 38.7 s, one repetition, so no spread).
- **Memory:** peak VmRSS 4,409 MB (anon peak 1,651 MB). Over the whole invocation: pgmajfault +97,197, pswpin
  +81,034, pswpout +101,372, mmcblk1 17,970 MB read (about the size of the files, read once at load and depth fill).
- **Card reads per token:** in the last 40 s (the timed 32-token window, aligned by end time, so approximate):
  1,439 MB read, **≈ 87,800 sectors (≈ 45 MB) per token**, 4,441 major faults. The card was reading about
  37 MB/s, well under its 93 MB/s sequential rate.
- **Temperatures:** peak cpul 53.6 °C, cpub 57.0 °C, skin 35.4 °C. A76 capped in 15.4% of samples, never below
  1,794 MHz. It was waiting on the card more than computing.
- **Greedy sample** (`llama-cli -n 32 --temp 0 -s 42`, refrigerator prompt, rc 0, 230 s), verbatim from
  `board/EXPLORATORY-cli-sample.txt`:

  > [Start thinking]
  >
  > The user wants a three-paragraph explanation of how a refrigerator keeps food cold. Keep it short and clear.
  >
  > Paragraph 1: The basic principle — heat

  `[ Prompt: 0.5 t/s | Generation: 0.8 t/s ]`. The sampler for this step tracked the `timeout` wrapper's PID, so its
  RSS columns are empty and invalid. The system-wide counters (faults, swap, card reads) are valid: 13,980 MB read,
  73,794 major faults.
- **Deleted afterwards:** both Qwen 4 copies were removed from the card at 05:18 PT. `df` shows 39 GB free, the same
  as before the copy.
