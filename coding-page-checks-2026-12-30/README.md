# Checks for the coding models page (2026-12-30)

- **OpenCode 2.7.0** (Tamanna, `tamanna_check.py`, `tamanna_check.log`): the page's server command and config, unchanged. T1, T3 and T4 passed, once each. 2.5.1 installed with `@opencode/cli@2.5.1` and passed T1.
- **Room for autocomplete on the 3090** (same script): the agent model at 64K and Qwen2.5-Coder 1.5B Q8 at 8K, both loaded, a 64,680-token prompt before and after, and one completed line. MiB with both loaded:
  Qwen3.8-27B UD-Q4_K_XL 23,079. Ornith 1.5 35B 23,927. Qwen 4 with `-ncmoe 5` 24,043; 0 to 4 failed. Qwen3.6-35B-A3B failed. The card has 24,576 and no screen. Speeds weren't measured.
- **Bonsai 2.5 27B Q2_0 on the 3060** (`bonsai_3060.py`, `bonsai_3060.log`): near-full prompt, then VRAM. 64K 11,595 MiB, 48K 10,555, 32K 9,515. A valid tool call at each.
- **The page's 12 GB Qwen 4 command on the 3060** (`page12.py`, `page12.txt`): 28 gave a valid tool call at 11,855 MiB. 29 to 31 used 11,387, 10,923 and 10,459 MiB at 64K, writing at 30.1 to 30.5 tok/s (one run each).
  Ignore this script's reading speeds: its prompt is one sentence repeated.
- **SWE-rebench:** `swe-rebench-2026-12-30.md`.
