# Radxa Cubie A7A as a local-LLM box: CPU, Vulkan attempt and thermals (pre-registration)

**Status: LOCKED on commit, 2026-12-22 PT (2026-12-23 UTC), after session 0 and before any scored cell.** Mark
approved it with three amendments (cold-load eviction without sudo, a measured memory bandwidth test, E4B candidates
one at a time), and then with amendments L0-1 to L0-8, all written into the text. The sha256 of this file is in
`cubie-a7a-llm-2026-12.md.sha256` and the lock commit message. Any change after the lock is a dated amendment
appended at the end, before the cells it governs. Written before any engine
build on the board, any model copy to it and any measured request. Follows `docs/bench-prereg-template.md`. Machine
names only: this file goes public byte-exact if locked.

The board is called **cubie** in this file and in the record.

## G0 Catalog check (2026-12-22, `traction-full.json`, 351 articles)

There's no SBC or Cubie page. The new article links to these and doesn't repeat them:

| Page | What it already covers | How this run uses it |
|---|---|---|
| `best-models-under-3b-parameters` | sub-3B picks, measured on luvia, uncho, the 1650 and the 3060 (sub-3b-speed-2026-12) | luvia baseline; this run adds one ARM board |
| `cpu-only-llms-what-actually-works` | desktop and server CPU tok/s | link for "no GPU at all" readers |
| `does-ram-speed-matter-local-llm`, `dual-channel-ram-local-llm-cpu-inference` | decode follows memory bandwidth | explains why a 32-bit LPDDR5 bus sets the ceiling |
| `esp32-p4-vs-s3-energy-per-token` | J/token measured at the USB port with the INA226 logger | the step up from microcontroller to SBC; power for this board is a later addition (G12) |
| `llm-on-microcontroller-esp32-s3` | the bottom rung | edge-ladder context |
| `openclaw-raspberry-pi`, `week-2-raspberry-pi-joins-swarm` | Pi as an agent host / swarm node, not a tok/s test | links only; Pi 5 numbers here stay third-party |
| `best-mini-pcs-local-ai-2026` | the x86 box at the same price | the "should I buy an SBC or a used mini PC" answer |
| `gemma-4-2gb-ram-ssd-streaming` | MoE / per-layer embedding memory behaviour | context for Gemma 4 E4B on 6 GB (G8-E) |
| `run-llms-old-phones-mobile-inference` | ARM big.LITTLE in phones | related thread-count advice |

Candidate `edge-llm-ladder-2026-12.md` lists the A7A as tier 3, "measured if bought". It was bought, and it's the
**6 GB** variant, not the 4 GB one that file assumed. Its 4 GB fit notes need updating when this locks.

## G1 Claims under test

There's no page with claims about this board yet. Third-party figures are reported next to ours, not scored:

| Source (read 2026-12-22 by a research pass; re-read before any article quotes them) | Hardware | Figure |
|---|---|---|
| awesome-radxa-a733 (GitHub, undated) | Cubie A7A (RAM size not stated), `llama-bench -p 128 -n 128 -r 3 -t 2`, `taskset -c 6,7` | Qwen3.5-0.8B Q4_K_M pp 42.9 / tg 13.5 tok/s |
| mjrovai.com, "SLM on Raspberry Pi" (2026-07-26) | Pi 5 8 GB, llama.cpp b10073 | Gemma 4 E2B UD-Q4_K_XL tg 9.03 at 3 threads; Qwen3.5 4B UD-Q4_K_XL tg 3.12 |
| leemailto2008/pi5-llm-arena (GitHub, undated, quant not stated) | Pi 5 16 GB, llama-bench | Gemma 4 E2B pp 45.44 / tg 7.04; E4B pp 22.50 / tg 3.68 |

## G2 Questions

1. What do Qwen3.5 0.8B/2B/4B and Gemma 4 E2B/E4B decode and prefill at on the A7A's CPU, at 512 and 4K tokens?
2. Which threads should a reader use: the two A76s, the six A55s, or all eight?
3. Does llama.cpp's Vulkan backend run on the BXM-4-64 GPU with Radxa's driver? A failure is a finding.
4. (Moved out of this lock: power and joules per token. See G12.)
5. Does it hold its clocks over 10 minutes of sustained decode with the fan on?
6. How long does a model take to load cold from microSD?
7. Does Gemma 4 E4B Q4_K_M (5.4 GB file) run usefully in 6 GB of RAM?
8. Can any LLM runtime use the A733's NPU today? (Public sources only, G10.)
9. How does the board compare with luvia (i7-6700T, 16 GB) on the same files?

## G3 Rigs (machine names only) and state each needs

| Rig | Hardware | Role | State 2026-12-22 |
|---|---|---|---|
| **cubie** | Radxa Cubie A7A, Allwinner A733: 2 × Cortex-A76 (up to 2.0 GHz) + 6 × Cortex-A55 (up to 1.8 GHz), 6 GB LPDDR5 on a 32-bit bus (spec; clock not published; STREAM figures measured in session 0, G10), Imagination BXM-4-64 MC1 GPU, 3 TOPS NPU (Vivante VIP9000 family) | test board | Set up 2026-12-22 by Mark (below). Key login for `radxa` works since 2026-12-22. `sudo` needs a password, so every sudo step is Mark's. |
| **luvia** | i7-6700T 4C/8T, 2 × 8 GB DDR4-2133 dual channel, CPU only | x86 baseline | Idle, nobody logged in. Ollama stopped by Mark 2026-12-22 (he restarts it after the baseline). llama.cpp v1.2.0 built in `~/bench/llama.cpp-7b923e60` (G4). |

Miu is never used (invariant ag). It holds LLM_repo and the preview server only.

**cubie setup as done by Mark, 2026-12-22:**
- Image: Radxa's official `radxa-a733_trixie_cli_r9.output_512.img.xz` (Debian 13 trixie, CLI, no desktop) from
  `github.com/radxa-build/radxa-a733` release rsdk-r9 (published 2026-11-30). Mark checked the sha256 against
  GitHub's asset digest: his `sha256sum` matches `2d310a3d5dc5dbe477f3e8fe071f4de23b5ac1e43587c0133b77810fba0fa329`
  exactly (629,036,368 bytes per the GitHub API). Radxa's own checksum file for the release is SHA-512.
- Boot and storage: 64 GB microSD. No eMMC/UFS module.
- Cooling: heatsink + fan, thermal pads on SoC, RAM and PMIC. **The fan was unplugged** for Mark's setup check and this
  readout (Mark, 2026-12-22). The "idle about 45 °C" in his setup note was fanless. Fan-on idle is in G13.
- Power: 5 V / 3 A USB-C PD adapter. Radxa documents 5 V input only ("Supports 5V power input"; 15 W minimum
  source recommended without USB/PCIe loads).
- Wi-Fi connected and idle during every run, DHCP on the main network.

**Board readout, 2026-12-22 22:07 board time, 9 minutes after boot, over SSH:**
- **Kernel/BSP:** `Linux radxa-cubie-a7a 6.6.98-8-aw2511 #8 SMP Mon Nov 30 07:41:39 UTC 2026 aarch64`, Debian GNU/Linux 13
  (trixie). Packages: `linux-image-6.6.98-8-aw2511` 6.6.98-8, `u-boot-radxa-a733` 2026.04-6, `img-bxm-dkms` 1.4.9-1,
  `xserver-xorg-img-bxm` 1.0.1, `mesa-vulkan-drivers` 25.0.7-2+deb13u1, `libvulkan1` 1.4.309.0-1,
  `radxa-system-config-*` 0.7.5. This matches the r9 manifest.
- **Cores:** cpu0-5 `CPU part 0xd05` (A55), cpu6-7 `0xd0b` (A76). **A76 = cpus 6-7, A55 = cpus 0-5.** All 8 cores
  list the same Features: `fp asimd aes pmull sha1 sha2 crc32 atomics fphp asimdhp cpuid asimdrdm lrcpc dcpop asimddp`.
  That's dotprod (`asimddp`) and fp16 (`fphp asimdhp`), with no i8mm, SVE or bf16.
- **cpufreq:** policy0 (cpus 0-5) 416-1794 MHz, 9 steps. policy6 (cpus 6-7) 416-2002 MHz, 12 steps. Both
  governors are `ondemand` (recorded, not changed).
- **Thermal zones, idle, FANLESS (°C):** cpul 46.4, ddr 45.5, npu 44.5, cpub 46.6, gpu 45.2, cpul_idle 45.7, cpub_idle 46.9,
  skin 33.4. **The `cpul`/`cpub` zones have an active and a passive trip at 60 °C** (critical 110), governor
  `power_allocator`. The `*_idle` zones go passive at 90/100 °C, gpu at 60/90. **`skin_zone` has a *critical* trip at 50 °C**:
  a critical trip normally means an orderly shutdown, so the sampler watches it, and a sustained run stops at
  48 °C skin (G6). Cooling devices: cpufreq-cpu0 (0-8), cpufreq-cpu6 (0-11), idle injection on cpus 2-7, GPU
  and NPU devfreq, `pwm-fan` 4/4.
- **Fan:** `pwmfan` hwmon, `pwm1=255`, `pwm1_enable=2` (automatic). That is the PWM output at full duty. It doesn't show
  a fan is connected: the fan was unplugged during this readout (Mark). "Fan on" in this file means the fan
  plugged into the header Mark moved it to on 2026-12-22, at this PWM state.
- **Memory:** `MemTotal` 6,057,108 kB, `MemAvailable` 5,764,872 kB at idle. **zram swap 2.96 GB** (`/dev/zram0`, priority
  100), none used. No disk swap.
- **Storage:** root on `mmcblk1p3`, 59 GB, 2.8 GB used. Card `SC64G`, manfid 0x000003 (SanDisk), date 04/2023. Bus
  mode not readable without root; G8-H measures speed instead.
- **GPU:** `pvrsrvkm` loaded, `/dev/dri/card0`, `card1`, `renderD128`. `img_icd.json` points at `libVK_IMG.so`, API
  1.3.277, alongside Mesa's ICDs (lavapipe and others). `radxa` is in the `render` group.
- **NPU:** no `galcore` module loaded and no `/dev/galcore`.
- **Tools:** gcc 14.2.0. Mark installed `git cmake build-essential vulkan-tools glslc libvulkan-dev` on 2026-12-22.
  `fincore` (util-linux) is present. There's no rsync, so copies go by scp.
- **apt:** `apt-daily.timer` and `apt-daily-upgrade.timer` stopped by Mark 2026-12-22 (both `inactive`);
  `unattended-upgrades` inactive.

**State for every scored session:** apt timers held (`apt-daily*`, `unattended-upgrades`; Mark, sudo); nothing else
running (`top` snapshot logged); governor as found, recorded, not changed; Wi-Fi associated and idle; luvia with
Ollama stopped and the same timers held.

## G4 Software and files

**llama.cpp:** release **v1.2.0**, commit `7b923e60af99239b876f33c192b736623ab573cf` (published 2026-12-16), on
both rigs. Built from a full clone with `-DLLAMA_USE_PREBUILT_UI=OFF` (memory: source builds need it).
- **CPU build, both rigs:** `-DGGML_NATIVE=ON`. On cubie the build log and llama-bench's `system_info` line must show
  NEON and DOTPROD and no I8MM/SVE (the A76 has dotprod, not i8mm). If native detection gets it wrong on the
  big.LITTLE chip, rebuild once with `-DGGML_NATIVE=OFF -DGGML_CPU_ARM_ARCH=armv8.2-a+dotprod+fp16` and record the change.
  Whichever build is used is fixed for every scored cell.
- **luvia build (done 2026-12-22):** worktree `~/bench/llama.cpp-7b923e60` from luvia's clone (`git describe`: v1.2.0,
  clean), built by `~/bench/build-cpu-7b923e60.sh` (sub-3b's script with the commit swapped: `-DGGML_NATIVE=ON
  -DGGML_CUDA=OFF -DLLAMA_CURL=OFF -DLLAMA_USE_PREBUILT_UI=OFF`, target `llama-bench`), gcc 13.3.0, cmake 4.5.1, finished 2026-12-22T22:10Z. sha256: `llama-bench`
  `112b9597…1dde0f`, `libggml-cpu.so.1.3.0` `8a2551fa…ab1d1aa`, `libllama.so.1.2.0` `e1fa0d73…483355b0` (full hashes in
  `~/bench/build-cpu-7b923e60.out`, copied into the record at session 0).
- **Vulkan build, cubie only, one attempt:** a separate build dir with `-DGGML_VULKAN=ON` (needs `glslc` and the
  Vulkan headers from apt; Mark installs with sudo). Before it, `vulkaninfo --summary` must show the Imagination
  proprietary driver, not lavapipe. If it shows lavapipe or nothing, that is the finding, and the build isn't tried.
- Build logs, `cmake` caches and `llama-bench --version` go into the record.

**Models.** All from LLM_repo (`Storage_Disk_1/LLM_repo`, the canonical copy, invariant ae). Every working copy is
re-hashed on the rig before its first cell. Licence from the GGUF repo's model card.

| # | Model | Licence | GGUF repo @ revision | Quant | Bytes | sha256 | LLM_repo dir |
|---|---|---|---|---|---:|---|---|
| M1 | Qwen3.5 0.8B | apache-2.0 | bartowski/Qwen_Qwen3.5-0.8B-GGUF @ `f36b1ea4` | Q4_K_M | 579,615,840 | `fb044e93939a70469c905781334f5de1e6c8b608ced6cbc8c9249bd4127d9526` | qwen3.5-0.8b-gguf |
| M1-Q8 | | | same | Q8_0 | 835,325,024 | `7182e2362766bb9569209bbc24cf1a4cdfbb8ab161babdb2080c84fa62c08c2f` | same (not the unsloth Q8_0 beside it) |
| M2 | Qwen3.5 2B | apache-2.0 | bartowski/Qwen_Qwen3.5-2B-GGUF @ `7d266954` | Q4_K_M | 1,396,198,496 | `57a1085840f497d764a7fc5d346922dbde961efb54cc792ea81d694fd846a1d8` | qwen3.5-2b-gguf |
| M3 | Qwen3.5 4B | apache-2.0 | bartowski/Qwen_Qwen3.5-4B-GGUF, revision not recorded at download (2026-08-06); hash matches `main` @ `4168f45a` on 2026-12-22 | Q4_K_M | 3,013,027,808 | `13c16f426047e2de38cd075bdade4a7bcbc8c774384876f677740cda65f8a983` | qwen3.5-4b-gguf |
| M4 | Gemma 4 E2B | apache-2.0 | bartowski/google_gemma-4-E2B-it-GGUF @ `81012ba3` | Q4_K_M | 3,462,680,032 | `923c4c86177d2ee173a7f5b4fa3d0ac65f5962ab15e6d6a5bc250aec4fd7bf7e` | gemma-4-e2b-it-gguf |
| M5 | Gemma 4 E4B | apache-2.0 | bartowski/google_gemma-4-E4B-it-GGUF, revision not recorded at download (2026-08-06); hash matches `main` @ `029e9414` on 2026-12-22 | Q4_K_M | 5,405,170,144 | `d35a3aa7a6d47de237fd488bb6f7f3efd62908d828f85a63da0ee93acdbefe9f` | gemma-4-e4b-it-gguf |

**E4B, smaller quant (M5-S). DROPPED as a scored arm before the lock (amendment L0-3): no candidate passed.** Smaller E4B quants save less than you'd expect, because the
per-layer embedding tables make up much of the file. bartowski @ `029e9414`, read unauthenticated 2026-12-22:

| Candidate | Bytes | sha256 |
|---|---:|---|
| Q3_K_M | 4,898,730,464 | `f60327936976524fbb9119a20e72819ea2369e0811de2b572eb0a2a21ecad71e` |
| IQ3_M | 4,767,781,344 | `6d54d6921059d70e140b164b9e5968e2328d9a9cb0933b5a8c87b82c1bdda53a` |
| IQ3_XS | 4,632,039,904 | `80b0047ff8508575c6ad408798331f4dd7a5242b33111cc7818b94b774ab32de` |
| IQ2_M (fallback, reported only) | 3,959,908,832 | `190322506e26415013651e5023fe744b0501a81d4ad37aa7017bb81214cbdbb5` |

Q3_K_M is only 0.51 GB under Q4_K_M. If the whole file stays resident with E2B's overhead on luvia (`VmHWM` −
file = 0.97 GB), Q3_K_M needs about 5.9 GB and IQ3_XS about 5.6 GB, against 5.76 GB `MemAvailable` at idle. So
"fits" is decided by measurement, not arithmetic. **The pick is made in session 0, before the lock:** run Q3_K_M,
then IQ3_M, then IQ3_XS, on T2-big, `-n 128 -d 512`, once each. The file is read once first (`cat FILE >
/dev/null`), so loading is served from the page cache. **Pass:** the run finishes, `pgmajfault` rises by under 100 over the
run, `mmcblk1` sectors read rise by under 1% of the file, and zram `pswpin` doesn't rise. M5-S is the first that passes. If none passes, IQ2_M is tried once, and Mark decides
whether it's scored or the E4B arm stays a fit test only. The three IQ3/Q3 files (14.3 GB) are downloaded on Tamanna,
hashed against the table, and added to LLM_repo with a README before the board gets a copy (invariant ae).
**One candidate at a time (Mark's amendment):** Q3_K_M is downloaded first. The next candidate is downloaded only
if the one before it fails the session-0 test.

Full revisions: M1 `f36b1ea49a332ede8fe5f389bbf5b3575ef71f48`, M2 `7d26695454df6de5fbcce2e58681e62dae06ce43`,
M3 `4168f45a16a1290d65a4ec0fa312ae917a4c15d6`, M4 `81012ba3538e061d5ee003f11f25335b17f82e2d`,
M5 `029e94146666900b08caf49a3b47b413dfa8ec66`. The hashes for M3 and M5 were checked unauthenticated against the
Hugging Face LFS oids on 2026-12-22. The two READMEs get their revision lines added in the lock commit.

The six files above are in LLM_repo (about 14.7 GB), and the card has 53 GB free.

## G5 Arms and settings

**Harness:** `llama-bench` (v1.2.0), one model per invocation, `-r 3 -o jsonl`, mmap on (the default), `-ngl 0` on
CPU arms. Each cell has:
- **prefill:** `-p 512` and `-p 4096` (`-n 0`);
- **decode:** `-n 128` at depth `-d 512` and `-d 4096` (`-p 0`), so decode is measured with 512 and 4K tokens of context already in the cache.

**Thread arms on cubie** (masks from the G3 readout: A76 = cpus 6-7, A55 = cpus 0-5):

| Arm | Command prefix | llama-bench |
|---|---|---|
| T2-big | `taskset -c 6,7` | `-t 2` |
| T6-little | `taskset -c 0-5` | `-t 6` |
| T8-all | none | `-t 8` |

**Cells on cubie:** M1-M4 × the three thread arms × the four tests, plus M1-Q8 on the best thread arm by M1 decode,
all at llama.cpp's default load settings (mmap, `--repack 1`).

**Reported-only load-setting arms (amendment L0-2):** M3 Qwen3.5 4B on T2-big, the same four tests, once with
`-lm none` and once with `--repack 0`. The E4B Q4_K_M fit test also runs these two settings, inside its time cap.

**E4B Q4_K_M fit test (cubie, not scored for speed):** M5 on T2-big only, the same four tests, after all other cubie
CPU cells (it may push the page cache out). **Time cap:** a test running past 15 minutes is killed and recorded as
"did not complete", and the whole fit test stops at 45 minutes. It reports whether each test completes,
peak `VmRSS`/`VmHWM` with the `RssAnon`/`RssFile` split, `pgmajfault` per generated token, zram `pswpin`/`pswpout`,
block reads from `mmcblk1` (`/sys/block/mmcblk1/stat`, sectors read), and the rates of any tests that finish.

**luvia baseline:** the same six files, same four tests, `-t 8` (sub-3b found +4-5% decode at 8 threads on this
chip), no taskset.

**Vulkan arm (cubie, one attempt):** `GGML_VK_VISIBLE_DEVICES=0` (session 0: Vulkan device 0 is `PowerVR B-Series
BXM-4-64 MC1`, `DRIVER_ID_IMAGINATION_PROPRIETARY`, driver 24.2@6603887, API 1.3.277; device 1 is Mesa llvmpipe, a
CPU device, which must not be picked). M1 Q4_K_M, `-ngl 99`, the same four tests, then one `llama-cli` greedy run
(`-n 64 --temp 0 -s 42`, fixed prompt "Explain in three short paragraphs how a refrigerator keeps food cold.") on
Vulkan and on CPU. Output is compared token for token. The attempt **succeeds** if all four tests finish and the
first 32 generated tokens match the CPU run. Anything else (pipeline creation error, hang over 10 minutes,
garbled or diverging text, kernel hang) is recorded as the failure mode. There are no fixes inside the scored set.
One reported-only follow-up is allowed: the same run with `-ngl 1`.

**Sustained thermal arm (cubie):** M2 Q4_K_M, T8-all, `llama-bench -n 128 -p 0 -r 50` (back to back, about 10
minutes at the G8-A rate; the repetition count is set from the measured rate so the run lasts 10-12 minutes). Fan
on. **Fan off only if Mark agrees**; it would be a separate, reported-only arm.

**Cold load (cubie):** for M2, M4 and M5 (E4B Q4_K_M). The cache is cleared per file, without sudo (Mark's amendment): run
`dd if=FILE iflag=nocache count=0` (GNU dd issues `posix_fadvise(POSIX_FADV_DONTNEED)` for the whole file), then
check that it worked with `fincore FILE`, which must show under 1% of the file resident. If it shows more, the
eviction is repeated once. If it still fails, the cell is void. Then measure the wall time from `llama-server -m FILE -c 4096 -t 8` start to the first HTTP 200 on `/health`.
Separately, the card's sequential read: the same eviction and `fincore` check, then `dd if=FILE of=/dev/null bs=4M`, with
MB/s from dd's own line.

## G6 Per-arm protocol

- **Machine state at the start of each session:** kernel, governor, per-policy cur/max freq, every thermal zone,
  `MemAvailable`, swap/zram use, `top` snapshot, uptime, Wi-Fi link (`iw dev wlan0 link`).
- **Sampler beside every cubie cell:** once a second, every thermal zone, `scaling_cur_freq` per policy, `cur_state`
  of every cooling device, `/proc/vmstat` `pgmajfault`, `pswpin`/`pswpout`, `mmcblk1` sectors read, and the
  llama-bench process's `VmRSS`/`VmHWM`/`RssAnon`/`RssFile`. Written to a CSV per cell. It's a shell loop reading
  `/sys` and `/proc` only, so it adds no measurable load.
- **Skin stop:** `skin_zone` has a critical trip at 50 °C. If it reaches 48 °C, the run is stopped and the cell is
  recorded as stopped at the skin limit. This applies to every arm.
- **Warm-up:** llama-bench's own warm-up run (default, discarded). One discarded M1 run at the start of each session.
- **Scored:** median of the 3 llama-bench repetitions. The rate signal is llama-bench's `avg_ts` per test (JSONL field), with `stddev_ts` kept.
- **Void rules:**
  - spread: `stddev_ts / avg_ts` over 5% means the cell is re-run once; still over, it's reported, not scored;
  - swap is **not** a void rule (amendment L0-1). Every cell reports `pswpin`/`pswpout` deltas, `pgmajfault` delta,
    card sectors read, and peak `VmRSS`/`VmHWM`/`RssAnon`/`RssFile`;
  - throttling is **not** a void rule (amendment L0-5). Every cell reports peak temperature per zone, the % of
    samples with each policy's `scaling_max_freq` below its hardware max, the lowest cap per policy, the % of
    samples each cooling device was above 0, and a flag if a cpu zone reached the 60 °C passive trip;
  - OOM kill or crash: recorded as a result, not re-run more than once.
  - Void triggers are only these: spread over 5%, missing output, nonzero exit, a skin stop, or a time-cap kill. The
    checker is `harness/check_cell.py`.
- **Cooldown (amendment L0-4):** before each cell, the harness waits until `cpul` and `cpub` are both under **40 °C**,
  checked once a second, for at most 10 minutes. The wait and the start/end temperatures go in `TAG.cooldown`.
  It isn't used between repetitions of the sustained arm, or on luvia.
- **Record:** `docs/bench-results/cubie-a7a-llm-2026-12/`: JSONL per cell, sampler CSVs, build logs, machine state,
  working-copy hashes. Mirrored like other records.

## G7 Order

1. Board session 0 (not scored): G3 readout (done 2026-12-22), Mark's apt installs, builds, `system_info` check, load
   test of every pinned file on the CPU build (rule 3), the M5-S pick (G4), `vulkaninfo`, and one harness run on M1.
2. Lock.
3. cubie CPU cells: T2-big, then T8-all, then T6-little; M1 → M4 inside each. M1-Q8 after. Then the M3
   reported-only load-setting arms.
4. E4B Q4_K_M fit test.
5. Cold load, then the sustained thermal arm (the board starts with every cpu zone below 50 °C).
6. Vulkan arm.
7. luvia baseline (can run in parallel with 3-6). Mark restarts Ollama on luvia after it.

## G8 Predictions and scoring

**Basis.** Decode is memory-read bound. The one public A7A figure (Qwen3.5-0.8B Q4_K_M tg 13.5 at `-t 2`, 128 tokens)
sets the scale. The other models are scaled by luvia's measured ratios from sub-3b-speed-2026-12 (decode, 8
threads): 2B / 0.8B = 0.477, E2B / 0.8B = 0.369, 0.8B Q8 / Q4 = 0.751. Models luvia didn't run are scaled by file
bytes: 4B against 2B (× 0.463); E4B against E2B by Pi 5's E4B / E2B ratio, 0.52. Prefill is compute bound and
scaled by luvia's long-prompt TTFT ratios (E2B prefills about as fast as 0.8B; 2B at 0.43 of it).

### G8-A cubie decode, T2-big, Q4_K_M, depth 512 (`avg_ts`)

| Model | Prediction | Band (holds if inside) |
|---|---:|---|
| M1 Qwen3.5 0.8B | 13.5 | ±20%: 10.8-16.2 |
| M2 Qwen3.5 2B | 6.4 | ±25%: 4.8-8.0 |
| M3 Qwen3.5 4B | 3.0 | ±30%: 2.1-3.9 |
| M4 Gemma 4 E2B | 5.0 | ±30%: 3.5-6.5 |
| ~~M5-S Gemma 4 E4B (Q3/IQ3)~~ dropped, L0-3 | 2.9 | ±35%: 1.9-3.9 (E4B Q4 at 2.6 by the Pi 5 ratio, × Q4 bytes ÷ M5-S bytes, taken here as × 1.1; the band covers all three candidates) |
| M1-Q8 | 10.1 | ±20%: 8.1-12.1 |

### G8-B decode at 4K depth

Decode at `-d 4096` divided by decode at `-d 512`, same model and arm, falls in [0.70, 1.00] for M1-M4 on T2-big.
Qwen3.5's mostly linear-attention layers and Gemma 4's sliding window keep the KV read small. Holds per model.

### G8-C prefill, T2-big

| Model | pp512 prediction | Band |
|---|---:|---|
| M1 | 40 | ±35%: 26-54 |
| M2 | 17 | ±35%: 11-23 |
| M3 | 8 | ±40%: 4.8-11.2 |
| M4 | 36 | ±40%: 22-50 |

pp4096 / pp512 falls in [0.55, 0.95] per model.

### G8-D thread arms (all Q4_K_M models that finish, depth 512 / pp512)

| Ratio | Band | Holds if |
|---|---|---|
| decode T8-all / T2-big | [0.85, 1.40] | median across M1-M4 inside |
| decode T6-little / T2-big | [0.55, 1.10] | same |
| prefill T8-all / T2-big | [1.40, 2.60] | same |
| prefill T6-little / T2-big | [0.60, 1.30] | same |

Prediction in words: decode hits the memory ceiling, so adding the A55s barely helps it and can hurt it (all threads
wait on the slow cores). Prefill is compute, so the A55s add real work.

### G8-E Gemma 4 E4B Q4_K_M fit test (6 GB)

E4B Q4_K_M is 5.4 GB on a board with 5.76 GB available. On luvia, E2B's `VmHWM` was 4.43 GB at `-c 4096`, mostly
file-backed (`RssFile` 3.38 GB), and llama.cpp maps the file, so the kernel can drop cold pages and re-read them
from the card instead of killing the process. Prediction, scored as one hit or miss: **the decode test at `-d 512`
completes inside the time cap, with `pgmajfault` and `mmcblk1` reads rising during it, at under 1.6 tok/s** (under
60% of the 2.6 the Pi 5 ratio would give). All three must hold. An OOM kill, a test past the cap, or a clean run with
no paging fails it, and whichever happens is the headline for E4B Q4_K_M.

### G8-F Vulkan

Prediction: **the attempt fails** (G5 success rule not met). A public port to the same GPU needed llama.cpp patches
and still corrupted Qwen generation. The failure mode is reported verbatim.

### G8-G Sustained run

Fan on (already at full duty), 10-12 minutes, T8-all, M2. The cpu zones' passive trip is 60 °C, 13-14 °C above idle.
Prediction: **no throttling.** The `cpufreq-cpu0`/`cpufreq-cpu6` and idle-injection cooling devices stay at 0 for the
whole run, the peak `cpub`/`cpul` zone stays under 60 °C, `skin_zone` stays under 48 °C, and the last minute's decode
is within 5% of the first minute's. All four must hold. The run reports the time each zone took to level off.

### G8-H Cold load from microSD

Sequential read of the card between 40 and 95 MB/s (UHS-I range). Cold load time for each of M2, M4, M5 within
±25% of file bytes ÷ measured `dd` rate, plus 2 s.

### G8-J luvia baseline

llama-bench decode at depth 512 on v1.2.0, within ±10% of sub-3b's server figures for the same files: M1 35.87, M2
17.12, M4 13.24, M1-Q8 26.94 (35.87 × 0.751). M3 and M5 are reported only (no earlier luvia figure).
**cubie T2-big / luvia decode** for M1, M2, M4: median in [0.30, 0.50].

## G9 What changes on the site for each outcome

- New article (working title "Radxa Cubie A7A for Local LLMs: Measured"). It links to the G0 pages. The thread
  advice comes from G8-D's result whatever it is.
- `best-models-under-3b-parameters`: one ARM row from G8-A, dated, linked to the record.
- `edge-llm-ladder-2026-12.md`: tier 3 becomes measured. The 6 GB fit replaces the 4 GB notes.
- If Vulkan works (G8-F fails), the article's GPU section becomes a how-to, and that command gets its one real run
  as written on the page.
- E4B: no quant tried fits cleanly (G13). The article says 6 GB stops at E2B and Qwen3.5 4B, and gives the E4B
  fit-test numbers.
- **Swappiness (article plan, Mark 2026-12-22):** the article says Radxa's image ships `vm.swappiness=100` with 3 GB
  zram, and that lowering it might help the 4B. That is **untested**: there's no arm for it, and the page says so.

## G10 Limits

- **NPU, public sources only, not measured.** No official Allwinner or Radxa runtime targets LLMs. Radxa's ACUITY SDK
  converts CNN-style models (TF, TFLite, PyTorch, ONNX, ...) to NBG/OpenVX with UINT8/INT8/INT16/BF16 quantization
  and never mentions LLMs. Community llama.cpp NPU backends (reef1994/a733-llama-npu-stack, tested on kernel 5.15; others listed
  in awesome-radxa-a733) report NPU decode slower than the CPU (5.02 vs 18.1 tok/s in one report) or kernel hangs
  at more than one offloaded layer, and only tiny models (SmolLM2-135M) running end to end. This board runs kernel
  6.6. The article says no runtime runs Gemma 4 or Qwen 3.5 on the NPU today, with the sources linked and dated.
- One board, one microSD card, one adapter. Card speed shapes load time only. Decode runs from RAM after load,
  except where G8-E is in play.
- Pi 5 figures are third-party, with different quants (UD-Q4_K_XL) and llama.cpp builds. They're context, not a
  head-to-head.
- llama-bench, not the server path. sub-3b's luvia rows came from `llama-server`, so G8-J checks that the harnesses agree.
- **Memory bandwidth, measured (reported only, session 0, Mark's amendment).** STREAM 5.10 (`stream.c` from
  cs.virginia.edu, sha256 `a52bae5e…231692b`), `gcc -O3 -fopenmp -DSTREAM_ARRAY_SIZE=40000000 -DNTIMES=20` (three
  arrays of 320 MB, far past every cache). It runs on cubie single-thread on an A76 (`OMP_NUM_THREADS=1 taskset -c 7`),
  on both A76s, and on all eight cores; on luvia it runs single-thread and on 8 threads. STREAM reports the best of
  20 trials per kernel, and the article says that. The figures are in session-0 results below and are labelled
  measured. The LPDDR5 clock still isn't published, and the 32-bit bus is from the SoC's spec.

## G11 Go conditions

1. ~~Login for Claude on cubie.~~ Done 2026-12-22 (Mark ran `ssh-copy-id` from Miu, and key login works).
2. Session 0 done (G7 step 1). Its build and load-test results and the M5-S pick are pasted into G3/G4.
3. Every pinned file load-tested on the pinned CPU build (rule 3), in session 0.
4. Harness (wrapper + sampler) committed, and one real run done on M1 in session 0, not scored.
5. Rig state set on both rigs: apt timers held (Mark, sudo, both rigs); Ollama stopped on luvia (done by Mark
   2026-12-22).
6. M5-S candidates downloaded, hashed and in LLM_repo.
7. Amendments pushed and mirrored before the cells they govern.
8. ~~Open: load setting and E4B arm.~~ Decided by Mark 2026-12-22, amendments L0-1 to L0-5.

## G12 Power: planned dated addition, not in this lock

Power and joules per token are left out of this lock (Mark, 2026-12-22). They come back as a dated amendment once
Mark has a USB-C PD inline meter, with their own predictions written before the power runs.

The INA226 logger used for the ESP32 pages (`esp32-p4-vs-s3-energy-per-token`) can't do this board:
- **USB-A in and USB-A out, so there are no CC lines.** A USB-C source only switches VBUS on when it sees the sink's
  pull-down on CC. With no CC path, the 5 V / 3 A USB-C PD adapter can't feed the board through the logger at all.
- **0.819 A ceiling.** The 0.1 Ω shunt puts the INA226's 81.92 mV full scale at 0.819 A. Radxa recommends a 15 W
  source, and the board is expected to draw more than 1 A under load.
- **Calibrated to 146 mA only.** The fit (2026-10-13, against an Aneng SZ20) covers the microcontroller range.
  Anything above that would be uncalibrated even if it fit the scale.

## L0 Amendments before the lock (Mark, 2026-12-22)

All of these were decided from session-0 findings, before any scored cell, and are written into the sections above.

- **L0-1 Scored arms use llama.cpp's defaults (mmap, `--repack 1`). Swap is a measured, reported signal, not a
  void rule.** Reason, found in session 0 before the lock: the default repack keeps a second copy of the weights in
  anonymous memory while the mmapped file pages stay resident, so weights end up in RAM twice. Radxa's image ships
  `vm.swappiness=100` with 2.96 GB of zram. Qwen3.5 4B Q4_K_M peaked at 5.41 GB and swapped 162,121 pages at the
  default settings (G13). Each cell reports `pswpin`/`pswpout`, `pgmajfault`, card reads and peak RSS.
- **L0-2 Reported-only load-setting arms:** M3 on T2-big with `-lm none` and with `--repack 0`, the same four tests.
  The same two settings also run on E4B Q4_K_M inside its fit test.
- **L0-3 The scored E4B arm (M5-S) is dropped.** Q3_K_M, IQ3_M, IQ3_XS and IQ2_M all failed the fit check (G13).
  Those results are in the record as reported findings. The E4B Q4_K_M fit test stays as written (G8-E). Each of its
  three load settings gets 15 minutes per llama-bench invocation and 45 minutes in total. The cap is applied per
  invocation, and each invocation holds two tests, so it is stricter than per test.
- **L0-4 Cooldown to 40 °C before each cell** (fan-on idle median 33.4/34.0 °C plus about 6 °C; Mark chose 40 over
  his first suggestion of 50). Not used inside the sustained arm.
- **L0-5 Throttling and the 60 °C passive trip are reported, not voids.** With the fan on, 8-thread loads sit at
  63-65 °C under `power_allocator` by design (G13 heat test). The only hard thermal stop is `skin_zone` at 48 °C.
  Throttling is a finding for the article.
- **L0-6 Article plan:** say that Radxa's default is swappiness 100, and that lowering it is untested. There's no
  arm for it.
- **L0-7 Fan correction:** the fan was unplugged for the G3 readout, both builds and the first session-0 work. Those
  numbers stay in the record, labelled FANLESS.
- **L0-8 Harness changes before the lock:** the sampler logs `scaling_max_freq` per policy; the cell wrapper takes
  `EXTRA` arguments and runs the cooldown; `fit_check.sh` creates its output folder before `fincore` (bug fixed
  after the Q3_K_M check).

## G13 Session 0 results (2026-12-22, before the lock, not scored)

Raw files are in `docs/bench-results/cubie-a7a-llm-2026-12/session0/{cubie,luvia}/`. Times are UTC.

**Fan.** The fan was unplugged for the G3 readout and both builds, including the Vulkan compile (Mark, 2026-12-22).
Mark then plugged it into the right header. These fanless numbers stay in the record, labelled, as a "what happens
without the fan" note. The pwm-fan device showed full duty the whole time. There's no
tachometer, so software can't tell whether the fan is spinning; Mark's eyes are the check. What that changes:
- **Idle, FANLESS** (22:07, in G3): cpu zones 46-47 °C. Mark's setup note of about 45 °C was from the same state.
- **Idle with the fan** (23:11, after 5 minutes idle): cpul 34.5, ddr 35.3, npu 34.7, cpub 35.8, gpu 33.9, skin
  31.1 °C, and every cooling device at 0 except pwm-fan 4/4. Mark measured the heatsink at 27 °C with an IR gun at
  about the same time.
- **During the Vulkan build, FANLESS** (8-thread compile, 23:01-23:03; Mark's correction: the fan was unplugged for
  the compile): cpub 60-64.5 °C,
  `cpufreq-cpu6` at step 6-8 of 11 (A76s at 1.2-1.5 GHz), `cpufreq-cpu0` at 0-4. A compile loads the chip harder than
  decode does. **G8-G (no throttling over 10 minutes) was written before this was seen and is not changed.**
- At the end of STREAM's 8-thread run (23:12), cpub was 52.1 °C with no throttle device engaged.

**Builds.** Both cubie builds come from a `--depth 1` clone of tag v1.2.0 (`7b923e60`, clean). CPU build: 22:19 → 22:33.
Native detection gives `-mcpu=cortex-a76.cortex-a55+crc+crypto+dotprod+noi8mm+nosve+nosme`, as expected, so the
G4 fallback isn't used. Vulkan build: 22:33 → 23:05, built. CMake found Vulkan 1.4.309 at `/usr/local/lib/libvulkan.so`
and printed "Including Vulkan backend". Both cmake logs print `UI: shallow clone, prebuilt UI version: b13368`
despite `-DLLAMA_USE_PREBUILT_UI=OFF`. That only affects the server's web UI, which no arm uses. sha256: CPU
`llama-bench` `fd85cf5e…18ef50`, `llama-cli` `fd737ca5…441b9a3d`, `llama-server` `3963aca6…ecdff7fb`; Vulkan
`llama-bench` `cf3d1eac…c8efc0`, `llama-cli` `4cddfa69…cf858275` (full hashes in `session0/cubie/build.out`).

**Working copies.** Every file on both rigs matches its pinned sha256 (`working_copies_sha256.txt` on each).

**Rule 3 load test.** Every pinned file loads and runs `llama-bench -p 32 -n 8 -r 1` on both rigs (exit 0): on cubie
on T2-big, M1, M1-Q8, M2, M3, M4 and M5; on luvia at `-t 8`, the same six plus Q3_K_M. Each smoke test printed a rate,
and those rates were seen before the lock (for example cubie T2-big tg at depth 0: M1 14.1, M2 6.6, M3 3.0, M4 5.7).
They come from 8-token runs at depth 0 and aren't scored. **The G8 predictions were written before any of them was
seen and are not changed.** The smoke tests run E4B Q4_K_M to completion on cubie (tg 2.8 at depth 0, 8 tokens), but
that says nothing about paging over a full decode test, which G8-E scores.

**Memory bandwidth, measured (STREAM, best of 20, MB/s):**

| Rig, threads | Copy | Scale | Add | Triad |
|---|---:|---:|---:|---:|
| cubie, 1 A76 (`taskset -c 7`) | 14,192 | 14,168 | 12,440 | 12,360 |
| cubie, 2 A76 (`taskset -c 6,7`) | 13,357 | 13,384 | 12,354 | 12,368 |
| cubie, 8 cores | 11,607 | 12,210 | 10,805 | 10,826 |
| luvia, 1 thread | 25,655 | 15,755 | 17,312 | 17,182 |
| luvia, 8 threads | 23,548 | 16,661 | 17,761 | 17,548 |

cubie: one A76 already reaches the ceiling, about 12.4 GB/s triad (65% of the 19.2 GB/s that LPDDR5-4800 on a 32-bit
bus would give). Using all eight cores lowers it by about 12%. luvia's triad is about 1.4× cubie's.

**M5-S pick (G4 rule, one candidate at a time):**

| Candidate | Bytes | decode tg128 @ d512, T2-big | `pgmajfault` + | zram `pswpin` + | read from card | peak `VmHWM` | Result |
|---|---:|---:|---:|---:|---:|---:|---|
| Q3_K_M | 4,898,730,464 | 2.02 | 22,147 | 21,758 | 4,988 MB (102% of file) | 5.67 GB | FAIL |
| IQ3_M | 4,767,781,344 | 1.09 | 7,760 | 7,386 | 2,666 MB (56%) | 5.11 GB | FAIL |
| IQ3_XS | 4,632,039,904 | 1.09 | 34,429 | 33,782 | 2,460 MB (53%) | 4.95 GB | FAIL |
| IQ2_M (fallback) | 3,959,908,832 | 1.24 | 19,871 | 19,622 | 710 MB (18%) | 4.64 GB | FAIL |

Notes:
- **Harness bug:** on the Q3_K_M run, `fit_check.sh` created its output folder after the `fincore` call, so that
  `fincore` record is missing. The warm read itself ran. The bug was fixed before IQ3_M.
- After the warm read, `fincore` showed only 3.8 of 4.4 GiB (IQ3_M) and 3.7 of 4.3 GiB (IQ3_XS) resident. The page
  cache can't hold these files next to the process.
- The IQ quants decode at about half Q3_K_M's rate on this CPU, although they're smaller.

**No E4B candidate passes, and the cause isn't only file size (found in session 0; needs Mark before the lock).**
- **llama.cpp's CPU repack keeps a second copy of the weights in RAM.** With the default `--repack 1`, Q4_K/Q3_K
  weights are repacked for the dotprod kernels into anonymous memory, while the mmapped file pages stay resident
  until the kernel evicts them. Qwen3.5 4B Q4_K_M (3.01 GB file), smoke test on T2-big: peak `RssAnon` 2.88 GB +
  `RssFile` 2.53 GB = 5.41 GB `VmHWM`, with 162,121 zram swap-ins and 163,429 swap-outs. The smaller files didn't
  swap: E2B 0, 2B 0, 0.8B 0. E4B Q4_K_M swapped 69,022 pages.
- **The board swaps eagerly:** `vm.swappiness` = 100, with 2.96 GB of zram.
- **Diagnostics on M3 Qwen3.5 4B Q4_K_M** (`-p 32 -n 8`, T2-big, not scored):

  | Load setting | pp32 | tg8 | `pswpin` + | Peak `RssAnon` / `RssFile` |
  |---|---:|---:|---:|---|
  | default (mmap, `--repack 1`) | 7.06 | 3.04 | 162,121 | 2.88 / 2.53 GB |
  | `-lm none` (no mmap), repack on | 7.15 | 3.03 | 26,465 | 3.42 / 0.01 GB |
  | `--repack 0` (mmap) | 3.94 | 2.54 | 0 | 0.17 / 2.82 GB |

- **E4B Q3_K_M with `--repack 0`:** `VmHWM` 3.11 GB, but decode still re-read 5.56 GB from the card (114% of the file)
  with 12,130 swap-ins, at 1.87 tok/s. So it still FAILS. E4B's decode working set doesn't stay in the page cache on
  this board at any quant tried.
- **What this does to the lock:** under the G6 void rule (any zram swap-in voids a cell), M3's cells at the default
  setting would be voided, and M5-S has no candidate. **Mark decides** (G11 item 8): which load setting the scored
  arms use, whether the swap void rule changes, and what happens to the E4B arm.

**Fan-on idle baseline (Mark's protocol, 2026-12-23 00:45:39 → 01:02:46 UTC).** The board was untouched for 15
minutes (load average 0.00), then every zone was sampled once a second for 120 s. Room temperature was 23 °C (Mark).

| Zone | min | median | max (°C) |
|---|---:|---:|---:|
| cpul | 32.36 | 33.42 | 34.35 |
| ddr | 32.36 | 33.60 | 34.47 |
| npu | 32.36 | 33.23 | 34.16 |
| cpub | 33.11 | 34.04 | 34.78 |
| gpu | 32.55 | 33.36 | 34.04 |
| cpul_idle | 32.36 | 33.42 | 34.35 |
| cpub_idle | 33.11 | 34.04 | 34.84 |
| skin | 30.62 | 30.81 | 30.97 |

**Fan-on idle is cpul 33.4 °C, cpub 34.0 °C (medians).** Mark measured the heatsink surface at 26 °C with an IR gun
(fan on, idle, about 16:45 PT). That is a surface reading, not an SoC reading. The on-die zones read 7-8 °C higher,
and room air was 23 °C.

**Idle quirk:** at idle, `power_allocator` sets the cpufreq cooling devices to high states (cpu6 at 11 of 11, A76
cap at 416 MHz) in 68 of 120 samples, at 33-34 °C. It caps idle cores; it isn't thermal stress. So a cooling-device
state alone isn't a throttle signal. Under load, the cap is read from `scaling_max_freq` (L0-8).

**Fan-on worst case (reported only, `session0/cubie/heat/`), 2026-12-23:**

| Test | Duration | Peak cpul / cpub / gpu / ddr / skin (°C) | A55 cap (policy0): median / lowest / % samples capped | A76 cap (policy6): median / lowest / % capped |
|---|---|---|---|---|
| A: fresh 8-thread CPU build of llama.cpp (01:04-01:17) | 775 s | 60.5 / 62.7 / 57.9 / 56.2 / 36.5 | 1.61 GHz / 416 MHz / 61% | 1.72 GHz / 416 MHz / 82% |
| B: back-to-back `llama-bench -m M2 -t 8 -p 512 -n 0 -r 1` (01:17-01:23) | 323 s | 65.2 / 65.6 / 61.4 / 59.1 / 37.1 | 1.40 GHz / 416 MHz / 79% | 1.51 GHz / 416 MHz / 90% |

- B's 7 repetitions ran at 25.9-26.7 tok/s pp512 (first 26.7, last 26.0). The cap settles, it doesn't run away, and
  the rate stays within 3%.
- Cooldown from the end of A (cpul 47.9, cpub 49.0) to under 40 °C took about 20 s with the fan on.
- Skin peaked at 37.1 °C, 11 °C under the 48 °C stop.
- With the fan unplugged, the Vulkan compile reached 60-64.5 °C with the A76s at 1.2-1.5 GHz (above). With the fan
  on, the hottest LLM load in the plan reaches about the same temperatures and caps. The difference is that it
  reaches them more slowly and cools back in seconds.

**G8-G as written** (no throttling over 10-12 minutes of T8-all decode on M2) **is very unlikely to hold.** All-core
prefill on the same model capped the A76s in 90% of samples within 5 minutes. Decode loads the cores less than
prefill, so it isn't settled, but a miss is the expected outcome. G8-G's wording is not changed.

