# Tiered router code sample: one real run against the Claude API (Miu, 2026-12-01)

**What this is:** the standing-rule run (runnable code gets one real run before ship) for the
`tiered-ai-model-strategy` rewrite. Mark approved a real API run capped at $2, using the cheapest model per code path
and low `max_tokens`. It is a functional check of the page's code, not a quality comparison of the models. n = 1 per
tier.

## Setup

| Item | Value |
|---|---|
| Machine | Miu (the desktop; API calls only need a network). Local tier: Miu's Ollama 0.30.0 service, `qwen3.5:9b` (digest `6488c96fa5fa`, Q4_K_M, 9.7B), on the GTX 1650 / CPU |
| SDKs | `anthropic` 2.16.0 (PyPI latest on 2026-12-01), `ollama` 0.6.4, Python 3.12, fresh venv |
| Code | `tiered_router.py`: the page's code as run. After the run, at Mark's request, the published page added one comment line in the local branch (`# electricity not counted here; see 'Local isn't free'`); `diff` against the page shows that line only, and the code still compiles. No behaviour change, not re-run |
| Harness | `harness.py` runs `tiered_router.py` unchanged under `runpy`, wraps `Messages.create` to log each call, refuses further calls past $1. Reads `ANTHROPIC_API_KEY` from the environment only. Mark ran it himself with the `!` prefix after permissions blocked Claude reading the key from `.env`; the key never passed through Claude's tools and appears in no file here (a grep for the API key prefix finds nothing in any file) |
| Prices | Anthropic pricing page fetched 2026-12-01 (`pricing-excerpt-2026-12-01.md`, price rows only): Haiku 5.5 $0.10 / $0.50 per MTok (prompts up to 100K tokens; $0.50 / $2.50 above), Sonnet 5.5 $2 / $10, Opus 5.5 $4 / $20, Fable 5.2 $8 / $40; Batch API 50% off |

## Result (`run1.txt`, `api-calls.json`)

| Route | Model requested = served | Effort | Input / output tokens | Stop | Cost | Request ID |
|---|---|---|---|---|---|---|
| local: "Is this valid JSON? `{"a": 1,}`" | qwen3.5:9b (Ollama) | n/a | n/a | done (`stop`) | $0 | n/a |
| simple: mutex in one sentence | `claude-haiku-5-5` | low | 22 / 69 | `end_turn` | $0.0000367 | `req_011ChcBBQW1CMjy5FEriNXsQ` |
| standard: optimistic locking | `claude-sonnet-5-5` | medium | 28 / 116 | `end_turn` | $0.001216 | `req_011ChcBBU1b9EvB8uVMe55JF` |
| critical: session tokens in localStorage | `claude-opus-5-5` | high | 33 / 125 | `end_turn` | $0.002632 | `req_011ChcBBcP8vwuLL1sYFeFTo` |
| **Total API cost** | | | | | **$0.003885** (3 calls) | |

**Run 2 (`run2.txt`, `api-calls-run2.json`), Mark's repeat, same code and harness (time of run not logged; the harness records only per-call duration):** Haiku 5.5
22 / 53 tokens ($0.000029, `req_011ChcCQ9ZZnPmguacta5R1X`), Sonnet 5.5 28 / 125 ($0.001306,
`req_011ChcCQCzS6jPvgKttDTf1Y`), Opus 5.5 33 / 130 ($0.002732, `req_011ChcCQrTgtUhigx5LCWqoy`); all `end_turn`, local
answered "no" again. Total $0.004067. **Cumulative API spend for this record: $0.007952** (cap $2). Output tokens moved
by up to 16 between runs (69 to 53 on Haiku); answers were substantively the same. The page quotes run 1.

- Every route finished on its starting tier, so the escalation branch (move up a tier when an answer is cut off or
  empty) did not fire. It is exercised only in the sense that the loop ran; no forced-failure test was done.
- The local model answered "no" to the trailing-comma JSON, which is correct.
- All three model IDs in the page's `TIERS` table resolved and were served as requested. `output_config.effort` was
  accepted at low/medium/high on Haiku 5.5, Sonnet 5.5 and Opus 5.5 respectively.
- Output token counts include any thinking (thinking is on by default on all three; not displayed). On these short
  prompts it was 69-125 tokens per answer; real tasks at higher effort produce more.

## Cost tables (`compute_tables.py`, `tables.txt`)

The page's tables come from `compute_tables.py` (no network). Assumptions, stated on the page: 1,500 input + 500
output tokens per task; a tier mix of 40% local / 40% Haiku / 15% Sonnet / 5% Opus. Local electricity uses
`tamanna-3090-powercap-2026-11` at the 350 W cap (dense Qwen3.8-27B, one request at a time, GPU board power only):
8.48 J per decoded token, 343.5 W at 1,438.7 prompt tok/s, at an assumed $0.20/kWh. That is $0.47 of electricity per
million output tokens. It is electricity only (GPU board power while decoding; hardware, idle power and the rest of
the system excluded), for one dense model and quant (Qwen3.8-27B UD-Q4_K_XL), so it is not equivalent to Haiku 5.5's
all-in $0.50 output price; the page says so.
