# Gemma 4 KV cache size, read from llama.cpp's log

2026-12-26, tamanna (RTX 3090 24 GB, driver 580.196.07). Not pre-registered: these are allocation sizes that llama.cpp prints at
load, not timings or scores. Run to check a reader's correction to our Gemma 4 guide (Julian Altmann, ai-on-mac.com), who
reported 3,760 MiB at 32K and 11,440 MiB at 128K for the 31B on llama.cpp build 13368, f16, one slot. **We got the same two numbers.**

- **Build:** llama.cpp v1.2.0, commit `7b923e60`, CUDA 12.8. Flags: `-fa on -fit off -lv 4`, text only, default `-ub 512`.
- **Script and raw output:** `kv.sh`, `kv.out`. Each load that came up also answered one short prompt.

| Load | Global layers | Sliding layers | Total KV | Process VRAM | Loaded? |
|---|---:|---:|---:|---:|---|
| 31B, 4K, f16 | 320 | 1,200 | 1,520 | 19,464 | yes |
| 31B, 8K, f16 | 640 | 1,200 | 1,840 | 19,788 | yes |
| **31B, 32K, f16** | 2,560 | 1,200 | **3,760** | 21,732 | yes |
| 31B, 48K, f16 | 3,840 | 1,200 | 5,040 | 23,028 | yes |
| 31B, 64K, f16 | 5,120 | 1,200 | 6,320 | | no, out of memory |
| **31B, 128K, f16** | 10,240 | 1,200 | **11,440** | part on CPU | yes, `-ngl 35` |
| 31B, 256K, f16 | 20,480 | 1,200 | 21,680 | part on CPU | yes, `-ngl 20` |
| 31B, 32K, f16, default slots (4, unified) | 2,560 | 3,600 | 6,160 | | no, out of memory |
| 31B, 32K, f16, `-np 4` | 2,560 | 4,800 | 7,360 | part on CPU | yes, `-ngl 40` |
| 31B, 64K, q8_0 | 2,720 | 637.5 | 3,357.5 | 21,862 | yes |
| 31B, 128K, q8_0 | 5,440 | 637.5 | 6,077.5 | | no, out of memory |
| 31B, 128K, q4_0 | 2,880 | 337.5 | 3,217.5 | 22,298 | yes |
| E4B, 32K / 128K, f16 | 512 / 2,048 | 40 | 552 / 2,088 | 3,948 / 5,580 | yes |
| E2B, 32K / 128K, f16 | 192 / 768 | 12 | 204 / 780 | 2,948 / 3,620 | yes |

All sizes in MiB. One slot (`-np 1`) unless the row says otherwise.

## Filling the 48K context

The table's process figures were read after one short prompt. `fill.sh` then loaded the 31B at `-c 49152`, f16, `-np 1`, all 61
layers on the GPU, and used 49,150 of the 49,152 tokens: a 48,640-token prompt and 510 generated. VRAM was read about four times a second.

| | MiB |
|---|---:|
| Process after load | 23,026 |
| Process peak | **23,042** |
| Card used, peak | 23,060 |
| Card free, lowest | **1,063** |

It ran without an error. The card had no monitor attached. The driver reserves 454 MiB of the 24,576, which is counted in neither figure.

**Where the weights went:** 17,459.85 MiB on the GPU and 756 MiB in system RAM (`CPU_Mapped`), with every layer offloaded. The
part in RAM is the token embedding table. On E4B it's 2,205 + 525 MiB and on E2B 2,380 + 408 MiB, because those two also have a per-layer
embedding table.

## The arithmetic

From Google's `config.json` (31B: 60 layers, 50 sliding and 10 global):

- Global: 10 layers × 4 KV heads × 512 × 2 (K and V) × 2 bytes = 80 KiB per token, for the whole context.
- Sliding: 50 layers × 16 KV heads × 256 × 2 × 2 bytes = 800 KiB per cell, for 1,536 cells (1,024 window + 512 batch).
- Adding the two as if both applied to every token gives 880 KiB, which is the "~0.85 MB per token" our guide had.

**26B-A4B is computed, not measured** (no file on hand): 5 global layers × 2 KV heads gives 20 KiB per token, plus 300 MiB for 25
sliding layers. That's 2,860 MiB at 128K and 5,420 MiB at 256K.

## Files

| File | sha256 |
|---|---|
| gemma-4-31B-it-Q4_K_M.gguf (unsloth, revision `12e99a2f`, an earlier upload than today's) | `9fdf3dc8…98254a1` |
| google_gemma-4-E4B-it-Q4_K_M.gguf | `d35a3aa7…dbefe9f` |
| google_gemma-4-E2B-it-Q8_0.gguf | `bb145c0e…d78732` |
