"""Cost tables for the tiered-ai-model-strategy rewrite. Run: python3 compute_tables.py (no network)."""
P = {"Haiku 5.5": (0.10, 0.50), "Sonnet 5.5": (2.00, 10.00), "Opus 5.5": (4.00, 20.00), "Fable 5.2": (8.00, 40.00)}
IN, OUT = 1500, 500                       # assumed tokens per task (input, output incl. any thinking)
# Local: tamanna-3090-powercap-2026-11, 350 W cap, dense Qwen3.8-27B, batch 1: decode 8.48 J/token;
# prefill 343.5 W at 1,438.7 tok/s = 0.2388 J/token. GPU board power only. Electricity $0.20/kWh (assumption).
J_DEC, J_PRE, KWH = 8.48, 343.5 / 1438.7, 0.20
def task_cost(m):
    if m == "Local":
        return (IN * J_PRE + OUT * J_DEC) / 3.6e6 * KWH
    pi, po = P[m]; return (IN * pi + OUT * po) / 1e6
print(f"Per task ({IN} in / {OUT} out):")
for m in ["Local", *P]:
    print(f"  {m:10s} ${task_cost(m):.6f}   per 1,000 tasks ${task_cost(m)*1000:,.2f}")
MIX = {"Local": .40, "Haiku 5.5": .40, "Sonnet 5.5": .15, "Opus 5.5": .05}
mix = sum(task_cost(m) * w for m, w in MIX.items())
print(f"Tiered mix {MIX}: per 1,000 tasks ${mix*1000:,.2f}")
for base in ["Opus 5.5", "Sonnet 5.5"]:
    print(f"  vs all {base}: {100*(1 - mix/task_cost(base)):.0f}% less")
print("Monthly (30 days):")
for name, n in [("Light", 50), ("Medium", 200), ("Heavy", 500)]:
    print(f"  {name:6s} {n}/day  all Opus ${task_cost('Opus 5.5')*n*30:,.2f}  all Sonnet ${task_cost('Sonnet 5.5')*n*30:,.2f}"
          f"  all Haiku ${task_cost('Haiku 5.5')*n*30:,.2f}  tiered ${mix*n*30:,.2f}")
print(f"Local electricity only (Qwen3.8-27B UD-Q4_K_XL, RTX 3090 at 350 W, GPU board power during decode; excludes hardware, idle power, CPU/RAM/PSU) per 1M output tokens: ${1e6*J_DEC/3.6e6*KWH:.2f}. Haiku 5.5 output list price, all-in: $0.50")
