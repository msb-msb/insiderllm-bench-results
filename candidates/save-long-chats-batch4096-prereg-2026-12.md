# Follow-up plan: does saving to disk still help with the big batch? (LOCKED 2026-12-29, evening)

Asked for by Mark. Follows `save-long-chats-to-disk-prereg-2026-12.md`. On HOLD: no public copy yet.

**Why.** The 49.0 s wait for Qwen 4 on Rushuna used llama.cpp's default batch (`-b 2048 -ub 512`, from its log), `-ncmoe 28` and 17,408 context. Our Qwen 4
article reads prompts over three times as fast with `-b 4096 -ub 4096`. So the fair question is what saving adds on top of that.

**Seen before locking:** the original results, the server's source, and one start with the 500-token prompt to check it loads (no long-prompt timing).

**Set-up.** Rushuna (RTX 3060 12 GB), same llama.cpp b13805 build, model files, prompts, cooling and request as the original.
Server: `-c 32768 -np 1 --jinja -ngl 99 -ncmoe 27 -b 4096 -ub 4096 -fa on`. Three runs each, order rotated, a new question after a restart:
- **a** `--cache-ram` at its default (8,192 MiB), nothing saved. **b** a plus `--cache-disk`. **c** a plus `--slot-save-path`.
- **d** one run of b with `--cache-ram 0`, at the default log level, to see what a user would see.

RAM, swap and the server's own memory are sampled twice a second. Wait = time to first word, plus the restore call for c. Server start isn't included.

**Predictions**
1. a waits 12 to 19 s, median.
2. b and c reuse exactly 11,900 of the 15,964 shared tokens (75%), not 15,484 (97%). From the source: the usable checkpoint sits 4 + ubatch tokens before the end of the
   prompt, so 4,100 back instead of 516.
3. b and c wait 7 to 13 s, median, and every b and c run beats every a run.
4. The saved file is within 5% of the original 677 MB.
5. System-wide swap in use grows by less than 256 MiB in every run, and nothing runs out of memory.
6. d saves no file, reuses 0 tokens, and prints "--cache-disk needs the prompt cache, it is ignored".
7. Every answer has the right code.

**Pairs compared:** b against a, c against a = 2. Three runs a side can't support a significance claim, so none will be made. "Faster" only if every run beats every run.
If `-ncmoe 27` runs out of memory in a scored run, that is reported, and the arm is repeated at 28.
**Stop rule:** same session fails twice, 3 faults in all, under 36 GB free, or the card in use by something else. A slow or failed reuse is a result and isn't rerun.

`followup.py` sha256: `53ad35c5d39a97124e24bbb6acdc1b8405c415ccc7b2d39263eea1abb4d0830c`

---

## A1. Added 2026-12-29, 19:35, after seeing the results above (written before the added runs)

**What was seen.** a waited 20.1 to 20.3 s, not the 12 to 13 s the Qwen 4 article's speeds imply. The log shows why: with `-ncmoe`, part of the model stays in
system RAM, and after our cold start llama.cpp reads it from the SSD during the first prompt. The first sessions, which started with the model file recently used, read the
same prompt in 12.1 to 13.3 s. The original test has the same delay: 48.4 to 49.0 s cold, 38.2 to 41.5 s when the file had just been used.

**Added runs.** a, b and c again, three each, but the server restarts straight away. Only the saved file is pushed out of RAM. Everything else is unchanged.

**Predictions:** a 12 to 14 s; b and c 3 to 6 s, restore included; both reuse 11,904 tokens; every b and c run beats every a run. Still 2 pairs, and no significance claim.
Results are reported beside the cold ones, not in place of them. `followup_warm.py` sha256: `032d2c860ead07f8a7b2ae9fd748ebbc0ec9365a062efbcb7eeeecdd52418898`
