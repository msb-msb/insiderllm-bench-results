# Qwen 4 35B UD-IQ2_XXS after Unsloth's December 28 change, on the RTX 3060

2026-12-30, Rushuna (RTX 3060 12 GB, 32 GB RAM, no screen attached). It reruns the setup published on 2026-12-29 (`../rushuna-qwen4-strata-ollama-2026-12/`, row F2),
with the same llama.cpp build, prompts, order and scoring. The published article's results haven't been changed.

| File | Bytes | sha256 starts |
|---|---:|---|
| Old, commit `3260a77d` (published) | 11,876,524,128 | `a3279790` |
| New, commit `e1bd2361` | 12,396,617,824 (4.4% bigger) | `ec9685f9` |

## Does it load?
**Not at the published setting.** Flags: `-ngl 99 -ncmoe N -b 4096 -ub 4096 -fa on --cache-ram 0`.

| Context | Old file, lowest `-ncmoe` | New file, lowest `-ncmoe` | What happens below that with the new file |
|---|---:|---:|---|
| 32K | 5 | **7** | 5: out of memory while loading. 6: loads, then runs out of memory and crashes while reading a prompt |
| 4K | 1 | **3** | 2: out of memory while loading |

At 7 and 32K it passed the fit check: no swapping, and nothing read from the hard drive on the second pass. Peak 11,767 MiB on the card.

## Speed at 32K context, drafting off (tokens a second)
| Prompt | New file, `-ncmoe 7`: read / write | Old file, `-ncmoe 5`, same day | Published 2026-12-29 |
|---|---|---|---|
| 128 | 326 / 52.0 | not rerun | 373 / 56.2 |
| 1,024 | 1,231 / 52.3 | not rerun | 1,345 / 56.0 |
| 4,096 | **1,912 / 52.5** | **1,982 / 54.8** | 1,986 / 55.8 |
| 16,384 | 1,958 / 50.9 | not rerun | 2,026 / 54.0 |

At 4,096 tokens the new file reads 3.5% slower and writes 4.3% slower than the old file did on the same day. Two more layers of experts sit in system RAM.
Each figure is the geometric mean of a prose and a code prompt (`score.py`). All ten cells settled.

## Not tested
Answer quality, or Unsloth's claim of higher accuracy and 10-20% less reasoning. The other changed files. The drafting-on setup.

`rerun.py` is the script; `out/` is the new file and `control-old/` the old one.
