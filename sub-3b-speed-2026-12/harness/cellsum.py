import glob, json, os, sys
d = sys.argv[1]
for f in sorted(glob.glob(os.path.join(d, "*.jsonl"))):
    for x in open(f):
        try: r = json.loads(x)
        except Exception: continue
        e = r.get("event")
        if e == "cell":
            g = r.get("gen_median"); t = r.get("ttft_median_s")
            v = r.get("pid_vram_peak_MiB"); h = (r.get("status_end") or {}).get("VmHWM")
            print(f'{r.get("model")} {r.get("quant")} {r.get("prompt")} a{r.get("attempt")} gen {g:.2f} ttft {t:.2f}s spread {r.get("spread") or 0:.3f} vram {v} hwm {h} void {r.get("void")}')
        elif e == "cell_unscored" or (e == "load" and r.get("result") != "listening"):
            print(r.get("model"), r.get("quant"), e, r.get("prompt", ""), r.get("result", ""), r.get("void", ""))
