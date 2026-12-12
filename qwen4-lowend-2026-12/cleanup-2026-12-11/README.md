# Working-copy cleanup, 2026-12-11 (Mark's OK, file deletion only)

Every canonical copy and every working copy was sha256'd first (`*-canon.txt`, `*-work.txt` here). All 17 hashes
matched `../miu-copy/SHA256SUMS.repo`, so each deleted file was an exact duplicate of a recorded hash (invariant ae).

- Canonical, kept: Rushuna `/mnt/llmdata/LLM_repo/unsloth-Qwen4-35B-A3B-GGUF/` (the three Qwen 4 files; canonical for
  downloads from 2026-12-04) and the Miu mirror `/media/minotaur/Storage_Disk_1/LLM_repo/` (the same three plus
  `from-miu/bench-models/Qwen3.6-35B-A3B-UD-Q4_K_M.gguf`, canonical for the older Qwen 3.6 file).
- Deleted: the GGUFs and the IQ1_S shard-2 symlinks in Miu `~/bench-models/qwen4-lowend-2026-12/` (4 files + 1 link,
  ~62 GiB), luvia `~/bench/qwen4-lowend/` (3 + 1 link) and uncho `~/bench/qwen4-lowend/` (3 + 1 link). No process had
  them open (lsof). The small SHA256SUMS / copy logs in those folders were left in place.
- Root disk after: Miu 194 GB free, luvia 63 GB, uncho 66 GB.
- Also deleted: the empty `scored/miu/.running` and `scored/luvia/.running` markers (untracked).
