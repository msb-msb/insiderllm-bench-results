#!/usr/bin/env python3
"""Score sub-3b-speed-2026-12 cells against lock 37725671 (G8). Run from the record dir.

Uses, per rig x model x quant x prompt, the last `cell` event whose void list is empty (G6: one re-run allowed).
A cell with no clean attempt is listed as unscored. Prints markdown tables.
"""
import glob, json, os, statistics, sys

BYTES = {  # G4 table
    ("M1", "Q4_K_M"): 579615840, ("M1", "Q8_0"): 835325024,
    ("M2", "Q4_K_M"): 1396198496, ("M2", "Q8_0"): 2080140384,
    ("M3", "Q4_K_M"): 1099627808, ("M3", "Q8_0"): 1846238496,
    ("M4", "Q4_K_M"): 3462680032, ("M4", "Q8_0"): 4967497184,
    ("M5", "Q4_K_M"): 1915305792, ("M5", "Q8_0"): 3275575104,
    ("M6", "Q4_K_M"): 2146498528, ("M6", "Q8_0"): 3651680224,
    ("M7", "Q4_K_M"): 2172615648, ("M7", "Q8_0"): 3619691488,
    ("M8", "Q4_K_M"): 2019377696, ("M8", "Q8_0"): 3421899296,
}
PARAMS_B = {"M1": 0.77, "M2": 1.94, "M5": 3.08, "M7": 3.40, "M8": 3.21}  # G8-B scored dense set
MODELS = [f"M{i}" for i in range(1, 9)]

G8A = {  # (uncho lo, hi), (luvia lo, hi)
    "M1": ((21.0, 25.6), (33.8, 41.3)), "M2": ((9.5, 11.7), (15.8, 19.3)), "M3": ((9.9, 16.5), (16.7, 27.8)),
    "M4": ((5.3, 9.8), (8.8, 16.3)), "M5": ((6.5, 8.7), (10.8, 14.6)), "M6": ((5.8, 7.8), (9.7, 13.1)),
    "M7": ((5.7, 7.7), (9.5, 12.9)), "M8": ((6.1, 8.3), (10.3, 13.9)),
}
G8C = {"M1": (210, 390), "M2": (143, 238), "M3": (172, 319), "M4": (84, 156),
       "M5": (100, 150), "M6": (100, 150), "M7": (100, 150), "M8": (100, 150)}


def load(rig):
    cells, unscored, prompt_n = {}, [], {}
    for f in sorted(glob.glob(f"{rig}/{rig}_M*_*.jsonl")):
        amend, tried, tried_before = None, set(), set()
        for line in open(f):
            r = json.loads(line)
            if r["event"] == "amendment":
                amend = r["id"]
                tried_before = set(tried)
                continue
            if r["event"] == "cell":
                tried.add((r["model"], r["quant"], r.get("prompt")))
            k = (r["model"], r["quant"], r.get("prompt"))
            if r["event"] == "cell" and not r["void"]:
                r["amendment"] = amend if k in tried_before else None
                cells[k] = r
                unscored[:] = [u for u in unscored if u != k]
            elif r["event"] == "cell_unscored":
                unscored.append(k)
            elif r["event"] == "scored":
                prompt_n[k] = r.get("prompt_n")
    return cells, unscored, prompt_n


def inside(v, band):
    return "holds" if band[0] <= v <= band[1] else ("FAILS low" if v < band[0] else "FAILS high")


def rushuna():
    c, un, _ = load("rushuna")
    print("### G8-C Rushuna RTX 3060\n")
    print("| Model | Q4 P-S gen | band | verdict | Q4 P-L TTFT s | ≤1.0 s | Q8 P-S gen | Q8/Q4 | pred (bytes) ±15% | verdict | VRAM peak MiB Q4 / Q8 | ≤ file+1 GiB |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for m in MODELS:
        q4 = c.get((m, "Q4_K_M", "P-S")); q8 = c.get((m, "Q8_0", "P-S")); l4 = c.get((m, "Q4_K_M", "P-L"))
        if not (q4 and q8 and l4):
            print(f"| {m} | missing |"); continue
        g4, g8 = q4["gen_median"], q8["gen_median"]
        ratio = g8 / g4; pred = BYTES[(m, "Q4_K_M")] / BYTES[(m, "Q8_0")]
        rb = (pred * 0.85, pred * 1.15)
        vram_ok = []
        vr = []
        for q in ("Q4_K_M", "Q8_0"):
            peak = max(c[(m, q, p)]["pid_vram_peak_MiB"] for p in ("P-S", "P-L"))
            vr.append(peak)
            vram_ok.append(peak <= BYTES[(m, q)] / 2**20 + 1024)
        print(f"| {m} | {g4:.1f} | {G8C[m][0]}-{G8C[m][1]} | {inside(g4, G8C[m])} | {l4['ttft_median_s']:.2f} | "
              f"{'holds' if l4['ttft_median_s'] <= 1.0 else 'FAILS'} | {g8:.1f} | {ratio:.3f} | {pred:.3f} ({rb[0]:.3f}-{rb[1]:.3f}) | "
              f"{inside(ratio, rb)} | {vr[0]} / {vr[1]} | {'holds' if all(vram_ok) else 'FAILS'} |")
    pcie = {tuple(r["pcie_min"]) for r in c.values() if r.get("pcie_min")}
    print(f"\nPCIe min across scored cells: {sorted(pcie)}. Unscored cells: {un or 'none'}.")
    reruns = sorted({k for k, r in c.items() if r["attempt"] == 2})
    print(f"Cells scored on the allowed re-run: {reruns or 'none'}.\n")


def cpu(rig, idx):
    c, un, pn = load(rig)
    if not c:
        return
    print(f"### G8-A / G8-B / G8-G {rig} (CPU)\n")
    print("| Model | Q4 P-S gen | band | verdict | P-L prompt_n | P-L TTFT s | G8-B pred (±30%) | verdict | VmHWM GB end | RssAnon / RssFile GB | HWM drift warm→end |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for m in MODELS:
        s = c.get((m, "Q4_K_M", "P-S")); l = c.get((m, "Q4_K_M", "P-L"))
        if not s:
            print(f"| {m} | pending |"); continue
        band = G8A[m][idx]
        tag = " (A1)" if s.get("amendment") else ""
        row = f"| {m}{tag} | {s['gen_median']:.2f} | {band[0]}-{band[1]} | {inside(s['gen_median'], band)} |"
        if l:
            n = pn.get((m, "Q4_K_M", "P-L"))
            t = l["ttft_median_s"]
            if m in PARAMS_B and n:
                p = n * PARAMS_B[m] / 150
                b = (p * 0.7, p * 1.3)
                tv = f"{p:.1f} ({b[0]:.1f}-{b[1]:.1f}) | {inside(t, b)}"
            else:
                tv = "report only | –"
            se, sw = l["status_end"], l["status_after_warmup"]
            drift = (se["VmHWM_kB"] - sw["VmHWM_kB"]) / sw["VmHWM_kB"]
            row += (f" {n} | {t:.2f}{' (A1)' if l.get('amendment') else ''} | {tv} | {se['VmHWM_kB']/1e6:.2f} | {se['RssAnon_kB']/1e6:.2f} / {se['RssFile_kB']/1e6:.2f} |"
                    f" {drift*100:+.1f}% |")
        else:
            row += " pending |"
        print(row)
    print(f"\nUnscored cells: {un or 'none'}. Re-run scored: {sorted({k for k, r in c.items() if r['attempt'] == 2}) or 'none'}.\n")


G8D = {"M1": (91, 169), "M2": (51, 77), "M3": (57, 107), "M5": (34, 52), "M6": (34, 52), "M7": (34, 52), "M8": (34, 52)}
G8F = {m: ("fails" if m == "M4" else "loads") for m in MODELS}


def miu():
    """G8-D (1650 gen bands), G8-F (fit at -ngl 99 --fit off), C4(a), C4(b) / 1650-luvia ratio."""
    c, un, _ = load("miu")
    loads = {}
    for f in sorted(glob.glob("miu/miu_M*_Q4_K_M.jsonl")):
        for line in open(f):
            r = json.loads(line)
            if r["event"] == "load":
                ok = r["result"] == "listening"
                loads[r["model"]] = loads.get(r["model"], True) and ok  # warm-up completing = a scored P-S cell exists
    lv = load("luvia")[0] if os.path.isdir("luvia") else {}
    print("### G8-D / G8-F Miu GTX 1650 4 GB (Q4_K_M, -ngl 99 --fit off, display attached)\n")
    print("| Model | G8-F pred | loads? | verdict | P-S gen | G8-D band | verdict | P-L gen | P-L TTFT s | VRAM pid peak MiB | card peak MiB | 1650/luvia P-S |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    ratios = []
    for m in MODELS:
        s = c.get((m, "Q4_K_M", "P-S")); l = c.get((m, "Q4_K_M", "P-L"))
        got = "loads" if (loads.get(m) and s) else "fails"
        fv = "holds" if got == G8F[m] else "FAILS"
        if not s:
            print(f"| {m} | {G8F[m]} | {got} | {fv} | – |"); continue
        g = s["gen_median"]
        dv = f"{G8D[m][0]}-{G8D[m][1]} | {inside(g, G8D[m])}" if m in G8D else "none (predicted not to load) | –"
        rl = ""
        if (m, "Q4_K_M", "P-S") in lv:
            r = g / lv[(m, "Q4_K_M", "P-S")]["gen_median"]; rl = f"{r:.2f}"
            if m in ("M5", "M6", "M7", "M8"):
                ratios.append(r)
        vr = max(x["pid_vram_peak_MiB"] for x in (s, l) if x); cr = max(x["card_used_peak_MiB"] for x in (s, l) if x)
        print(f"| {m} | {G8F[m]} | {got} | {fv} | {g:.2f} | {dv} | {l['gen_median']:.2f} | {l['ttft_median_s']:.2f} | {vr} | {cr} | {rl} |")
    pcie = {tuple(r["pcie_min"]) for r in c.values() if r.get("pcie_min")}
    print(f"\nPCIe min across scored cells: {sorted(pcie)}. Unscored cells: {un or 'none'}. "
          f"Re-run scored: {sorted({k for k, r in c.items() if r['attempt'] == 2}) or 'none'}.")
    big = all(loads.get(m) and (m, "Q4_K_M", "P-S") in c for m in ("M5", "M6", "M7", "M8"))
    print(f"C4(a): every 3.0-3.9B Q4 model loads at -ngl 99 --fit off → {'holds' if big else 'FAILS'}.")
    if len(ratios) == 4:
        mr = statistics.median(ratios)
        print(f"1650/luvia gen, M5-M8: {', '.join(f'{x:.2f}' for x in ratios)}; median {mr:.2f}. "
              f"G8-D ratio [3.0, 4.5]: {inside(mr, (3.0, 4.5))}. C4(b) [2.0, 3.0]: {inside(mr, (2.0, 3.0))}.\n")


def cross():
    """G8-A-Q8, G8-A-ratio, G8-B luvia/uncho TTFT ratio, C1, C2, C3b (needs luvia and uncho)."""
    lv, _, _ = load("luvia"); un, _, _ = load("uncho")
    print("### G8-A-Q8 / G8-A-ratio / G8-B ratio / C2 (luvia vs uncho)\n")
    print("| Model | luvia Q8/Q4 gen | pred (bytes) ±10% | verdict | luvia/uncho gen | [1.50, 1.75] | luvia/uncho P-L TTFT | [0.85, 1.05] | C2 cut 1−uncho/luvia |")
    print("|---|---|---|---|---|---|---|---|---|")
    cuts = []
    for m in MODELS:
        q4, q8 = lv[(m, "Q4_K_M", "P-S")], lv[(m, "Q8_0", "P-S")]
        u4 = un[(m, "Q4_K_M", "P-S")]
        r = q8["gen_median"] / q4["gen_median"]; pred = BYTES[(m, "Q4_K_M")] / BYTES[(m, "Q8_0")]
        rb = (pred * 0.9, pred * 1.1)
        g = q4["gen_median"] / u4["gen_median"]
        t = lv[(m, "Q4_K_M", "P-L")]["ttft_median_s"] / un[(m, "Q4_K_M", "P-L")]["ttft_median_s"]
        cut = 1 - u4["gen_median"] / q4["gen_median"]; cuts.append(cut)
        print(f"| {m} | {r:.3f} | {pred:.3f} ({rb[0]:.3f}-{rb[1]:.3f}) | {inside(r, rb)} | {g:.3f} | {inside(g, (1.50, 1.75))} | "
              f"{t:.3f} | {inside(t, (0.85, 1.05))} | {cut*100:.1f}% |")
    mc = statistics.median(cuts)
    print(f"\nC2: median cut {mc*100:.1f}% (range {min(cuts)*100:.1f}-{max(cuts)*100:.1f}%) vs [50%, 70%]: {inside(mc, (0.50, 0.70))}.")
    m1 = lv[("M1", "Q4_K_M", "P-S")]["gen_median"]
    big = {m: lv[(m, "Q4_K_M", "P-S")]["gen_median"] for m in ("M5", "M6", "M7", "M8")}
    c1 = inside(m1, (30, 60)) == "holds" and all(12 <= v <= 25 for v in big.values())
    print(f"C1: M1 {m1:.2f} in 30-60 ({inside(m1, (30, 60))}); M5-M8 " +
          ", ".join(f"{k} {v:.2f} ({inside(v, (12, 25))})" for k, v in big.items()) + f" vs 12-25 → {'holds' if c1 else 'FAILS'}.")
    h = {r: c[("M2", "Q4_K_M", "P-L")]["status_end"]["VmHWM_kB"] / 1e6 for r, c in (("luvia", lv), ("uncho", un))}
    ok = all(1.6 <= v <= 2.4 for v in h.values())
    print(f"C3b: M2 VmHWM luvia {h['luvia']:.2f} GB, uncho {h['uncho']:.2f} GB vs 1.6-2.4 → {'holds' if ok else 'FAILS'} on both CPU rigs.\n")


if __name__ == "__main__":
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    if os.path.isdir("rushuna"):
        rushuna()
    for rig, idx in (("uncho", 0), ("luvia", 1)):
        if os.path.isdir(rig):
            cpu(rig, idx)
    if os.path.isdir("luvia") and os.path.isdir("uncho"):
        cross()
    if os.path.isdir("miu"):
        miu()
