# Runnable-code check: LiteLLM install pin, 2026-12-18

Pages: `model-routing-local-ai-guide`, `ai-tool-sprawl-consolidation-guide` (security note for the 2026-12-18
proxy advisories; install pinned to `litellm[proxy]>=1.114.1`).

Run on Rushuna (Ubuntu 24.04, Python 3.12.3), 2026-12-18 08:12-08:20 PT, in a throwaway venv under /tmp, removed after.
Tamanna was tried first: its Python 3.14 lacks the venv module (no sudo), so nothing was installed there.

- `pip install 'litellm[proxy]>=1.114.1'` installed **1.114.1** (PyPI upload 2026-12-18 05:01 UTC; 1.108.33, 1.112.9
  and 1.113.7 also on PyPI).
- `litellm --config c.yaml` (one Ollama model) **refused to start**: `UnsafeMasterKeyError: no master key is set`.
  The printed fix: set `LITELLM_MASTER_KEY` (or `general_settings.master_key`); a local-only override exists
  (`LITELLM_DANGEROUSLY_PERMIT_WEAK_OR_UNSET_MASTER_KEY=true`). Both pages' start commands were updated to set a key.
- With `LITELLM_MASTER_KEY="sk-$(openssl rand -hex 32)"`: liveliness 200 after 8 s; `/v1/models` 401 without the
  key, lists the model with it; a chat request was routed to Ollama, which answered 404 because the page's example
  model (qwen2.5:3b) isn't pulled on Rushuna. Routing worked; the model's answer was not tested.
- Cleanup: the proxy was stopped and the temp dir removed (checked: port 4011 free, no /tmp/litellm-pin.*).
  The stop used `pkill -f` on a pattern that also matched the ssh command, which ended that session early; the
  check and cleanup were redone by hand.
