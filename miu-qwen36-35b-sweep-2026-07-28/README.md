# Qwen 3.6 35B-A3B UD-Q4_K_M on Miu's RTX 3090, `-ncmoe` sweep, 2026-07-28

The original logs, copied into the repo on 2026-12-28 from `~/miu-headless-results/` on Miu. Until then the figures were
in `benchmarks.json` and on the site with only a file name as their source. Nothing was edited.

- `raw.log`: the headless sweep, 09:41 to 09:52 PT. llama.cpp b10088 (`67b9b0e`), `llama-bench -p 512 -n 128 -d 0,4096,8192 -r 5`.
  Fully on the card (`-ncmoe 0`): 157.66 tok/s empty, 156.25 at 4K, 153.24 at 8K, peak 21,652 MiB.
- `display-attached-raw.log`: the first pass, with a desktop session running.
- `miu-headless-bench.sh`: the script.

Repeated on the same card since: 158.18 / 157.18 / 153.47 (`../miu-ornith-abba-2026-08-28/`).
