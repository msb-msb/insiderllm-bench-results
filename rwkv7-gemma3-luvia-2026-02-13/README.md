# RWKV-7 2.9B vs Gemma 3 4B, ten-turn chat on luvia (2026-02-13)

Assembled 2026-12-27 from luvia's own logs. The run happened on 2026-02-13; nobody saved a record then.

**Machine:** luvia, a ThinkCentre M710q (i7-6700T), 7.6 GiB of RAM seen by Ollama that day, CPU only. **Ollama** 0.16.1, default 4,096-token context.

| File | What |
|---|---|
| `ollama-journal.txt` | the Ollama service's log, 18:00 to 20:30 UTC that day |
| `kernel-journal.txt` | every kernel line logged between 19:00 and 20:00 UTC (two, neither about memory) |
| `bench_turns.py` | the script, from luvia's home folder, file date 2026-02-13 |

## What the log shows

- **RWKV-7 2.9B Q8_0**, 19:19 to 19:36: ten chat requests, all HTTP 200. The longest took 2m27s.
- **gemma3:4b**, 19:36 to 19:55: five chat requests with HTTP 200 (2m21s, 2m38s, 4m01s, 2m39s, 2m54s), then a sixth that ended in **HTTP 500 after 5m0s**.
- The script calls Ollama with `timeout=300`. Five minutes is exactly that limit, so the script hung up. The answer was most likely still being written.
- **No out-of-memory kill** in the kernel log. The Ollama service kept the same process id (1792) throughout.
- Gemma's KV cache: 254 MiB, allocated at load for the full 4,096 tokens. Total model memory: 4.0 GiB.

## What isn't here

- **The tokens-per-second figures the articles quote** (4.7 for RWKV-7; 5.7 falling to 5.2 for Gemma). The script printed them to the terminal and no copy was kept. The request times above can't confirm them, because the log has no token counts.
- Any evidence for "swapping to disk". Nothing in these logs shows it either way.

One run each. A rerun with a longer time limit is queued in `open-threads.md`.
