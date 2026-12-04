# sub-3b-speed-2026-12 RESULTS

**Scored against the pre-registration** `docs/candidates/sub-3b-speed-2026-12.md`, locked 2026-12-02 in commit
`37725671` (sha256 `dd05791471c3e6b2692a0e2f9b6e03d9921a5f95ff23c45bfffe1ee76b674b0e`, also in the `.sha256` file). One
amendment, A1 (uncho, swap off), was appended 2026-12-03 in `77c61856` before the cells it governs; the amended file's
sha256 is `7e728be5d010e5b7e7ce663e2b784c4b1ff7c5f0cf85262048dc94738f39fa64`.

**Scoring code:** `analysis/score.py`, run from this directory (`python3 -I analysis/score.py`). It takes, per rig ×
model × quant × prompt, the last `cell` event with an empty void list. Its bands are copied from the pre-reg's G8
tables. The script was written and extended while the rigs ran, after some cells were in; it applies the locked bands
mechanically and was not changed to move any verdict. The tables under "Every number" are its output, unchanged.

**Stack:** llama.cpp `94be107a` on every rig: CPU-native builds on luvia and uncho, CUDA 12.8 builds for sm_75 (Miu)
and sm_86 (Rushuna). One `llama-server` per model × quant × rig, `-c 4096 -np 1 --jinja --cache-ram 0
--reasoning-budget 0`; CPU `-t 8 -ngl 0`, GPU `-ngl 99 -fa on -t 4 --fit off`. 256 generated tokens per request
(`ignore_eos`), temperature 0, 1 warm-up plus 3 scored requests per cell. Every working copy matched its pinned sha256
on the day (`*/working_copies_sha256.txt`, `luvia/driver.log`, `uncho` staging verify 2026-12-02 20:17Z).

## Rigs and when they ran

| Rig | Hardware | Cells | Ran (PT) |
|---|---|---|---|
| Rushuna | RTX 3060 12 GB, i7-7700, 32 GB DDR4-2133, PCIe 3.0 x16 | 32 (8 × Q4_K_M, Q8_0 × P-S, P-L) | 2026-12-02 15:39 → 15:49 |
| uncho | i7-6700T 4C/8T, 1 × 8 GB DDR4 (single channel) | 16 (Q4_K_M) | 2026-12-02 15:39 → 12-03 09:23 (A1 cells on 12-03, swap off) |
| luvia | i7-6700T 4C/8T, 2 × 8 GB DDR4-2133 (dual channel) | 32 (Q4_K_M, Q8_0) | 2026-12-03 10:42 → 12:23 |
| Miu | GTX 1650 4 GB GDDR5 driving the desktop (380 MiB in use at idle), PCIe 3.0 x16 | 16 (Q4_K_M) | 2026-12-03 23:59 → 12-04 00:10 |

All 96 cells scored. None ended unscored. Re-runs scored: Rushuna M8 Q8_0 P-L (swap); uncho M1, M3 and M4 Q4 P-L
(spread, swap, swap); luvia M1 Q4 P-L (spread 7.4%). uncho M6 (both prompts) and M7 P-S are A1 re-runs; their voided
attempts stay in the JSONL files and in the A1 table of the pre-reg.

## Verdicts

| Prediction | What it says | Result | Verdict |
|---|---|---|---|
| G8-A uncho | Q4 P-S gen inside each model's band | 8 of 8 inside (22.50 M1 … 6.16 M6 tok/s) | **HELD** |
| G8-A luvia | same, luvia bands | 8 of 8 inside (35.87 M1 … 9.94 M6 tok/s) | **HELD** |
| G8-A-Q8 | luvia Q8/Q4 gen = Q4 bytes ÷ Q8 bytes ±10% | 7 of 8; M6 high (0.653 vs 0.529–0.647) | **HELD 7/8** (M6 FAILED) |
| G8-A-ratio | luvia/uncho gen in [1.50, 1.75] | 8 of 8 (1.58–1.67) | **HELD** |
| G8-B | P-L TTFT = prompt_n × params / 150 ±30%, scored M1, M2, M5, M7, M8 | 5 of 5 on uncho, 5 of 5 on luvia | **HELD** |
| G8-B ratio | luvia/uncho P-L TTFT in [0.85, 1.05] | 8 of 8 (0.91–0.99) | **HELD** |
| G8-C bands | Rushuna Q4 P-S gen inside band | 7 of 8; M3 169.2 vs 172–319 | **HELD 7/8** (M3 FAILED low) |
| G8-C TTFT | Rushuna Q4 P-L TTFT ≤ 1.0 s | 8 of 8 (max 0.53 s, M6) | **HELD** |
| G8-C Q8/Q4 | Rushuna Q8/Q4 gen = byte ratio ±15% | 3 of 8 (M2, M4, M8); M1, M3, M5, M6, M7 high | **FAILED 5/8** |
| G8-C VRAM | pid VRAM peak ≤ file + 1 GiB | 8 of 8 at Q4 and Q8 | **HELD** |
| G8-D bands | 1650 Q4 P-S gen inside band (M4 had none: predicted not to load) | 7 of 7 | **HELD** |
| G8-D ratio | 1650/luvia gen, M5–M8 median in [3.0, 4.5] | median 3.63 (3.59–3.86) | **HELD** |
| G8-F | fit at `-ngl 99 --fit off` with the desktop: all load except M4 | 7 of 8; M4 loads too | **HELD 7/8** (M4 FAILED) |
| G8-G C3a | 3–3.9B `VmHWM` 2.3–3.1 GB, ≥3 of 4 in 2.0–3.0 | 0 of 4 on either CPU rig (3.65–4.12 GB) | **FAILED** |
| G8-G C3b | Qwen3.5 2B `VmHWM` 1.6–2.2 GB | 2.08 GB on uncho and luvia | **HELD** |
| G8-G drift | `VmHWM` end within 5% of after warm-up | ≤ 0.1% on every cell | **HELD** |

### Article claims (G1)

| Claim | Says | Measured | Verdict |
|---|---|---|---|
| C1 | desktop i7: 1B Q4 30–60 tok/s, 3B Q4 12–25 tok/s | luvia (i7-6700T, 35 W, dual-channel DDR4-2133): M1 35.87 holds; 3B: M5 12.30, M6 9.94, M7 10.80, M8 11.83 | **FAILS** (3 of 4 3B models under 12) |
| C2 | single-channel RAM cuts throughput 50–70% | 1 − uncho/luvia: median 38.5% (36.7–40.1%) | **FAILS low** |
| C3a | 3B ≈ 2.5 GB total with context | `VmHWM` 3.65 (M5), 4.12 (M6), 3.81 (M7), 3.93 (M8) GB, same on both CPU rigs | **FAILS** |
| C3b | Qwen3.5 2B ≈ 2.0 GB | 2.08 GB on both CPU rigs | **HOLDS** |
| C4(a) | a 4 GB GPU fully offloads a 3B Q4 | all four 3B Q4 load on the 1650 with the desktop; card peak 2,651–2,995 MiB incl. 380 MiB desktop | **HOLDS** |
| C4(b) | 4 GB GPU 2–3× faster than CPU | 3.6× luvia (median M5–M8), about 6× uncho | **FAILS high** |

The pre-reg predicted C1, C2 and C4(b) to fail and C3a, C3b and C4(a) to hold. C3a was the miss: the prediction
counted file + KV + ~0.3 GB compute buffer; measured `RssAnon` alone is 1.7–2.0 GB for M5–M8, so the compute
and host-side buffers at `-c 4096` are larger than the 0.3 GB assumed.

## What the record shows beyond the predictions

- **Gemma 4 E2B (M4) fits the 1650 because most of it doesn't go there.** At `-ngl 99` the server's VRAM peak was
  1,708 MiB for a 3.46 GB file; `RssFile` was 2.38 GB against 0.38 GB for M5. llama.cpp keeps the per-layer
  embedding tables in host memory. It still ran at 49.9 tok/s (P-S). On CPU its `VmHWM` is 4.43 GB, the highest in
  the set, mostly file-backed (3.38 GB `RssFile`).
- **Ministral-3 3B (M6) carries a long default system prompt.** Its chat template adds one when the request has no
  system message: the short prompt (25 tokens for Qwen3.5 0.8B) reaches the model as 548 tokens on every rig, and P-L as 2,210 against
  ~1,650 for the others. That is why its P-S TTFT is 11.8 s on luvia, 12.0 s on uncho and 3.0 s on the 1650, and why
  its P-L TTFT (54–55 s on CPU) is the slowest. It is also why G8-B scored M6 as report-only.
- **Q8 costs less speed than its size suggests on the GPU.** On Rushuna, Q8/Q4 ran 0.68–0.86 against byte ratios of
  0.59–0.70: small models on a 360 GB/s card aren't purely bandwidth bound. On luvia's CPU the ratio tracked bytes
  within 10% for 7 of 8.
- **LFM3-1.7B (M3)** is faster than its 1.1 GB file predicts on CPU (20.31 tok/s on luvia vs Qwen3.5 2B's 17.12) but
  fell just under its Rushuna band (169.2 vs 172).

## Deviations and rig state

- **Miu ran with swap off,** set by Mark at the start of the window (`swapoff -a`, about 9 GB had been in swap). A1
  covered uncho only; Miu's swap state was not named in the pre-reg. Recorded in `miu/state_start.txt`. With swap off
  the swap void can't fire; nothing else changes, and on a GPU cell the weights are in VRAM.
- **Miu's apt timers were active** (the pre-reg says held for the window); luvia, Rushuna and uncho show them inactive.
  No void rule depends on it. Browsers and Thunderbird were closed by Mark before the window; GPU idle 380 MiB.
- **luvia ran with swap on and never used it** (`pswpin`/`pswpout` 0 at start and end). Ollama stopped by Mark;
  `~/.cache/pip` was cleared (with Mark's OK) to make room for one-at-a-time staging.
- **Miu CPU temperature** rose from 52 °C to 77 °C over the window; no cell came near the 90 °C void line.

## Limits (from the pre-reg, G10)

One CPU generation (Skylake i7-6700T, DDR4-2133): no DDR5, no AMD, no laptop. One 4 GB card, with a desktop on it.
256 tokens at temperature 0 with `ignore_eos`, context fixed at 4,096. Speed and memory only; no quality scoring.

## Every number

### G8-C Rushuna RTX 3060

| Model | Q4 P-S gen | band | verdict | Q4 P-L TTFT s | ≤1.0 s | Q8 P-S gen | Q8/Q4 | pred (bytes) ±15% | verdict | VRAM peak MiB Q4 / Q8 | ≤ file+1 GiB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 | 269.3 | 210-390 | holds | 0.16 | holds | 231.8 | 0.861 | 0.694 (0.590-0.798) | FAILS high | 772 / 1014 | holds |
| M2 | 171.8 | 143-238 | holds | 0.25 | holds | 129.7 | 0.755 | 0.671 (0.571-0.772) | holds | 1534 / 2184 | holds |
| M3 | 169.2 | 172-319 | FAILS low | 0.22 | holds | 121.5 | 0.718 | 0.596 (0.506-0.685) | FAILS high | 1296 / 2008 | holds |
| M4 | 127.8 | 84-156 | holds | 0.15 | holds | 99.7 | 0.780 | 0.697 (0.593-0.802) | holds | 1720 / 2614 | holds |
| M5 | 129.1 | 100-150 | holds | 0.36 | holds | 87.9 | 0.681 | 0.585 (0.497-0.672) | FAILS high | 2326 / 3624 | holds |
| M6 | 112.9 | 100-150 | holds | 0.53 | holds | 76.9 | 0.681 | 0.588 (0.500-0.676) | FAILS high | 2672 / 4108 | holds |
| M7 | 110.8 | 100-150 | holds | 0.43 | holds | 78.1 | 0.705 | 0.600 (0.510-0.690) | FAILS high | 2594 / 3974 | holds |
| M8 | 127.4 | 100-150 | holds | 0.36 | holds | 86.0 | 0.675 | 0.590 (0.502-0.679) | holds | 2574 / 3910 | holds |

PCIe min across scored cells: [(3, 16)]. Unscored cells: none.
Cells scored on the allowed re-run: [('M8', 'Q8_0', 'P-L')].

### G8-A / G8-B / G8-G uncho (CPU)

| Model | Q4 P-S gen | band | verdict | P-L prompt_n | P-L TTFT s | G8-B pred (±30%) | verdict | VmHWM GB end | RssAnon / RssFile GB | HWM drift warm→end |
|---|---|---|---|---|---|---|---|---|---|---|
| M1 | 22.50 | 21.0-25.6 | holds | 1653 | 7.88 | 8.5 (5.9-11.0) | holds | 0.97 | 0.42 / 0.55 | +0.1% |
| M2 | 10.45 | 9.5-11.7 | holds | 1653 | 17.39 | 21.4 (15.0-27.8) | holds | 2.08 | 0.77 / 1.31 | +0.0% |
| M3 | 12.60 | 9.9-16.5 | holds | 1650 | 17.78 | report only | – | 1.99 | 0.91 / 1.07 | +0.0% |
| M4 | 8.38 | 5.3-9.8 | holds | 1672 | 8.33 | report only | – | 4.43 | 1.05 / 3.38 | +0.0% |
| M5 | 7.37 | 6.5-8.7 | holds | 1660 | 36.23 | 34.1 (23.9-44.3) | holds | 3.65 | 1.78 / 1.87 | +0.0% |
| M6 (A1) | 6.16 | 5.8-7.8 | holds | 2210 | 55.09 (A1) | report only | – | 4.12 | 2.03 / 2.09 | +0.0% |
| M7 (A1) | 6.53 | 5.7-7.7 | holds | 1622 | 40.44 | 36.8 (25.7-47.8) | holds | 3.81 | 1.69 / 2.12 | +0.0% |
| M8 | 7.15 | 6.1-8.3 | holds | 1627 | 35.97 | 34.8 (24.4-45.3) | holds | 3.93 | 1.95 / 1.98 | +0.0% |

Unscored cells: none. Re-run scored: [('M1', 'Q4_K_M', 'P-L'), ('M3', 'Q4_K_M', 'P-L'), ('M4', 'Q4_K_M', 'P-L')].

### G8-A / G8-B / G8-G luvia (CPU)

| Model | Q4 P-S gen | band | verdict | P-L prompt_n | P-L TTFT s | G8-B pred (±30%) | verdict | VmHWM GB end | RssAnon / RssFile GB | HWM drift warm→end |
|---|---|---|---|---|---|---|---|---|---|---|
| M1 | 35.87 | 33.8-41.3 | holds | 1653 | 7.20 | 8.5 (5.9-11.0) | holds | 0.97 | 0.42 / 0.55 | +0.1% |
| M2 | 17.12 | 15.8-19.3 | holds | 1653 | 16.73 | 21.4 (15.0-27.8) | holds | 2.08 | 0.77 / 1.31 | +0.0% |
| M3 | 20.31 | 16.7-27.8 | holds | 1650 | 17.36 | report only | – | 1.99 | 0.91 / 1.07 | +0.0% |
| M4 | 13.24 | 8.8-16.3 | holds | 1672 | 8.07 | report only | – | 4.43 | 1.05 / 3.38 | +0.0% |
| M5 | 12.30 | 10.8-14.6 | holds | 1660 | 35.48 | 34.1 (23.9-44.3) | holds | 3.65 | 1.78 / 1.87 | +0.0% |
| M6 | 9.94 | 9.7-13.1 | holds | 2210 | 54.37 | report only | – | 4.12 | 2.03 / 2.09 | +0.0% |
| M7 | 10.80 | 9.5-12.9 | holds | 1622 | 39.72 | 36.8 (25.7-47.8) | holds | 3.81 | 1.68 / 2.12 | +0.0% |
| M8 | 11.83 | 10.3-13.9 | holds | 1627 | 35.32 | 34.8 (24.4-45.3) | holds | 3.93 | 1.95 / 1.98 | +0.0% |

Unscored cells: none. Re-run scored: [('M1', 'Q4_K_M', 'P-L')].

### G8-A-Q8 / G8-A-ratio / G8-B ratio / C2 (luvia vs uncho)

| Model | luvia Q8/Q4 gen | pred (bytes) ±10% | verdict | luvia/uncho gen | [1.50, 1.75] | luvia/uncho P-L TTFT | [0.85, 1.05] | C2 cut 1−uncho/luvia |
|---|---|---|---|---|---|---|---|---|
| M1 | 0.751 | 0.694 (0.624-0.763) | holds | 1.595 | holds | 0.914 | holds | 37.3% |
| M2 | 0.704 | 0.671 (0.604-0.738) | holds | 1.639 | holds | 0.962 | holds | 39.0% |
| M3 | 0.649 | 0.596 (0.536-0.655) | holds | 1.612 | holds | 0.977 | holds | 38.0% |
| M4 | 0.698 | 0.697 (0.627-0.767) | holds | 1.580 | holds | 0.969 | holds | 36.7% |
| M5 | 0.630 | 0.585 (0.526-0.643) | holds | 1.669 | holds | 0.979 | holds | 40.1% |
| M6 | 0.653 | 0.588 (0.529-0.647) | FAILS high | 1.613 | holds | 0.987 | holds | 38.0% |
| M7 | 0.641 | 0.600 (0.540-0.660) | holds | 1.653 | holds | 0.982 | holds | 39.5% |
| M8 | 0.622 | 0.590 (0.531-0.649) | holds | 1.654 | holds | 0.982 | holds | 39.6% |

C2: median cut 38.5% (range 36.7-40.1%) vs [50%, 70%]: FAILS low.
C1: M1 35.87 in 30-60 (holds); M5-M8 M5 12.30 (holds), M6 9.94 (FAILS low), M7 10.80 (FAILS low), M8 11.83 (FAILS low) vs 12-25 → FAILS.
C3b: M2 VmHWM luvia 2.08 GB, uncho 2.08 GB vs 1.6-2.4 → holds on both CPU rigs.

### G8-D / G8-F Miu GTX 1650 4 GB (Q4_K_M, -ngl 99 --fit off, display attached)

| Model | G8-F pred | loads? | verdict | P-S gen | G8-D band | verdict | P-L gen | P-L TTFT s | VRAM pid peak MiB | card peak MiB | 1650/luvia P-S |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 | loads | loads | holds | 116.13 | 91-169 | holds | 111.47 | 1.89 | 716 | 1099 | 3.24 |
| M2 | loads | loads | holds | 61.98 | 51-77 | holds | 60.31 | 4.27 | 1474 | 1857 | 3.62 |
| M3 | loads | loads | holds | 69.73 | 57-107 | holds | 68.05 | 4.47 | 1238 | 1621 | 3.43 |
| M4 | fails | loads | FAILS | 49.87 | none (predicted not to load) | – | 47.43 | 2.31 | 1708 | 2091 | 3.77 |
| M5 | loads | loads | holds | 44.22 | 34-52 | holds | 40.24 | 8.98 | 2268 | 2651 | 3.59 |
| M6 | loads | loads | holds | 38.33 | 34-52 | holds | 34.43 | 13.46 | 2612 | 2995 | 3.86 |
| M7 | loads | loads | holds | 39.22 | 34-52 | holds | 36.49 | 10.65 | 2536 | 2919 | 3.63 |
| M8 | loads | loads | holds | 42.92 | 34-52 | holds | 38.21 | 8.97 | 2514 | 2897 | 3.63 |

PCIe min across scored cells: [(3, 16)]. Unscored cells: none. Re-run scored: none.
C4(a): every 3.0-3.9B Q4 model loads at -ngl 99 --fit off → holds.
1650/luvia gen, M5-M8: 3.59, 3.86, 3.63, 3.63; median 3.63. G8-D ratio [3.0, 4.5]: holds. C4(b) [2.0, 3.0]: FAILS high.

