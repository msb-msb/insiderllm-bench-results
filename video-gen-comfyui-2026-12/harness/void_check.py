"""G6 void check for one arm's result.json, run by run_scored.sh after each arm. Prints one line and exits:
  0 = OK (scored runs complete, no void), 1 = VOID (re-run once, G6), 2 = RESULT (an OOM where completing is the
  question, or the run cap: no re-run), 3 = OOM on a Cell B rung (climb the ladder, D8).
Checks: run errors/exceptions; a scored run > 25% from the median; swap-in > 64 MiB during the scored runs (vmstat
pswpin, 4 KiB pages); PCIe gate (max gen/width seen in gpu.csv must reach the rig's rated link). summarize.py does
the scoring; this only decides re-runs.
"""
import csv, json, os, statistics, sys

COMPLETION = {"V1", "V1-Q8", "V1-8G", "V2-Q4", "V2-Q8", "V4-Q4", "V4-Q8", "V3-I8", "V3-Q4", "V3-Q4-L", "V5-6G"}
RATED = {"tamanna": (4, 16), "rushuna": (3, 16)}

cell_dir, arm = sys.argv[1], sys.argv[2]
cell_b = arm.endswith("-RV")
r = json.load(open(os.path.join(cell_dir, "result.json")))
runs = r.get("runs", [])
errs = [u.get("error") for u in runs if u.get("error")]
text = json.dumps(errs) + str(r.get("exception", ""))
oom = "out of memory" in text.lower() or "OutOfMemory" in text
if any(isinstance(e, dict) and "run_cap" in e for e in errs):
    print("RESULT run cap"); sys.exit(2)
if errs or r.get("exception"):
    if oom and cell_b:
        print("OOM (Cell B rung)"); sys.exit(3)
    if oom and arm in COMPLETION:
        print("RESULT OOM (completing is the question)"); sys.exit(2)
    print("VOID error:", text[:300]); sys.exit(1)
scored = [u["seconds"] for u in runs if u["label"].startswith("scored")]
if len(scored) != 3:
    print("VOID scored runs:", len(scored)); sys.exit(1)
med = statistics.median(scored)
if any(abs(x - med) / med > 0.25 for x in scored):
    print("VOID >25% from median", scored); sys.exit(1)
a, b = r.get("vmstat_scored_start", {}), r.get("vmstat_scored_end", {})
swapin = (b.get("pswpin", 0) - a.get("pswpin", 0)) * 4096
if swapin > 64 * 2**20:
    print("VOID swap-in", swapin); sys.exit(1)
gen = wid = 0
with open(os.path.join(cell_dir, "gpu.csv")) as f:
    for row in csv.reader(f):
        try:
            gen, wid = max(gen, int(row[2])), max(wid, int(row[3]))
        except (ValueError, IndexError):
            pass
want = RATED[os.uname().nodename.lower()]
if (gen, wid) < want:
    print("VOID PCIe", gen, wid, "rated", want); sys.exit(1)
print(f"OK median {med:.1f} s scored {scored} swapin {swapin} pcie {gen}x{wid}"); sys.exit(0)
