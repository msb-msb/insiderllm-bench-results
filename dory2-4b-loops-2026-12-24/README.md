# Dory2.0 4B at 1 to 4 loops: RTX 3060, RTX 3090 and a CPU (run 2026-12-24 to 25)

Pre-registration: `candidates/dory2-4b-loops-3060-3090-2026-12.md`, lock commit `63c094a3`, file sha256 `5c88e4ab87436b281b9b3012e692350cec8398935277b61099ccf5bff5f79491`.
No failures and no void cells. Results belong to llama.cpp fork commit `c7a20095`, an unmerged branch (PR #32766).

| File | What |
|---|---|
| `<rig>/speed.jsonl` | every speed and VRAM cell, 3 runs each |
| `<rig>/scored.jsonl` | one row per scored reply. `greedy` rows are the repetition check: they weren't graded, so ignore their `ok` field |
| `<rig>/replies-everyday.jsonl` | full replies to our own 20 tasks |
| `tamanna/coding.jsonl` | 72 OpenCode runs |
| `<rig>/recheck.jsonl` | the 11 capped pilot replies, run again |
| `<rig>/pilot.jsonl`, `chain.log` | timing pilot, progress log |

**Left out:** math reply text and server logs, because they can repeat the AIME problems (CC BY-NC-SA). They stay on the rigs in `~/dory2-2026-12/run/`.

## Scores

| Rig | Model | Math: correct / wrong / ran out of room (30) | Everyday (20) | Coding (12) |
|---|---|---:|---:|---:|
| tamanna | Dory, 1 loop | 20 / 3 / 7 | 15 | 7 |
| tamanna | Dory, 2 loops | 23 / 4 / 3 | 19 | 11 |
| tamanna | Dory, 4 loops | 25 / 3 / 2 | 18 | 11 |
| tamanna | Qwen3.5 4B | 16 / 0 / 14 | 17 | 10 |
| tamanna | Qwen3.5 9B | 17 / 0 / 13 | 16 | 9 |
| tamanna | Qwen3.6 35B-A3B | 27 / 0 / 3 | 20 | 10 |
| rushuna | Dory, 2 loops | 26 / 0 / 4 | 15 | not run |

Where more than 3 math replies hit the 48,000-token cap, the maker's published score isn't directly comparable.

**Clear differences under the lock's rule** (6 or more items and McNemar p < 0.05), all on math: Dory at 4 loops over Qwen3.5 9B (25 to 17, p = 0.021) and
over Qwen3.5 4B (25 to 16, p = 0.004); Dory at 2 loops over Qwen3.5 4B (23 to 16, p = 0.039). Dory at 2 loops against the 9B is 23 to 17, p = 0.070: no clear
difference. No pair of loop counts differs clearly on any set.

## Predictions

| # | Result | Measured |
|---|---|---|
| P1 | hit | 0.69 / 0.53 / 0.43 on rushuna, 0.68 / 0.51 / 0.41 on tamanna |
| P2 | **miss** | 87.4 tok/s, predicted 60 |
| P3 | hit | 1.86× |
| P4 | hit | 2.8 / 2.9 / 3.1 / 3.2 GiB |
| P5 | hit | 3.4 / 3.8 / 4.2 / 4.6 GiB |
| P6 | hit | 1.125 GiB saved |
| P7 | hit | Qwen3.5 4B is 43% faster (87.1 against 60.7 tok/s) |
| P8 | hit | 0 of 30 stuck, both files (8,000-token replies) |
| P9 | hit | 0 of 50 stuck |
| P10 | hit | 20 / 23 / 25, each within 4 |
| P11 | hit | +3 problems |
| P12 | hit | gap of 2 |
| P13 | hit | fork within 1.5% of v1.2.0 |
| P14 | hit on rushuna (15), **miss** on tamanna (19, predicted 14 ±4) | the lock didn't name the rig |
| P15 | hit on rushuna (2 of 5), **miss** on tamanna (4 of 5, predicted 0 to 3) | same |
| P16 | **miss** | 11 of 12, predicted 6 ±4 |
| P17 | hit | 26 against 23 |

## Claims

- **C1 holds** within ±4 at all three loop counts. The 1-loop arm had 7 capped replies.
- **C2 holds** by the lock's rule (+3 problems from 1 to 2 loops, +2 from 2 to 4), but neither step is a clear difference.
- **C3 is reported, not scored**, because the 1-loop arm had more than 3 capped replies: tokens fell 27% from 1 loop to 2 and 44% from 1 to 4. The cap shortens the 1-loop total.
- **C5 and C6 hold:** 2.5× KV memory at 4 loops, and the 1-loop size with last-loop caching.
- C4 and C7 are reported, not scored, as the lock says.

## Pilot replies

All 11 hit the cap again. The detector flagged none, and a reading of each reply's ending found it still working, often going over the same ground.

## Setup section check, 2026-12-26 (rushuna)

The article's three command blocks, extracted from the draft and run byte for byte in a new, empty folder. Not part of the
pre-registered runs.

- **First try failed.** With CUDA 12.8 installed in the home folder and only its `bin` on `PATH`, `llama-server` failed to link:
  "undefined reference to `cudaStreamWaitEvent@libcudart.so.12'" and similar.
- **Second try passed** with the same blocks and `LD_LIBRARY_PATH` also pointing at CUDA's `lib64`. The article now says so. The two
  build flags it leaves out (compiler path and commit label) weren't needed.
- Fresh download of NVIDIA's BF16 file: same sha256 as the benchmarked copy. The new Q4_K_M: same sha256, `33983d7e...014ddd99`.
- Build 892 s and quantize 86 s on the i7-7700. The server loaded 53 of 53 layers on the GPU at 2 loops and used 3,864 MiB at 32K.
- One short question got a correct one-sentence answer: 246 tokens at 57.6 tok/s.
