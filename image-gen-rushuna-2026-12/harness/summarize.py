"""Summarise a rig's runs (lock G6 rules) into summary.json and a markdown table. No rescoring, no judgement beyond
the lock's own rules:
  * s/image = median of the three scored runs; void if any scored run differs from the median by more than 25%.
  * Peak VRAM = max nvidia-smi memory.used between the first scored POST and the last scored execution_success.
  * PCIe gate = highest link gen/width seen during the warm-up (idle cards drop to gen 1).
  * Swap: pswpin delta over the scored runs, in MiB (4 KiB pages); a cell is void if it exceeds 64 MiB.
  * Load lines: "loaded completely/partially" (estimate-based loader, the -L twins) and "N MB Staged" (DynamicVRAM).
  * Smoke: mean pixel value inside 5-250 for every output (the by-eye subject check is recorded by hand).

  python summarize.py <runs-dir> <rig> [expected-gen expected-width]
"""
import csv, datetime as dt, json, os, re, statistics, sys

runs_dir, rig = sys.argv[1], sys.argv[2]
exp_gen, exp_w = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (None, None)
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def gpu_rows(path):
    out = []
    with open(path) as f:
        for row in csv.reader(f):
            if not row or row[0].startswith("timestamp"):
                continue
            try:
                t = dt.datetime.strptime(row[0].strip(), "%Y/%m/%d %H:%M:%S.%f").timestamp()
                out.append((t, int(row[1]), int(row[2]), int(row[3]), row[4].strip(), row[5].strip()))
            except (ValueError, IndexError):
                pass
    return out


cells = []
for cell in sorted(os.listdir(runs_dir)):
    p = os.path.join(runs_dir, cell, "result.json")
    if not os.path.exists(p):
        continue
    r = json.load(open(p))
    runs = {x["label"]: x for x in r["runs"]}
    scored = [runs[k] for k in ("scored0", "scored1", "scored2") if k in runs and not runs[k].get("error")]
    secs = [x["seconds"] for x in scored]
    med = statistics.median(secs) if len(secs) == 3 else None
    spread = max(abs(s - med) / med for s in secs) if med else None
    g = gpu_rows(os.path.join(runs_dir, cell, "gpu.csv"))
    peak = gen = width = None
    if len(scored) == 3:
        t0, t1 = scored[0]["wall_post"], scored[-1]["wall_done"]
        win = [x[1] for x in g if t0 <= x[0] <= t1]
        peak = max(win) if win else None
    if "warmup" in runs:
        w = runs["warmup"]
        ww = [x for x in g if w["wall_post"] <= x[0] <= w["wall_done"]]
        if ww:
            gen, width = max(x[2] for x in ww), max(x[3] for x in ww)
    log = ANSI.sub("", open(os.path.join(runs_dir, cell, "comfy.log"), errors="replace").read())
    loaded = re.findall(r"loaded (completely|partially); ([^\n]*)", log)
    staged = re.findall(r"Model (\w+) prepared for dynamic VRAM loading\. (\d+)MB Staged", log)
    reqs = re.findall(r"Requested to load (\w+)", log)
    rates = re.findall(r"\d+/\d+ \[[^\]]*?(\d+\.\d+)(it/s|s/it)\]", log)
    oom = bool(re.search(r"OutOfMemory|out of memory|CUDA error", log, re.I))
    swapin = None
    if r.get("vmstat_scored_start") and r.get("vmstat_scored_end"):
        swapin = (r["vmstat_scored_end"]["pswpin"] - r["vmstat_scored_start"]["pswpin"]) * 4 / 1024
    means = [im["mean_pixel"] for x in r["runs"] for im in x.get("images", [])]
    void = []
    if r.get("exception"):
        void.append("exception: " + r["exception"][:120])
    if any(x.get("error") for x in r["runs"]):
        void.append("execution error")
    if oom:
        void.append("OOM/CUDA error in log")
    if spread is not None and spread > 0.25:
        void.append(f"spread {spread:.0%} > 25%")
    if swapin is not None and swapin > 64:
        void.append(f"swap-in {swapin:.0f} MiB > 64")
    if exp_gen and gen is not None and (gen < exp_gen or width < exp_w):
        void.append(f"PCIe gate: gen {gen} x{width}")
    cells.append({
        "cell": cell, "arm": r["arm"], "launch": r.get("launch"), "median_s": med,
        "scored_s": secs, "cold_s": runs.get("warmup", {}).get("seconds"), "spread": spread,
        "peak_mib": peak, "pcie_warmup": f"gen{gen} x{width}" if gen else None,
        "swapin_mib_scored": swapin, "loaded_lines": [f"{k}; {v}" for k, v in loaded],
        "staged": [f"{m} {mb} MB" for m, mb in staged], "requested": reqs,
        "last_rates": [f"{a} {b}" for a, b in rates[-3:]], "mean_pixels": means,
        "smoke_mean_ok": all(5 < m < 250 for m in means) if means else None,
        "void": void, "startup_s": r.get("startup_seconds"),
        "driver_before": r["state_before"]["gpu"].split(",")[1].strip() if r.get("state_before") else None,
        "driver_after": r["state_after"]["gpu"].split(",")[1].strip() if r.get("state_after") else None,
    })

json.dump(cells, open(os.path.join(runs_dir, "summary.json"), "w"), indent=1)
print(f"| Cell ({rig}) | s/image (median) | scored runs | cold | peak MiB | load | PCIe (warm-up) | swap-in MiB | void |")
print("|---|---:|---|---:|---:|---|---|---:|---|")
for c in cells:
    load = "; ".join(x.split(";")[0] for x in c["loaded_lines"]) or "dynamic"
    print(f"| {c['cell']} | {c['median_s'] if c['median_s'] is not None else '—'} | "
          f"{', '.join(str(s) for s in c['scored_s'])} | {c['cold_s']} | {c['peak_mib']} | {load} | "
          f"{c['pcie_warmup']} | {c['swapin_mib_scored']} | {'; '.join(c['void']) or 'no'} |")
