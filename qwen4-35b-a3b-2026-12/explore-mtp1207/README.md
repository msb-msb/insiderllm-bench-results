# Qwen 4 35B-A3B: MTP re-run on the updated MTP weights (exploratory, 2026-12-07)

**Result:** with Qwen's 12-07 MTP weights, MTP **helps on long prompts and is about break-even on short ones** on the RTX 3090:
- Best setting: the built-in head at `--spec-draft-n-max 2`, at **1.125×** of MTP off on the long prompt and **0.981×** on the short.
- At P6's n-max 3, the short prompt is still a loss (0.87–0.88×).

Not scored and outside the pre-registration, so P6 stays a miss as scored.

## Files
- Upstream: Qwen/Qwen4-35B-A3B `e45bb9529f2e` "Update MTP weights (1207)", 12:22 UTC. Unsloth re-quantized at repo rev `400b9113`
  (13:51–14:07 UTC).
- `prep-mtp1207.sh` + `prep-mtp1207.out` + `prep-mtp1207-retry.out`, on Tamanna:
  - The new Q8_0 head was downloaded at 400b9113.
  - COPIES of the 85a51187 shard 1 files (UD-Q4_K_M, UD-IQ1_S) were patched with Unsloth's `graft_mtp.py`. Its git blob 20478a02
    matches; it's included here. It writes only the `blk.40.*` byte range: 0.59 GB for Q4, 0.49 GB for IQ1_S.
  - The first graft attempt failed before writing anything: huggingface_hub 2.6 removed the `stream=` keyword. The retry used
    huggingface_hub 0.36.2.
  - All files were verified against the sha256 that HF publishes at 400b9113 (`SHA256SUMS`). The 12-04 files were not modified.
- LLM_repo (ae):
  - Mirror: Miu `Storage_Disk_1/LLM_repo/unsloth-Qwen4-35B-A3B-GGUF-400b9113/`, hashed on Miu (MIRROR_VERIFIED 12-07).
  - Canonical: Rushuna `/mnt/llmdata/LLM_repo/unsloth-Qwen4-35B-A3B-GGUF-400b9113/`, copied from the Miu mirror 2026-12-07 14:46–14:51 PT
    in a window CC#3 granted, then `sha256sum -c` on Rushuna (all OK, 14:53). The download is finished under (ae).

## Run
- **Where:** Tamanna, RTX 3090, driver 580.196.07, llama.cpp b13012 (4066b9d4).
- **How:** q4bench `tamanna_mtp` requests (same prompts, warm-up, prime then measured, eviction, sampler), `-ncmoe 0`, 3 rounds.
  Rotation: r1 as listed, r2 reversed, r3 rotated by 3. Runner: `explore-mtp1207.py`. Output: `run-mtp1207/results.jsonl`
  (`arm: X-MTP1207`).
- **Modes:** off; new built-in and `-md` at n-max 3 and n-max 2; old weights (85a51187 shard 1, old head) built-in and `-md` at n-max 3
  as a same-session anchor.

Decode is in tok/s, mean (min..max) of the 3 measured requests; the ratio is against MTP off in this session; acceptance is pooled.

| mode | short | × off | acc | long | × off | acc |
|---|---|---|---|---|---|---|
| off | 122.44 (122.29..122.56) | 1.000 | | 118.54 (118.50..118.57) | 1.000 | |
| new built-in n3 | 106.02 (104.10..107.66) | 0.866 | 0.358 | 119.26 (115.59..124.16) | 1.006 | 0.481 |
| new md n3 | 107.90 (104.96..109.39) | 0.881 | 0.378 | 127.63 (125.91..129.36) | 1.077 | 0.569 |
| **new built-in n2** | 120.13 (116.29..123.43) | **0.981** | 0.489 | 133.34 (130.62..134.97) | **1.125** | 0.661 |
| new md n2 | 118.07 (116.52..120.73) | 0.964 | 0.501 | 124.13 (122.60..125.71) | 1.047 | 0.615 |
| old built-in n3 | 103.87 (102.69..104.76) | 0.848 | 0.343 | 115.45 (114.22..117.09) | 0.974 | 0.458 |
| old md n3 | 101.34 (98.31..106.37) | 0.828 | 0.336 | 114.35 (112.61..115.87) | 0.965 | 0.468 |

**Reading:**
- The old-weight anchors match the 12-05 b13012 rows (`../explore-b13012/`: 0.840 / 0.811 short, 0.911 / 0.916 long) within 0.07
  (the largest gap is long built-in, 0.974 vs 0.911), and P6 on b12977 within 0.04. The gain is therefore the weights.
- The vendor claims (Unsloth, B200, UD-Q4_K_XL, 1.51× built-in / 1.63× Q8_0) are not reproduced on a 3090.
