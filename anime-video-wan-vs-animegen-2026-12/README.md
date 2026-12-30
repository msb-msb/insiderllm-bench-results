# Wan 2.2 A14B vs AnimeGen-I2V on six anime stills (2026-12-30)

For the planned article "Best Local Anime Video Models". `PLAN.md` was committed before any still or clip was made (`a7fc9102`).
**Result: no clear winner.** Mark kept Wan 2.2 in 4 of 6 pairs and AnimeGen in 2, no ties. By the plan's rule that's too close to call.

## Duplicate check (358 articles, 2026-12-30)
No page compares anime video models.
- `local-ai-video-rtx-3060-vs-3090` has the times for both models and says "I didn't compare how the clips look". The new page answers that and links back for speed.
- `local-ai-video-generation` has an "Anime-style video" section: the still-to-clip steps, what fits, and licences. That's the overlap to watch. The new page
  should own "which model", and that section should shrink to a pointer.

## Speed, reused from 2026-12-07 (not rerun)
| 5 s clip, 832x480, 4 steps | RTX 3090, Q8 | RTX 3090, Q4 | RTX 3060, Q4 |
|---|---|---|---|
| Wan 2.2 A14B | 118.2 s | 112.2 s | 306.9 s |
| AnimeGen-I2V | 119.5 s | 111.9 s | 307.1 s |

Source: `../video-gen-comfyui-2026-12/summary.md`.

## Licences (each file's own page, 2026-12-30)
| Files | Licence | Note |
|---|---|---|
| Wan 2.2 I2V A14B (Wan-AI); QuantStack GGUF | Apache 2.0 | Wan's card claims no rights over what you make |
| AnimeGen-I2V (AIdeaLab); NullpoLab GGUF | Apache 2.0 | Tagged for commercial use. The card also lists uses that "must not" happen: deepfakes, impersonation, sexual content with minors or minor-looking characters |
| lightx2v 4-step LoRA | Apache 2.0 | |
| Z-Image-Turbo (made the stills) | Apache 2.0 | |

## Anime LoRAs for Wan 2.2
None earned a place in the test. Searched Hugging Face and Civitai's public listings.
- **[Anime Style \[WAN 2.2 I2V\]](https://civitai.com/models/2222779)** is the one worth a mention: 14,608 downloads, v2.0 of 2025-12-19, works with the 4-step setup. Its page says
  "non-commercial use only", and that it was trained on anime series and "No training data was licensed or purchased".
- [Live 2D wallpaper style](https://civitai.com/models/1958461) (4,420 downloads) allows selling images, but it makes gentle idle loops, not scenes.
- [Retro 90's Anime](https://civitai.com/models/1671285) (10,348) is for text-to-video, not for animating a still, and is named after a real series.
- Most of the rest copy a named show, director or character. Leave them out.

## Files
`PLAN.md`, `harness/` (scenes, still maker, clip runner, blinding, page), `stills/` (1664x960), `inputs/` (832x480, what both models got), `rejected/` (two stills remade
before any clip). Clips and the sealed key are on Tamanna in `~/anime-ab-2026-12/`.

## Run, 2026-12-30
Twelve clips, no errors, no re-rolls, 81 frames each. Render times 121-148 s including loading (not new speed results). The `/history` fix was needed: all twelve
runs would have come back with no recorded output on a single read. Clip-by-clip data (`run1/result.json`) stays on Tamanna until the picks are in, because it names the models.

**Sealed key, sha256:** `a5f55e0da3e3f5f1b2f384306d3c43e8ba310e9ba2a0cc2f5b699db706619a3a` (file `KEY-do-not-open.json`, salted).
The page is `compare/index.html` (18.7 MB, not in git); rebuild it with `harness/make_page.py` from the blind clips.

## Result
Picks were committed (`789c785c`) before the key was opened; the key matches its recorded hash. Now in the repo: `picks.json`, `key.json`, `run1/`.

| Still | Pick | Model | Movement, Wan | Movement, AnimeGen |
|---|---|---|---:|---:|
| 1-keeper | A | Wan 2.2 | 0.72 | 0.44 |
| 2-cook | B | Wan 2.2 | 1.44 | 0.44 |
| 3-courier | A | Wan 2.2 | 8.72 | 2.45 |
| 4-platform | A | AnimeGen | 1.06 | 0.27 |
| 5-gardener | A | Wan 2.2 | 1.05 | 0.75 |
| 6-train | B | AnimeGen | 7.14 | 3.19 |

**4 to 2 for Wan 2.2: "No clear winner" under PLAN.md.** Luck alone gives a split at least this uneven 69% of the time. What it does say: AnimeGen's extra
anime training didn't show a clear advantage here. One person, six clips, one seed each.

Movement is the average brightness change from one frame to the next (0-255), measured on the blind copies. It includes camera moves and flicker. The kept clip was
the one with more movement in 4 of 6. It doesn't decide anything.

## Install steps on the page, run for real
2026-12-30 on Tamanna, in a new folder, following the draft's steps. The install took 21 s with the packages already cached; a first download takes longer.
ComfyUI 0.47.0, Python 3.13.16, PyTorch 2.14.1+cu130. One AnimeGen Q8 clip came out in 128.3 s including loading: 832x480, 81 frames, 5.06 s.
The logs are on Tamanna in `~/anime-ab-2026-12/` (`page-install.log`, `page-clip.log`).

## The clips on the page
The 12 clips on the page are the ones ComfyUI saved, copied without re-encoding: every decoded frame matches the original, and only the metadata is gone (ComfyUI stores the
whole workflow in it). ComfyUI saves H.264 at CRF 18, so that's the only compression in them. They run from 0.26 to 2.28 MB. A larger re-encode couldn't add anything back.
Every entry in the glitch table was looked for again in these files, frame by frame, and is there. One detail changed: the fake lettering in the AnimeGen train clip lasts from about frame 16
to frame 62, about three seconds, not one and a half.

## The workflows, opened in ComfyUI's page
2026-12-30 on Tamanna, ComfyUI 0.47.0, browser page (comfyui-frontend-package) 1.59.15, Chromium. The four public files in `../video-gen-comfyui-2026-12/harness/workflows/`
(V2 = Wan 2.2, V4 = AnimeGen) each opened through File > Open with 17 boxes, 22 links and every setting kept. In each one: "choose file to upload" for a new still, a new prompt, Run.

| File | Result | Time, loading included |
|---|---|---|
| V4-Q8 (AnimeGen) | 81 frames, 832x480 | 134 s |
| V2-Q8 (Wan 2.2) | 81 frames, 832x480 | 141 s |
| V4-Q4 (AnimeGen) | 81 frames, 832x480 | 133 s |
| V2-Q4 (Wan 2.2) | 81 frames, 832x480 | 125 s |

These are not speed results.

- The old test photo gives Load Image a red outline until a new still is picked. A model or LoRA file with a different name does the same to its loader box.
- After each run ComfyUI sets a new random seed, so a second Run gives a different clip. The first run uses the file's seed, 0.
- On the very first visit a Templates window covers the page.
