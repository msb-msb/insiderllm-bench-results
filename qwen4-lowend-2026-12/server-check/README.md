# Article commands, real run (2026-12-10, unscored)

llama-server at `1579b025` (CPU build in `build-server/`, separate from the scored llama-bench build), with the draft's flags
(`-c 4096 -np 1 --no-repack`, plus `--port 18099`). One chat request each, first request after start, page cache not controlled, swap on.

| Rig | Model | Prompt tok/s | Decode tok/s | RssAnon |
|---|---|---|---|---|
| luvia (16 GB) | Qwen 3.6 UD-Q4_K_M | 4.93 (20 tokens) | 6.05 (200 tokens) | 240 MiB |
| uncho (8 GB) | Qwen 4 UD-IQ1_S | 5.45 (32 tokens) | 4.65 (100 tokens) | 254 MiB |

Swap in use after: 246 MiB on luvia, 312 MiB on uncho. The GTX 1650 command has not been run in llama-server yet.

## GTX 1650 (Miu): not run; OOM attempt recorded (amended 2026-12-11)

One attempt on 2026-12-10 with Mark's desktop as it was (1,206 MiB of VRAM already in use): llama-server failed to
create the context (`miu-oom-1206mib.log`). No rerun: Miu is Mark's workspace, and nothing that needs him to close
apps or restart runs there (Mark, 2026-12-11; invariant in open-threads.md). The article shows the exact llama-bench
command from the scored Miu run (`M-Q4-c40-lazy`, 17.42 tok/s, `scored/miu/results.jsonl`) instead, labelled as such,
with a note that llama-server takes the same placement flags.
