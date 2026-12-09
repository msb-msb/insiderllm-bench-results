# Video generation in ComfyUI, RTX 3060 and RTX 3090: scored results

- **Lock:** `docs/candidates/video-gen-comfyui-3060-3090-2026-12.md`, commit `e403661e`, sha256 `984e81c3…f9ca3`
  (checked again at scoring; the file is unchanged).
- **Runs:** 2026-12-07 to 2026-12-08, `scored-tamanna-2026-12-07/` (3090) and `scored-rushuna-2026-12-07/` (3060).
  Both `STATUS` files end in `DONE`. `run_arm.py` sha256 `82f4aad2…c26f` on both rigs, as committed.
- **Scored:** 2026-12-09. Every cell's numbers are in `summary.md` (`harness/summarize.py`). Clips stay on the rigs.
- Scored times are the wall time per clip after a warm-up with the same prompt, so the prompt is normally already
  encoded. The warm-up ("cold") column in `summary.md` is the time for a first clip.

## Score

14 scored rows hit, 6 miss, 2 cells are inconclusive. A ratio names its baseline.

| Rig | Cell | Median | Band / test | Result |
|---|---|---|---|---|
| 3090 | V1 | 333.2 s | 300-600 s | hit |
| 3090 | V1-P | 781.1 s | 700-1,300 s; V-C1 (≤ 540 s) predicted to miss | hit; **V-C1 misses on a 3090** |
| 3090 | V2-Q4 | 112.2 s | 120-260 s | **miss** (faster) |
| 3090 | V2-Q8 (re-run) | 118.2 s | 0.85-1.12× V2-Q4: 1.05× | hit; V-C6 holds |
| 3090 | V2-F | 1,904.4 s | 2,000-3,400 s | **miss** (faster) |
| 3090 | V4-Q4 | 111.9 s | ±10% of V2-Q4: 1.00× | hit; V-C10 holds |
| 3090 | V4-Q8 | 119.5 s | ±10% of V2-Q8: 1.01×; completes | hit; V-C9, V-C10 hold |
| 3090 | V3-I8 | 67.0 s | 60-150 s | hit; V-C8 holds |
| 3090 | V3-Q4 | 97.2 s | 1.3-2.3× V3-I8: 1.45× | hit |
| 3090 | V5 | 499.9 s | 380-760 s | hit |
| 3060 | V1 | 943.9 s | 800-1,800 s | hit; V-C4 holds |
| 3060 | V1-Q8 | 953.4 s | 900-2,100 s | hit; V-C3 holds |
| 3060 | V1-8G | 961.2 s | completes; 0.95-1.35× V1-Q8: 1.01× | hit; V-C2 holds as written, but see note 4 |
| 3060 | V2-Q4 (re-run) | 306.9 s | 330-750 s | **miss** (faster); V-C5 holds |
| 3060 | V4-Q4 | 307.1 s | ±10% of V2-Q4: 1.00×; completes | hit; V-C9, V-C10 hold |
| 3060 | V3-Q4 (Cell A) | OOM in the warm-up | 300-750 s; completes | **miss** |
| 3060 | V3-Q4-RV (Cell B, `--reserve-vram 2`) | 281.2 s | V3-Q4's 300-750 s | **miss** (faster); completes |
| 3060 | V3-Q4-L (Cell A, V-C7) | void, then void | completes + "loaded partially" | **inconclusive** |
| 3060 | V3-Q4-L-RV (Cell B, V-C7) | void at every rung | as above | **inconclusive** |
| 3060 | V5 | 1,416.5 s | 1,000-2,300 s | hit |
| 3060 | V5-6G | 1,447.6 s | completes; 1.0-1.35× V5: 1.02× | hit; V-C11 holds |
| 3060 | Peak RAM, V3-Q4 | 19.7 GiB (Cell A), 19.9 GiB (V3-Q4-RV) | ≥ 26 GiB | **miss** |

3060/3090 time, reported only: V1 2.83×, V2-Q4 2.74×, V4-Q4 2.74×, V5 2.83×.

## V-C7 (Mark's ruling, 2026-12-09: the lock's own rules, no new rule)

- **Cell A, V3-Q4-L: VOID.** The first run and its re-run both had a scored run more than 25% from the median. The
  loader signal was confirmed ("loaded partially; … 10296.05 MB loaded, 2922.70 MB offloaded"), but the arm didn't
  complete cleanly. V-C7 is **inconclusive**: not a hit, not "overstates".
- **Cell B, V3-Q4-L-RV: void at every rung** (2, 3 and 4 GB, each with its re-run). Five of the six runs void on
  spread; rung 4's re-run passes the spread test and voids on swap-in (2,457 MiB). V-C7 is inconclusive here too.

## Deviations and defects

1. **Deviation: the lock has no rule for an all-void ladder.** D8 rule 4 covers OOMs at every rung; rule 5 covers one
   void rung and says the ladder goes on. Reported as "void at every rung". No rule was added.
2. **Harness label, fixed.** `run_scored.sh` logged "does not complete with up to 4 GB reserved (D8 rule 4)" for
   V3-Q4-L-RV, which is wrong: no rung hit an OOM. The raw `STATUS` keeps the line. The script now tells the cases
   apart; the runs used the old one (sha256 `beb90698…9169`).
3. **Harness defect, not fixed: eight scored runs show no clip in `result.json`, but the clips exist.** Each of the
   eight V3-Q4-L / V3-Q4-L-RV runs has one scored run with empty outputs. All eight files are on Rushuna's disk,
   written before the run's end was timed, 97 frames at 1536×1024 with audio, and they pass the smoke thresholds
   (`unrecorded-clips-check-2026-12-09.txt`). `run_arm.py` reads `/history` right after `execution_success`; in those
   runs `comfy.log` shows the next prompt arriving before "Prompt executed" is logged. So this is a recording race,
   not a silent no-output. The first scoring summary called them missing clips; that was wrong. Times are unaffected.
4. **V1-8G didn't stay under 8 GB.** With `--reserve-vram 4` it peaked at 11,901 MiB. V-C2 holds by the lock's
   signal (it completes), but the run says nothing about an 8 GB card. V5-6G did stay under: 3,733 MiB in the scored
   runs, 6,039 MiB including the warm-up.

## V3-Q4-L run times (observation, not a tested cause)

Scored runs fall at about 271-278 s or about 393-541 s. Every slow run logs a reload of the text encoder and the
transformer; no fast run does. All eight runs peaked at 29.7-31.1 GiB of RAM used on a 31.3 GiB machine, with
2.0-5.5 GiB of swap-in during the scored runs, so RAM pressure is the likely cause. V3-Q4-RV, with DynamicVRAM left
on, peaked at 19.9 GiB with 34 MiB of swap-in and ran within 0.5%. Any test of the cause is exploratory, after scoring.
