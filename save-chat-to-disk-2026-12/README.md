# Does saving a chat to disk stop llama.cpp re-reading it? (2026-12-29)

Article: https://insiderllm.com/guides/stop-ai-rereading-document/. Locked rules: `candidates/save-long-chats-to-disk-prereg-2026-12.md`. Full tables: `tamanna/scored/tables.md`,
`rushuna/scored/tables.md`. 81 of 81 sessions on each machine, no faults, no reruns, every stop clean. Harness and scoring hashes match the lock.

## Result
1. **Long documents: both ways of saving work, on all three models, on both machines.** After a restart, a new question about a 30,000-token (Tamanna) or
   16,000-token (Rushuna) document reused 97.0% to 100% of the shared text in every run. A server that never stopped reused the same number of tokens.
2. **Short prompts (500 tokens) with a new question: both Qwens reuse almost nothing, however you save, and even with no restart.** 27B: 0 of 461. Qwen 4: 0 to 13
   of 463. Llama 3.1 8B: all 466. So saving to disk isn't the fault. These models can only go back to a checkpoint, and with a 500-token prompt there is
   none before the new question.
3. **`--cache-disk` never saves a prompt under 1,024 tokens by default.** Lowering `--cache-disk-min-tokens` to 64 fixed that for Llama, and for repeating the same
   prompt on the Qwens.
4. **The exact same prompt** was reused at 99.2% or more everywhere, except `--cache-disk` at defaults on the short prompt (0).

## Time to first word: long prompt, new question, saved file read cold from the SSD
Median (range), seconds. S = slot file, restore call included. D = `--cache-disk`. Server start isn't included and is the same for all.

| Machine | Model | Nothing saved | S | D | Never stopped |
|---|---|---:|---:|---:|---:|
| Tamanna (3090, 30,000 tokens) | Llama 3.1 8B | 8.48 (8.46..8.48) | 1.06 (1.04..1.78) | 2.63 (2.58..2.69) | 0.04 |
| | Qwen 3.8 27B | 21.46 (21.45..21.48) | 1.34 (1.33..1.34) | 2.01 (2.01..2.11) | 0.64 |
| | Qwen 4 35B-A3B | 15.06 (15.05..15.06) | 1.87 (1.86..1.87) | 2.16 (2.16..3.19) | 0.32 |
| Rushuna (3060, 16,000 tokens) | Llama 3.1 8B | 9.41 (9.41..9.44) | 2.10 (1.95..2.28) | 2.08 (2.08..2.10) | 0.06 |
| | Qwen 3.8 27B IQ3 | 27.35 (27.34..27.40) | 2.70 (2.67..2.74) | 2.64 (2.63..2.67) | 1.18 |
| | Qwen 4 35B-A3B | 48.99 (48.36..49.00) | 8.13 (7.98..8.48) | 8.21 (8.03..8.44) | 1.42 |

12 pairs compared (S and D against nothing saved, 3 models, 2 machines). In all 12, every saved run beat every unsaved run. Three runs a side can't support a
significance claim, so none is made. The two machines aren't compared: prompt length and one model file differ.

**It really came from the SSD.** In all 36 cold S and D runs, under 1% of the saved file was in RAM before the restore and the server read at least 99% of its size from
disk. Method without sudo: sync, read other files totalling more than RAM, then `posix_fadvise(DONTNEED)`.

**Correction, 2026-12-29 (evening).** The Qwen 4 figures include reading part of the model from the SSD. The part kept in system RAM is loaded when the first prompt needs it,
and every timed run started with the model file out of RAM. On Rushuna, sessions that started just after another one read the same prompt in 38.2 to 41.5 s, not 49. On Tamanna
the difference was 1 to 2.5 s. The delay is in the S and D figures too. See `batch4096/README.md`.

## Files

| | Llama 3.1 8B | Qwen 3.8 27B | Qwen 4 35B-A3B |
|---|---:|---:|---:|
| 30,000 tokens | 3,942 MB | 2,441 MB | 1,036 MB |
| 16,000 tokens | 2,108 MB | 1,525 MB | 677 MB |
| 500 tokens | 78 MB | 351 MB | 214 MB |

- Saving took 0.3 to 1.1 s by the slot call, or 1.0 to 2.5 s added at shutdown with `--cache-disk`.
- **Privacy:** folders and files came out as 775 and 664, so other users on the machine can read them. `action=erase` leaves the saved file on disk.

## Predictions: 7 of 7 held
They were written after an unscored rehearsal, so this shows the results repeat. It isn't a blind forecast.

| # | Prediction | Result |
|---|---|---|
| 1 | Long, new question works; Qwens within 10 tokens of W | Held, equal to W |
| 2 | Short, new question fails on both Qwens, W included, at most 20 tokens | Held (0 to 13) |
| 3 | Short, Llama: S, Dlow and W work; D reuses 0 | Held |
| 4 | Same prompt at least 99%, except D short | Held |
| 5 | S at most 25% of N, D at most 40% | Held (highest: S 22.3%, D 31.0%) |
| 6 | File sizes within 2% | Held |
| 7 | S and D answers match W on long prompts | Held, 36 of 36 |

Every answer in every session had the right code. The unsaved run's wording differed from W on some cells. That is batch rounding, as the lock says, not damage.

## Unscored: Ollama 0.40.26 on Rushuna
Llama 3.1 8B, 16,000 tokens, own folder and port. `LLAMA_ARG_CACHE_DISK` **does reach** the bundled server (its log shows the disk cache on), but **no prompt was written**
and a new question after a restart reused 0 of 15,966 tokens. The same as without the setting. While running, it reused all 15,966. One pass each. Log: `rushuna/ollama/`.

## Limits
One text, one follow-up question, one user, one build (b13805). Continuing the same chat, as opposed to asking a new question about the same document, wasn't tested. Neither was
switching between several saved chats. `--cache-disk` is marked experimental.
