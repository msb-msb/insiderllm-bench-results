"""Table of every scored cell from result.json, ram.csv and gpu.csv. Usage: python3 summarize.py > ../summary.md
Reports only; the void and band calls are in ../README.md. Peaks: VRAM (MiB) over the scored runs and over the whole
cell; RAM used (GiB) over the whole cell. gpu.csv is in rig-local time (Rushuna UTC, Tamanna PST).
"""
import csv, datetime, glob, json, os, statistics
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
print("| Cell | scored runs, s | median, s | spread | cold, s | peak VRAM scored / all, MiB | peak RAM, GiB | swap-in, MiB | clips recorded ok |")
print("|---|---|---:|---:|---:|---:|---:|---:|---:|")
for f in sorted(glob.glob(ROOT + "/scored-*/*/result.json")):
    d = os.path.dirname(f); rig = d.split("scored-")[1].split("-")[0]
    r = json.load(open(f)); runs = r["runs"]
    sc = [x for x in runs if x["label"].startswith("scored")]; s = [x["seconds"] for x in sc]
    off = {"rushuna": 0, "tamanna": -8}[rig] * 3600
    allm = scm = 0
    for row in csv.reader(open(d + "/gpu.csv")):
        try:
            t = datetime.datetime.strptime(row[0].strip(), "%Y/%m/%d %H:%M:%S.%f").replace(tzinfo=datetime.timezone.utc).timestamp() - off
            m = int(row[1])
        except (ValueError, IndexError):
            continue
        allm = max(allm, m)
        if any(x["wall_post"] <= t <= x["wall_done"] for x in sc): scm = max(scm, m)
    ram = max(int(x["mem_used_b"]) for x in csv.DictReader(open(d + "/ram.csv"))) / 2**30
    a, b = r.get("vmstat_scored_start"), r.get("vmstat_scored_end")
    sw = f"{(b['pswpin'] - a['pswpin']) * 4096 / 2**20:.1f}" if a and b else "n/a"
    med = statistics.median(s) if s else None
    spread = f"{max(abs(x - med) for x in s) / med * 100:.1f}%" if s else "n/a"
    ok = sum(bool(c.get("smoke_ok")) for x in runs for c in x.get("clips", []))
    print(f"| {rig} {os.path.basename(d)} | {', '.join(f'{x:.1f}' for x in s) or 'none'} | {f'{med:.1f}' if s else 'n/a'} | {spread} | "
          f"{runs[0]['seconds']:.1f} | {scm or 'n/a'} / {allm} | {ram:.1f} | {sw} | {ok}/{len(runs)} |")
