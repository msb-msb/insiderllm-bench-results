# Plan: Wan 2.2 A14B vs AnimeGen-I2V on six anime stills

**Written 2026-12-30, before any still or clip was made.** Changes after the first run go under "Deviations" with the reason.

## Question
You have an anime picture and want it to move. Is AnimeGen-I2V (Wan 2.2 with extra anime training) better than plain Wan 2.2?

## What is compared
One thing differs between the two sides: the pair of model files.

| Same on both sides | Value |
|---|---|
| Machine | Tamanna, RTX 3090 24 GB |
| File size | Q8_0 GGUF, the largest we timed on this card. Wan files from QuantStack, AnimeGen files from NullpoLab |
| Speed-up LoRA | lightx2v 4-step (Seko V1), strength 1.0 |
| Settings | 832x480, 81 frames at 16 fps, 4 steps split 2 + 2, CFG 1, Euler / simple, shift 3 |
| Input | The same still, prompt and seed per pair |

The settings are the ones on AnimeGen's own model card, and the ones we used for both models on 2026-12-07. **They favour AnimeGen
if anyone:** ComfyUI's Wan 2.2 template uses shift 5. The prefix "Japanese anime style" is from AnimeGen's card too; both models get it.

## Stills
Six scenes in `harness/scenes.json`: a face, hands and steam, a walk, two people, a person with an animal, and a train with no people.
All original, all adults with their age in the prompt, fully dressed.
- Made with Z-Image-Turbo (Apache 2.0) on Rushuna. It isn't from either side's makers and isn't an anime model.
- 1664x960, scaled down to 832x480. One fixed seed per scene.
- I look at every still before any clip exists. One with a clear fault (broken hands, text, wrong age, wrong number of people) is remade with
  the next seed, and the swap is written down. After the first clip, no still changes.

## Clips
One clip per model per still, 12 in all. **No re-rolls.** A bad clip counts. A clip is remade only if the run crashed or the file is broken.

## How a winner is decided
Mark watches six pairs, side by side, A and B in random order for each pair, and picks for each: **A, B, or no real difference.** The one
question is "which clip would you keep?"

There is one comparison (one pair of models), so nothing needs correcting for multiple tests. Ties are dropped, then:

| Picks | What we may say |
|---|---|
| 6 to 0 | "Won every pair." The chance of that by luck is 3% (two-sided sign test) |
| 5 to 1, or 5 to 0 with one tie | "Mark preferred it in 5 of 6." Suggests a difference, doesn't prove one (22% and 6%) |
| Anything closer | "No clear winner." The article says to pick on speed, licence or habit |

Whatever the result, it's one person's taste on six clips, and the article has to say so.

## What does not decide it
- **Speed.** Already measured on 2026-12-07: 118.2 s for Wan and 119.5 s for AnimeGen at Q8 on this card (Q4: 112.2 and 111.9 s). Those times are
  reused. Times from this run are logged but aren't new results.
- **How much a clip moves**, from the average change between frames. Logged to help explain the picks, never to overrule them.

## Keeping it blind
- A script assigns A and B with the system's random source and writes the key to a file on Tamanna. It isn't printed and isn't in the repo.
- The repo gets a hash of the key, so it can't be changed later without showing.
- ComfyUI stores the model name inside each video. The page's copies are re-encoded with that removed, both sides at the same settings.
- I check clips for broken files by numbers and by contact sheets named A and B, not by model.
- The key is opened after Mark's six picks are in.

## Not tested
- LoRAs. The only general anime LoRA for Wan 2.2 image-to-video with real use is "Anime Style" on Civitai (model 2222779). Its uploader doesn't
  tick "sell generated images", so it isn't a fair swap for two Apache 2.0 models. It gets a mention.
- The slow 40-step setting, 720p, text-to-video, and the 3060.

## Deviations
All made 2026-12-30 after looking at the first six stills and **before any clip existed**.
1. **Scene 1 (keeper) and scene 3 (courier) were remade**, seeds 3001 to 3101 and 3003 to 3103. Both people looked younger than the
   prompt said, and the courier's street had sign-like writing. The rule was "next seed", but the wording caused it, so the prompts changed too:
   older ages, older faces, no signs.
2. **Scene 6 (train): the motion prompt now says "right to left".** The engine in the still points left, so "left to right" would have asked
   both models to run it backwards.
