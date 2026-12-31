# Nemotron Cascade 3 and Muse Glimmer 1.5 in our agent test: the rule, written before any scored run (2026-12-30)

Question: how do these two December 18 models do in the six coding jobs of `tamanna-coding-agents-2026-12-16`? Approved by Mark, 2026-12-30.

## The two files
| | Nemotron-Labs Cascade 3 30B-A3B | Muse Glimmer 1.5 30B |
|---|---|---|
| File | bartowski Q4_K_S, revision `c7f1d2f6` | Unsloth UD-Q4_K_XL, revision `3fd47b68` |
| Bytes | 22,447,528,192 | 15,686,273,120 |
| sha256 | `93c917fa84ee2c02ff9bb04fc10d708ee3d9d97668df8f9db5769f85e5152a04` | `638bff03d01a73b9a6efb869f8044e629f42664e947d1fc41956cdc192d584fa` |
| Licence | OpenMDW 1.1 (model card) | Apache 2.0 (model card) |

Cascade's Q4_K_M is 24.7 GB, too big to sit wholly on a 24 GB card, so it gets Q4_K_S. The other builds were Q4_K_M or UD-Q4_K_XL where they fit.

## Settings
- Same as December: Tamanna, RTX 3090 at 420 W, llama.cpp b13012 (4066b9d40), OpenCode 2.5.1, the same six jobs, hidden tests and grader, two runs each, 900 s limit.
- Server: `-c 65536 -np 1 -ngl 99 -fa on --jinja --metrics`, all of the model on the card.
- Sampling is each model card's own. A value the card doesn't give takes llama.cpp's default, marked * (amendment A2's rule).

| | temp | top_p | top_k | min_p | presence | repeat |
|---|---:|---:|---:|---:|---:|---:|
| Cascade 3 | 1.0 | 0.95 | 0 (off; the card says -1) | 0.05* | 0* | 1.0* |
| Muse Glimmer 1.5 | 1.0 | 0.95 | 64 | 0.05* | 0* | 1.0* |

- Reasoning stays at each model's default: on for Cascade 3, `xhigh` for Muse Glimmer 1.5.
- Order: Cascade run 1, Muse run 1, Muse run 2, Cascade run 2.

## Before scoring: does it run properly?
An unscored check, for each model: it loads at 64K with every layer on the card, answers a plain question readably, and makes a valid tool call and then uses the tool's result.
If one fails on b13012, we may try one newer llama.cpp build, for that model only, before any scored run, and we say so. If it still fails, it's left out and we say why.

## What counts
- A pass is all hidden tests passing. A timeout is a fail. A harness or server fault is rerun and logged. No retries of a scored failure, and no setting changes after the first scored run.
- Every failure gets read by hand, to make sure it's the model's and not the grader's.
- **No ranking claim.** Two runs of six jobs can only show large gaps. The times are from single small jobs.
- **When our picks would change:** the "24 GB card, agent running all day" pick changes only if a model passes 12 of 12 with a lower average time than Ornith 1.5 35B's 36 s.
  The default 24 GB pick can't change from this test alone, because Qwen 4 was also tested in five other agents. Anything else is reported to Mark as a lead.

Prediction: both pass at least 10 of 12.
