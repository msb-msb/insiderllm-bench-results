# Pre-registration: does saving a chat to disk stop llama.cpp re-reading it? (LOCKED 2026-12-29)

Plan and sources: `save-long-chats-to-disk-2026-12.md`. Go from Mark, 2026-12-29. Locked before the first scored run. Record:
`docs/bench-results/save-chat-to-disk-2026-12/`. On HOLD: no article, no public copy.

**What we had already seen.** One full unscored rehearsal per machine, all 27 session types. The predictions below come from the source code and that
rehearsal, so they test whether the results repeat. They are not blind. Rehearsal data is never counted as scored.

## Set-up
- Machines: Tamanna (RTX 3090 24 GB, 62 GB RAM, NVMe) and Rushuna (RTX 3060 12 GB, 31 GB RAM, NVMe). Reported separately, speeds never compared.
- llama.cpp b13805, commit 7bbd213072979b31829186d401fdfd8bd917e655, own folder on each machine. llama-server sha256: Tamanna
  b4e471eabf478b53c38b3e4815917b276ca754bf1cea155b9c0f872fbd230993, Rushuna 9567b893b60be12850a957b3947df6dc166c6e90111702314ae11a6aafa5adbd.
- `-np 1 -ngl 99 -fit off --jinja -lv 4`, batch sizes at default (2048/512), no drafting, temperature 0, seed 1, thinking off, 96 tokens out.

| Model | Tamanna, 32,768 context | Rushuna, 17,408 context |
|---|---|---|
| Llama 3.1 8B Instruct Q4_K_M (plain attention, the control) | b3bdbf23…acdc506 | same file |
| Qwen 3.8 27B (hybrid) | UD-Q4_K_XL, bee238bb…2fb1372 | UD-IQ3_XXS, c0b7c303…74f3eee |
| Qwen 4 35B-A3B UD-Q4_K_M (hybrid, MoE), shard 1 d37d1909…9b5f433, shard 2 419b9385…8dc4b4 | `-ncmoe 4` | `-ncmoe 28` |

Full hashes: `tamanna/model-sha256.txt`, `rushuna/model-sha256.txt`. The 27B doesn't fit the 3060 at 32K, so by the plan's rule every model on Rushuna uses
the 16,000-token prompt.

- Text: *Walden* (Project Gutenberg #205, public domain), sha256 2d9a76a2…fe99f9, with two invented sentences added, each holding one code.
- **Long prompt:** 30,000 tokens on Tamanna, 16,000 on Rushuna. **Short prompt:** 500 tokens. Cut per model with its own tokenizer.
- **New question:** same text, different question. **Same prompt:** exactly the prompt already read, token for token.

## Conditions
- **N** nothing saved: restart, ask. (The plan's first read is skipped: nothing of it survives a restart.)
- **S** slot file: read, save by API, SIGTERM, restart, restore by API, ask the new question. Then restore again and ask the same prompt.
- **D** `--cache-disk` at defaults: read, SIGTERM, restart, ask the new question. Then a separate restart on a hard-linked copy of the saved folder, same prompt.
- **Dlow** as D with `--cache-disk-min-tokens 64`. Short prompt only: the default never saves prompts under 1,024 tokens.
- **W** warm: read, ask the new question, ask it again. Never stopped.

Per machine: 3 models x (4 long + 5 short) x 3 repeats = **81 sessions**, order rotated by the harness. About 17 to 21 minutes per repeat.

## Cold-drive fallback (no sudo)
Long prompts only, between stop and restart: `sync`; read other files totalling more than RAM (83.6 GB on Tamanna, 36.7 GB on Rushuna); then
`posix_fadvise(DONTNEED)` on the saved files and the model. The last step is an addition to the plan's fallback: it needs no admin rights and clears what
the big read leaves behind. Two checks per session:
1. `mincore`: bytes of the saved file still in RAM just before the restore.
2. The server's `/proc/PID/io` read_bytes during the restore (S) or the request (D).

**From the SSD** = under 1% of the file in RAM and at least 99% of its size read from disk, in every run. Otherwise the time is reported as "file may have
been in RAM". On Qwen 4 the server also reads model pages during a request, so for D check 1 carries the weight. Short-prompt and same-prompt cells aren't
cooled: they are token counts only, with no time claims.

## What counts as reused
- `cache_n` from the server's timings on the request being scored. Never `n_restored`, never the time.
- **New question:** `cache_n` / tokens the two prompts share (`shared` in the prompts file). **Same prompt:** `cache_n` / all tokens of the prompt.
- **WORKS** = at least 90% in all three runs. **FAILS** = under 5% in any run. Otherwise **PARTIAL**, with the numbers.
- **Answers match** = the new-question text is identical to a W text of the same cell. N is shown beside it and isn't a damage test: it uses different batches.
- **Right** = the answer contains the planted code.

## Predictions and tolerances
1. **Long, new question:** S, D and W all WORK on all three models. Llama at least 99%. Both Qwens lose the last ~479 shared tokens (98.4% on Tamanna, 97.0% on
   Rushuna), within 10 tokens of W.
2. **Short, new question, Qwen:** FAILS under S, D, Dlow **and W**: at most 20 tokens reused. Reason, from the source: these models can only go back to a
   checkpoint, and those sit 516 and 4 tokens before the end of the prompt. If W fails too, it isn't a fault of saving to disk.
3. **Short, new question, Llama:** S, Dlow and W WORK (at least 99%). D reuses 0, because the prompt is under the 1,024-token minimum.
4. **Same prompt:** WORKS everywhere, at least 99%, except D on the short prompt, which reuses 0.
5. **Time to first word, long, new question, median as a share of N's median:** S at most 25% with the restore call counted, D at most 40%.
6. **File size,** within 2%: Tamanna 3,942 / 2,441 / 1,036 MB (Llama / 27B / Qwen 4), Rushuna 2,108 / 1,525 / 677 MB.
7. **Answers:** S and D match W on every long prompt.

A prediction fails if any one run on either machine is outside it. (Prediction 5 uses medians.)

## Pairs compared
Time to first word: S against N and D against N, for 3 models = **6 pairs per machine, 12 in all**. With 3 runs a side no exact test can reach 5% even for one
pair, so there are no significance claims and nothing to Holm-correct. "Faster" is said only where every run beats every N run; the median and range are
always shown. S and D are printed side by side but not ranked. Models are not compared.

## Timeouts
Server start 900 s, each request 1,800 s, save or restore call 900 s, stop 900 s. The slowest rehearsal request on the 3060 took 49 s to its first word.

## Stop rule
Stop the machine's session and report what is complete if any of these happens:
- the same session faults twice, or 4 faults in total
- free disk falls under 36 GB before a session (the 30G floor plus room for one save)
- another program is using the GPU (over 300 MiB before a start)
- 06:00 PT on 2026-12-30.

A server or harness fault is rerun once and logged. **A failed reuse is a result and is never rerun.** No early stop for good or bad results, no changes to
settings, prompts or scoring after the first scored run.

## Unscored, separate
Ollama 0.40.26 on Rushuna, own folder, port and model folder: does `LLAMA_ARG_CACHE_DISK` give any reuse after a restart? Reported as one observation.

## Hashes
```
dcb6158b1d1063ea971986292086af93904691de314514af44a5af262eddea59  harness/analyze.py
3372c5c11a40d0bb9f3383941f5c1cb30af49a2995a367c84f8d57140c792621  harness/harness.py
f927ce70a5151e70d868771dfab23b53cefecf5fbd0a11853c3b8b5a96c8a633  harness/rushuna.json
dc60ac93906a06cede109627900348827fefb70d1eacc12eb6c703743dfc0ea1  harness/tamanna.json
1327a25d73e9a2a76c66f6e4e96497e8d9fe07f2d186b2954cf1dcec01f4e70c  rushuna/prompts/llama31-8b.json
6e429252090c429281d12b81e8503409151aa015072e04983422a80c7d091e74  rushuna/prompts/qwen38-27b.json
2d3c66aefe1e3f303d74ebbf0c4e48e73a9101d2325ca680358efbf8684c52d1  rushuna/prompts/qwen4-35b.json
9897574079124793f401d27bf76e0cb7e2a8daa6ada411b9decf970b0a5b04c3  tamanna/prompts/llama31-8b.json
a12a10bcac32bc1e9dc51ff885bd6cc209f7ba378b01ab02e95d727ae2072fa1  tamanna/prompts/qwen38-27b.json
0dce53b33ce0100fd94e21ef62ddcedba15ad06653c09dd449242571a5479beb  tamanna/prompts/qwen4-35b.json
2d9a76a2e3e8195c69430516ebd33c4d0757a53ad432ff6186b7b794e6fe99f9  walden-pg205.txt
```
