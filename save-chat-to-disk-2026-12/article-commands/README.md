# Checks of the article's commands (Rushuna, 2026-12-29, unscored)

**HOLD: not public.** One pass each, Llama 3.1 8B Q4_K_M, about 9,650 tokens of *Walden*. These check that the printed commands work. They are not speed results.

| Check | Result |
|---|---|
| `--cache-disk`, stop with Ctrl+C (SIGINT), restart, new question (b13805) | 9,640 reused, 15 read |
| `--slot-save-path`, save, stop, restart, restore, new question (b13805) | 9,640 reused, 15 read |
| `--cache-disk-max-size 20480` (b13805) | Limit shown in the log. This pass repeated a question: 9,654 reused, 1 read |
| Official release b13808 (Vulkan build), `--cache-disk`, new question | 9,640 reused, 15 read. Browser page loads. Cache files are 0600 |
| Document before the question, restart, new question (b13805) | 9,646 reused |
| Question before the document, restart, new question (b13805) | **0 reused** |

- The first attempt failed: since b11521 the server's default port is 9931, not 8080. The article sets `--port 8080`.
- Two sessions about one document left two files of about 1.27 GB each.
- The b13808 browser page's own code puts text files, and pastes over 3,000 characters, before the question. It puts PDFs sent as text after it.
  Read from the code, not clicked through in a browser.
- Test folders were moved to Rushuna's hard drive, `/mnt/llmdata/save-chat-article-checks-2026-12-29/`, to keep 30 GB free on the main drive.
