#!/usr/bin/env python3
"""cubie-a7a-llm-2026-12: score the pulled record against the locked G8 predictions.
Run from the record root: python3 harness/score.py  (reads cells/, writes nothing)."""
import csv, json, glob, re, statistics as st, os

C = "cells/cubie"
cells = {}
for l in open(f"{C}/cells.jsonl"):
    d = json.loads(l)
    if "tag" in d:
        cells[d["tag"]] = d  # a later _r2 line would be a re-run; none happened on cubie

def rate(tag, key):
    for t in cells[tag]["tests"]:
        if (t["n_prompt"], t["n_gen"], t["n_depth"]) == key:
            return t["avg_ts"]
    return None

PP512, PP4K, D512, D4K = (512, 0, 0), (4096, 0, 0), (0, 128, 512), (0, 128, 4096)
M = ["M1", "M2", "M3", "M4"]
out = []
def v(ok): return "HOLDS" if ok else "MISS"

def capstats(tag):
    r = [x for x in csv.DictReader(open(f"{C}/{tag}.csv")) if x["t"]]
    res = {}
    for p, hw in (("policy0", 1794000), ("policy6", 2002000)):
        caps = [int(x[f"maxfreq_{p}"]) for x in r]
        busy = [int(x[f"maxfreq_{p}"]) for x in r if int(x[f"freq_{p}"]) > 416000]
        res[p] = dict(pct_capped=round(100 * sum(c < hw for c in caps) / len(caps), 1),
                      median_cap_MHz=st.median(caps) // 1000, lowest_MHz=min(caps) // 1000,
                      median_cap_while_busy_MHz=(st.median(busy) // 1000) if busy else None)
    return res

print("== G8-A decode T2-big d512")
A = {"M1": (10.8, 16.2), "M2": (4.8, 8.0), "M3": (2.1, 3.9), "M4": (3.5, 6.5), "M1Q8": (8.1, 12.1)}
for m, (lo, hi) in A.items():
    x = rate(f"T2-big_{m}_decode", D512); print(f"  {m} {x:.2f} band {lo}-{hi} {v(lo <= x <= hi)}")

print("== G8-B d4096/d512 T2-big, [0.70,1.00]")
for m in M:
    a, b = rate(f"T2-big_{m}_decode", D512), rate(f"T2-big_{m}_decode", D4K)
    print(f"  {m} {b:.2f}/{a:.2f} = {b/a:.3f} {v(0.70 <= b/a <= 1.00)}")

print("== G8-C pp512 T2-big, and pp4096/pp512 [0.55,0.95]")
Cb = {"M1": (26, 54), "M2": (11, 23), "M3": (4.8, 11.2), "M4": (22, 50)}
for m, (lo, hi) in Cb.items():
    a, b = rate(f"T2-big_{m}_prefill", PP512), rate(f"T2-big_{m}_prefill", PP4K)
    print(f"  {m} pp512 {a:.2f} band {lo}-{hi} {v(lo <= a <= hi)} | ratio {b/a:.3f} {v(0.55 <= b/a <= 0.95)}")

print("== G8-D thread ratios, median across M1-M4")
for kind, key, arm, lo, hi in (("decode", D512, "T8-all", .85, 1.40), ("decode", D512, "T6-little", .55, 1.10),
                               ("prefill", PP512, "T8-all", 1.40, 2.60), ("prefill", PP512, "T6-little", .60, 1.30)):
    rs = [rate(f"{arm}_{m}_{kind}", key) / rate(f"T2-big_{m}_{kind}", key) for m in M]
    med = st.median(rs)
    print(f"  {kind} {arm}/T2-big per model {[round(x,3) for x in rs]} median {med:.3f} band [{lo},{hi}] {v(lo <= med <= hi)}")

print("== G8-E E4B Q4_K_M fit test (default settings decides the prediction)")
for s in ("default", "lmnone", "repack0"):
    for k in ("prefill", "decode"):
        d = cells[f"FIT-{s}_T2-big_M5_{k}"]
        print(f"  {s:8s} {k:7s} tests={[(t['n_prompt'],t['n_depth'],round(t['avg_ts'],2)) for t in d['tests']]} "
              f"void={d['void']} pswpin={d['pswpin']} pgmajfault={d['pgmajfault']} mmc_MB={d['blk_MB_read']} "
              f"VmHWM_MB={d['peak_VmHWM_kB']//1024} anon_MB={d['peak_RssAnon_kB']//1024} file_MB={d['peak_RssFile_kB']//1024}")
x = rate("FIT-default_T2-big_M5_decode", D512)
dd = cells["FIT-default_T2-big_M5_decode"]
print(f"  prediction: d512 completes {x is not None}, paging rises {dd['pgmajfault']>0 and dd['blk_MB_read']>0}, "
      f"rate {x:.2f} < 1.6 {x < 1.6} -> {v(x is not None and x < 1.6 and dd['pgmajfault']>0)}")

print("== G8-F Vulkan")
for l in open(f"{C}/vulkan/events.txt"):
    if "rc=" in l: print("  ", l.strip())

print("== G8-G sustained (M2 T8-all)")
reps = [json.loads(l) for l in open(f"{C}/sustained/reps.jsonl")]
ts = [r["avg_ts"] for r in reps]; t0 = reps[0]["t_start"]
first = [r["avg_ts"] for r in reps if r["t_start"] - t0 < 60]
last_t = reps[-1]["t_start"]
last = [r["avg_ts"] for r in reps if last_t - r["t_start"] < 60]
s = [x for x in csv.DictReader(open(f"{C}/sustained/sustained.csv")) if x["t"]]
cd = {k: round(100 * sum(int(x[k]) > 0 for x in s) / len(s), 1) for k in s[0] if k.startswith("cd_")}
pk = {z: max(int(x[z]) for x in s) / 1000 for z in ("cpul_thermal_zone", "cpub_thermal_zone", "skin_zone")}
drop = st.mean(last) / st.mean(first) - 1
print(f"  reps {len(reps)} span {(last_t - t0)/60:.1f} min (+ last rep), rates min {min(ts):.2f} max {max(ts):.2f}")
print(f"  first-minute mean {st.mean(first):.3f} (n={len(first)}), last-minute mean {st.mean(last):.3f} (n={len(last)}), change {drop*100:+.1f}%")
print(f"  peaks {pk}; cooling devices % samples >0: {cd}")
cs = {}
for p, hw in (("policy0", 1794000), ("policy6", 2002000)):
    caps = [int(x[f"maxfreq_{p}"]) for x in s]
    cs[p] = (round(100 * sum(c < hw for c in caps) / len(caps), 1), st.median(caps) // 1000, min(caps) // 1000)
print(f"  caps (pct capped, median MHz, lowest MHz): {cs}")
# when each zone levelled off: first sample within 1 C of the run's last-2-min mean
for z in ("cpul_thermal_zone", "cpub_thermal_zone", "skin_zone"):
    tail = [int(x[z]) for x in s if float(x["t"]) > float(s[-1]["t"]) - 120]
    plateau = st.mean(tail)
    tlev = next(float(x["t"]) for x in s if int(x[z]) >= plateau - 1000) - float(s[0]["t"])
    print(f"  {z}: plateau {plateau/1000:.1f} C, reached within 1 C at {tlev:.0f} s")
conds = [all(cd.get(k, 0) == 0 for k in cd if "cpufreq" in k or "idle" in k), pk["cpub_thermal_zone"] < 60 and pk["cpul_thermal_zone"] < 60,
         pk["skin_zone"] < 48, abs(drop) <= 0.05]
print(f"  conditions [cooling devices 0, cpu <60, skin <48, last within 5%]: {conds} -> {v(all(conds))}")

print("== G8-H cold load")
for f in sorted(glob.glob(f"{C}/coldload/*.dd.txt")):
    n = os.path.basename(f)[:-7]
    m = re.match(r"(\d+) bytes.* copied, ([\d.]+) s, ([\d.]+) MB/s", open(f).read())
    by, mbs = int(m[1]), float(m[3])
    load = float(open(f"{C}/coldload/{n}.load.txt").readline().split()[1])
    pred = by / (mbs * 1e6) + 2
    print(f"  {n}: dd {mbs} MB/s {v(40 <= mbs <= 95)} | load {load:.1f} s vs predicted {pred:.1f} (band {pred*.75:.1f}-{pred*1.25:.1f}) "
          f"{v(pred*.75 <= load <= pred*1.25)} ratio {load/pred:.2f}")

print("== G8-J luvia")
L = {}
for l in open("cells/luvia/cells.jsonl"):
    d = json.loads(l)
    if "tag" in d: L[d["tag"]] = d  # later lines (an _r2 re-run) replace earlier
def lr(name, key):
    tag = f"luvia-T8_{name}_decode"
    if f"{tag}_r2" in L: tag += "_r2"  # the single allowed re-run replaces a spread-void cell
    for t in L[tag]["tests"]:
        if (t["n_prompt"], t["n_gen"], t["n_depth"]) == key: return t["avg_ts"], tag
ref = {"Qwen_Qwen3.5-0.8B-Q4_K_M": ("M1", 35.87), "Qwen_Qwen3.5-2B-Q4_K_M": ("M2", 17.12),
       "google_gemma-4-E2B-it-Q4_K_M": ("M4", 13.24), "Qwen_Qwen3.5-0.8B-Q8_0": ("M1Q8", 26.94)}
ratios = []
for n, (m, r0) in ref.items():
    x, tag = lr(n, D512)
    print(f"  luvia {m} {x:.2f} vs {r0} ({(x/r0-1)*100:+.1f}%) {v(abs(x/r0-1) <= .10)}  [{tag}]")
    if m != "M1Q8":
        c = rate(f"T2-big_{m}_decode", D512); ratios.append(c / x); print(f"     cubie/luvia {c:.2f}/{x:.2f} = {c/x:.3f}")
print(f"  cubie/luvia median {st.median(ratios):.3f} band [0.30,0.50] {v(.30 <= st.median(ratios) <= .50)}")

print("== Throttle per cell (reported, L0-5): A76 policy6 / A55 policy0")
for tag in cells:
    if os.path.exists(f"{C}/{tag}.csv"):
        c = capstats(tag)
        print(f"  {tag:32s} p6 {c['policy6']} | p0 {c['policy0']} | 60C flag {cells[tag].get('passive_trip_60C')}")
