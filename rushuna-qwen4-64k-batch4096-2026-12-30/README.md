# Qwen 4 35B at 64K with a 4096 batch on the RTX 3060 (2026-12-30)

**Result: it fits with `-ncmoe 28`, reads 3.4 times as fast as the default batch, and writes about 2% slower.** Plan committed before the run (`PLAN.md`, commit `7453f4dd`).

| Prompt tokens | Read, default batch, `-ncmoe 27` | Read, 4096 batch, `-ncmoe 28` | Write, default | Write, 4096 |
|---:|---:|---:|---:|---:|
| 4,096 (4 runs each) | 384.8 | 1,300.8 | 32.49 | 31.94 |
| 16,384 (4 runs each) | 380.2 | 1,305.0 | 31.96 | 31.42 |
| 64,680 (2 runs each) | 371.5 | 1,255.3 | 30.30 | 29.74 |

Medians, tok/s. Order A, B, B, A, a new server each block. The ranges don't overlap at any prompt size for reading.

- **Fit:** 27 failed to start. 28 loaded, read 64,680 tokens, and peaked at 11,879 MiB of 12,288 on a card with no screen. Swap didn't grow.
- **Tool call:** valid.
- **Predictions:** all three hit (N of 28 to 30, at least 2.5 times the reading speed, no more than 8% slower writing).
- **Not shown:** the two setups differ in both batch size and `-ncmoe`, so the small writing loss can't be put down to one of them. One card. No coding agent was run on it.
