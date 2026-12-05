#!/usr/bin/env python3
"""Score the Qwen4-35B-A3B 3090/3060 run against the locked bands (lock 09b413cd + A1 6cc1482e + A2 dbf2a900).

Reads tamanna/run/results.jsonl and rushuna/run/results.jsonl next to this file. Prints the scored table, then the
reported-only items and the per-rep residency of every warm rep. No band lives anywhere but the lock; they are copied here
verbatim and the lock wins on any mismatch.
"""
import json, os, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE_MIB = 11_520_258_048 / 2**20  # per_layer_token_embd.weight, A2


def load(rig):
    return [json.loads(l) for l in open(os.path.join(HERE, rig, "run", "results.jsonl"))]


T, R = load("tamanna"), load("rushuna")


def reps(rows, arm):
    """Scored llama-bench invocations of an arm (warm/cold, not warm-up, not search, not probe)."""
    return [d for d in rows if d.get("arm") == arm and "rows" in d and d.get("cache") in ("warm", "cold")
            and not d["tag"].endswith("-warmup") and "probe" not in d["tag"]]


def metric(d, test, depth):
    for r in d["rows"]:
        if r["test"] == test and r["depth"] == depth:
            return r["avg_ts"]
    raise KeyError((d["tag"], test, depth))


def mean_mm(xs):
    return st.mean(xs), min(xs), max(xs)


def ratio(rows, num, den, test, depth):
    a = [metric(d, test, depth) for d in reps(rows, num)]
    b = [metric(d, test, depth) for d in reps(rows, den)]
    assert len(a) == 3 and len(b) == 3, (num, den, len(a), len(b))
    ma, mb = st.mean(a), st.mean(b)
    return ma / mb, ma, mb, a, b


def vram(rows, arm):
    v = [d["vram_peak_mib"] for d in reps(rows, arm)]
    assert len(v) == 3, (arm, v)
    return mean_mm(v)


def band(x, lo, hi):
    return "HIT" if lo <= x <= hi else "MISS"


out = []

# P1: T-Q4-ram at -ngl 99 completes d=8192 with VRAM peak in [22800, 24300]
p1fit = [d for d in T if d.get("event") == "p1_fit"][0]["ncmoe_needed"]
q4r = reps(T, "T-Q4-ram")
ok_rc = all(d["rc"] == 0 and any(r["depth"] == 8192 for r in d["rows"]) for d in q4r)
vq4, vq4lo, vq4hi = vram(T, "T-Q4-ram")
out.append(("P1", f"ncmoe needed {p1fit}; rc 0 at d=8192 on all 3: {ok_rc}; VRAM peak {vq4:,.0f} MiB ({vq4lo:,}..{vq4hi:,})",
            "[22,800, 24,300] MiB + completes", "HIT" if ok_rc and p1fit == 0 and 22800 <= vq4 <= 24300 else "MISS"))

# P2: forced Q4 all-GPU fails with an allocation error
att = [d for d in T if d.get("tag") == "T-Q4-gpu-attempt"][0]
tail = (att.get("stderr_tail") or "").strip().splitlines()
alloc = [l for l in tail if "alloc" in l.lower() or "cudaMalloc" in l]
out.append(("P2", f"rc {att['rc']}, oom={att.get('oom')}: {alloc[0].strip()[:110] if alloc else tail[-1][:110]}",
            "rc != 0 with allocation error", "HIT" if att["rc"] != 0 and alloc else "MISS"))

# P3: T-IQ1-ram / T-IQ1-gpu tg128 d=0 in [0.95, 1.02]
r3, a, b, *_ = ratio(T, "T-IQ1-ram", "T-IQ1-gpu", "tg", 0)
out.append(("P3", f"T-IQ1-ram {a:.2f} / T-IQ1-gpu {b:.2f} tok/s = {r3:.2f}x", "[0.95, 1.02]", band(r3, .95, 1.02)))

# P3b under both readings (A2)
vg, vglo, vghi = vram(T, "T-IQ1-gpu")
vr, vrlo, vrhi = vram(T, "T-IQ1-ram")
cond1, cond2 = vg - vr, vq4 - 9000
rR = "HIT" if cond1 >= 10000 and vr <= cond2 else "MISS"
cost = vr - (vg - TABLE_MIB)
rC = "HIT" if cost <= 256 else "MISS"
p3b = rR if rR == rC else "AMBIGUOUS (lock defect)"
out.append(("P3b-R", f"gpu {vg:,.0f} ({vglo:,}..{vghi:,}) - ram {vr:,.0f} ({vrlo:,}..{vrhi:,}) = {cond1:,.0f}; "
            f"ram {vr:,.0f} <= Q4-ram {vq4:,.0f} - 9,000 = {cond2:,.0f}", ">= 10,000 and <=", rR))
out.append(("P3b-C", f"ram {vr:,.0f} - (gpu {vg:,.0f} - table {TABLE_MIB:,.1f}) = {cost:,.1f} MiB", "<= 256 MiB", rC))
out.append(("P3b", "R and C " + ("agree" if rR == rC else "disagree"), "A2", p3b))

# P3c: T-IQ1-lazy / T-IQ1-ram tg d=0 in [0.90, 1.02]
r, a, b, *_ = ratio(T, "T-IQ1-lazy", "T-IQ1-ram", "tg", 0)
out.append(("P3c", f"T-IQ1-lazy {a:.2f} / T-IQ1-ram {b:.2f} = {r:.3f}", "[0.90, 1.02]", band(r, .90, 1.02)))

# P4, P5
r, a, b, *_ = ratio(T, "T-Q4-ram", "T-C36", "tg", 0)
out.append(("P4", f"T-Q4-ram {a:.2f} / T-C36 {b:.2f} tg128 = {r:.3f}", "[0.70, 0.95]", band(r, .70, .95)))
r, a, b, *_ = ratio(T, "T-Q4-ram", "T-C36", "pp", 0)
out.append(("P5", f"T-Q4-ram {a:.0f} / T-C36 {b:.0f} pp512 = {r:.3f}", "[0.60, 1.00]", band(r, .60, 1.00)))

# P6: md/off decode, mean of 3 measured, each prompt in [1.10, 1.45]
meas = [d for d in T if d.get("role") == "measured"]
k = [d for d in T if d.get("event") == "mtp_k"][0]["ncmoe"]
p6 = []
for p in ("short", "long"):
    md = [d["tg_tps"] for d in meas if d["mode"] == "md" and d["prompt"] == p]
    off = [d["tg_tps"] for d in meas if d["mode"] == "off" and d["prompt"] == p]
    assert len(md) == len(off) == 3
    p6.append((p, st.mean(md) / st.mean(off), st.mean(md), st.mean(off)))
out.append(("P6", f"k={k}; " + "; ".join(f"{p} md {m:.1f} / off {o:.1f} = {x:.3f}" for p, x, m, o in p6), "[1.10, 1.45] both",
            "HIT" if all(1.10 <= x <= 1.45 for _, x, _, _ in p6) else "MISS"))

# P7: fit point in [27, 33]
fit = [d for d in R if d.get("event") == "p7_fit"][0]["ncmoe"]
srch = sorted(((int(d["tag"].rsplit("ncmoe", 1)[1]), d["rc"]) for d in R if d.get("arm") == "R-Q4-fit-search"), reverse=True)
out.append(("P7", f"fit -ncmoe {fit} (search rc: {', '.join(f'{n}:{c}' for n, c in srch)})", "[27, 33]", band(fit, 27, 33)))

# P8
r, a, b, *_ = ratio(R, "R-Q4-c40-lazyNV", "R-C36-c40", "tg", 0)
out.append(("P8", f"R-Q4-c40-lazyNV {a:.2f} / R-C36-c40 {b:.2f} = {r:.3f}", "[0.75, 1.00]", band(r, .75, 1.00)))

# P10
c40 = [d for d in R if d.get("arm") == "R-Q4-c40-ram" and not d["tag"].endswith("-warmup")]
assert len(c40) == 1
d = c40[0]
hit10 = d["rc"] != 0 or d["swap_out_mib"] > 256 or d["sys_memavailable_min_mib"] < 1024
out.append(("P10", f"rc {d['rc']}, swap out {d['swap_out_mib']} MiB, MemAvailable min {d['sys_memavailable_min_mib']:,} MiB",
            ">256 MiB swap or fail or <1 GiB", "HIT" if hit10 else "MISS"))

print("| # | measured | band | outcome |\n|---|---|---|---|")
for row in out:
    print("| " + " | ".join(str(x) for x in row) + " |")

# ---- reported, not scored
print("\nP6b (reported): md/builtin decode per prompt, mean of 3 (min..max of per-round ratios)")
for p in ("short", "long"):
    md = [d["tg_tps"] for d in meas if d["mode"] == "md" and d["prompt"] == p]
    bi = [d["tg_tps"] for d in meas if d["mode"] == "builtin" and d["prompt"] == p]
    acc = [(d["draft_n_accepted"], d["draft_n"]) for d in meas if d["mode"] in ("md", "builtin") and d["prompt"] == p]
    print(f"  {p}: md {st.mean(md):.1f} / builtin {st.mean(bi):.1f} = {st.mean(md)/st.mean(bi):.3f}; "
          f"acceptance {sum(a for a,_ in acc)}/{sum(n for _,n in acc)} = {sum(a for a,_ in acc)/sum(n for _,n in acc):.2f}")

print("\nP9 (reported): table location, tg128 d=0")
r, a, b, *_ = ratio(R, "R-Q4-c40-lazyHDD", "R-Q4-c40-lazyNV", "tg", 0)
print(f"  Rushuna warm: lazyHDD {a:.2f} / lazyNV {b:.2f} = {r:.3f}")
for num, den in (("R-Q4-c40-lazyHDD-cold", "R-Q4-c40-lazyNV-cold"), ("T-Q4-lazy-cold", "T-Q4-lazy"), ("T-IQ1-lazy-cold", "T-IQ1-lazy")):
    rows = R if num.startswith("R") else T
    a = [metric(d, "tg", 0) for d in reps(rows, num)]
    b = [metric(d, "tg", 0) for d in reps(rows, den)]
    print(f"  {num} {st.mean(a):.2f} ({min(a):.2f}..{max(a):.2f}) / {den} {st.mean(b):.2f} = {st.mean(a)/st.mean(b):.3f}")

print("\nRushuna server (2,343-token prompt): rep 1 cold-start, reps 2-3 warm")
for arm in ("srv-R-Q4-fit", "srv-R-C36-c24"):
    s = sorted((d for d in R if d.get("arm") == arm and "decode_tps" in d), key=lambda d: d["rep"])
    print(f"  {arm}: " + "; ".join(f"rep{d['rep']} ({d['cache']}) prefill {d['prefill_tps']:.0f} decode {d['decode_tps']:.2f}" for d in s))

print("\nAll Tamanna arms, mean of 3 (tg128 / pp512 at d=0,4096,8192; VRAM peak)")
for arm in ["T-C36", "T-Q4-ram", "T-Q4-lazy", "T-Q4-cmoe", "T-IQ1-gpu", "T-IQ1-ram", "T-IQ1-lazy"]:
    rr = reps(T, arm)
    tg = [st.mean(metric(d, "tg", dp) for d in rr) for dp in (0, 4096, 8192)]
    pp = [st.mean(metric(d, "pp", dp) for d in rr) for dp in (0, 4096, 8192)]
    print(f"  {arm:11s} tg {'/'.join(f'{x:.1f}' for x in tg)}  pp {'/'.join(f'{x:.0f}' for x in pp)}  VRAM {vram(T, arm)[0]:,.0f}")

print("\nWarm reps: resident fraction of each file just before the scored invocation")
for rig, rows in (("tamanna", T), ("rushuna", R)):
    for d in rows:
        if d.get("cache") == "warm" and "rows" in d and not d["tag"].endswith("-warmup"):
            res = ", ".join(f"{k.split('@')[0].replace('Qwen4-35B-A3B-UD-','').replace('.gguf','')} {v:.3f}"
                            for k, v in d["resident_before"].items())
            lazy = "lazy" in d["arm"] or "fit" in d["arm"]  # lazy arms read the table on demand: its fraction stays ~0 by design
            held = [v for k, v in d["resident_before"].items() if not (lazy and "00002-of-00002" in k)]
            flag = "  <-- below 0.999" if held and min(held) < 0.999 else ""
            print(f"  {d['tag']:24s} tg@d0 {metric(d, 'tg', 0):7.2f}  {res}{flag}")
