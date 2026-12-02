"""Runs tiered_router.py unchanged, logging every API call. Reads ANTHROPIC_API_KEY from the environment only; never prints it."""
import os, json, runpy, sys, time
assert os.environ.get("ANTHROPIC_API_KEY"), "ANTHROPIC_API_KEY not set in this shell"
import anthropic
from anthropic.resources.messages import Messages
LOG, CAP = [], 1.00
PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00), "claude-opus-5-5": (4.00, 20.00)}
orig = Messages.create
def logged(self, *a, **kw):
    spent = sum(x["cost_usd"] for x in LOG)
    if spent > CAP: raise SystemExit(f"spend cap hit: ${spent:.4f}")
    t = time.time(); r = orig(self, *a, **kw)
    pi, po = PRICES[kw["model"]]; u = r.usage
    LOG.append({"model_requested": kw["model"], "model_served": r.model, "effort": kw.get("output_config", {}).get("effort"),
                "max_tokens": kw["max_tokens"], "input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
                "cache_read": getattr(u, "cache_read_input_tokens", None), "stop_reason": r.stop_reason,
                "request_id": r._request_id, "seconds": round(time.time() - t, 2),
                "cost_usd": (u.input_tokens * pi + u.output_tokens * po) / 1e6})
    return r
Messages.create = logged
print("anthropic", anthropic.__version__)
try:
    runpy.run_path("tiered_router.py", run_name="__main__")
finally:
    json.dump(LOG, open("api-calls.json", "w"), indent=1)
    print("TOTAL API COST USD: %.6f over %d calls" % (sum(x["cost_usd"] for x in LOG), len(LOG)))
