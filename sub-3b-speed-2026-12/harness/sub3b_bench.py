#!/usr/bin/env python3
"""sub-3B speed run, lock 37725671 (docs/candidates/sub-3b-speed-2026-12.md), harness.

One invocation = one model x quant on one rig. Stdlib only; runs on the rig, talks to 127.0.0.1.

  python3 sub3b_bench.py --rig uncho --model M1 --quant Q4_K_M --file ~/bench/sub3b/models/X.gguf \
      --server ~/bench/llama.cpp/build-sub3b/bin/llama-server --mode cpu --prompt-l long-context.txt --out results/

Per lock G5/G6:
  server  -c 4096 -np 1 --jinja --cache-ram 0 --reasoning-budget 0, CPU: -t 8 -ngl 0, GPU: -ngl 99 -fa on -t 4 --fit off
  request /v1/chat/completions, stream, max_tokens 256, ignore_eos, temperature 0, seed 42, cache_prompt false,
          chat_template_kwargs.enable_thinking false
  cell    1 warm-up (discarded) + 3 scored; P-S cells then P-L cells
  signals gen tok/s = timings.predicted_per_second; TTFT = client send -> first streamed content token;
          VmHWM/RssAnon/RssFile from /proc/<pid>/status; VRAM = pid used_memory (nvidia-smi compute-apps, 200 ms)
          and whole-card memory.used peak minus idle
  void    gen spread > 5% (rerun once), swap in/out during cell, predicted_n != 256, PCIe < gen3 x16 at load (GPU),
          CPU package > 90 C
A load failure (server exits, or log shows an allocation failure) is recorded as a result, not retried.
"""
import argparse, glob, json, os, re, signal, subprocess, sys, threading, time, urllib.request

PORT = 8081
P_S = "Explain in three short paragraphs how a refrigerator keeps food cold."
P_L_PREFIX = "Summarize the following text in five bullet points:\n\n"
N_PREDICT = 256
SCORED = 3


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def read_status(pid):
    out = {}
    try:
        with open(f"/proc/{pid}/status") as f:
            for line in f:
                k, _, v = line.partition(":")
                if k in ("VmHWM", "VmRSS", "RssAnon", "RssFile"):
                    out[k + "_kB"] = int(v.split()[0])
    except FileNotFoundError:
        pass
    return out


def swap_counts():
    d = {}
    with open("/proc/vmstat") as f:
        for line in f:
            k, v = line.split()
            if k in ("pswpin", "pswpout"):
                d[k] = int(v)
    return d


def cpu_temp_max():
    best = None
    for p in glob.glob("/sys/class/hwmon/hwmon*/temp*_input"):
        try:
            name = open(os.path.join(os.path.dirname(p), "name")).read().strip()
            if name not in ("coretemp", "k10temp", "zenpower"):
                continue
            t = int(open(p).read()) / 1000
            best = t if best is None else max(best, t)
        except Exception:
            pass
    return best


def nvsmi(args):
    try:
        return subprocess.run(["nvidia-smi"] + args, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return ""


class Sampler(threading.Thread):
    """Samples CPU temp every 1 s and, on GPU rigs, VRAM every 200 ms."""

    def __init__(self, pid, gpu):
        super().__init__(daemon=True)
        self.pid, self.gpu = pid, gpu
        self.stop_ev = threading.Event()
        self.temp_max = None
        self.pid_vram_peak = 0
        self.card_used_peak = 0
        self.pcie = []

    def run(self):
        last_t = 0
        while not self.stop_ev.is_set():
            if time.time() - last_t >= 1.0:
                t = cpu_temp_max()
                if t is not None:
                    self.temp_max = t if self.temp_max is None else max(self.temp_max, t)
                last_t = time.time()
            if self.gpu:
                apps = nvsmi(["--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"])
                for line in apps.splitlines():
                    parts = [x.strip() for x in line.split(",")]
                    if len(parts) == 2 and parts[0] == str(self.pid):
                        self.pid_vram_peak = max(self.pid_vram_peak, int(parts[1]))
                card = nvsmi(["--query-gpu=memory.used,pcie.link.gen.current,pcie.link.width.current",
                              "--format=csv,noheader,nounits"])
                if card:
                    u, g, w = [x.strip() for x in card.split(",")]
                    self.card_used_peak = max(self.card_used_peak, int(u))
                    self.pcie.append((int(g), int(w)))
                time.sleep(0.2)
            else:
                time.sleep(0.5)

    def stop(self):
        self.stop_ev.set()


def request(messages):
    body = {
        "messages": messages, "max_tokens": N_PREDICT, "ignore_eos": True, "temperature": 0, "seed": 42,
        "cache_prompt": False, "stream": True, "chat_template_kwargs": {"enable_thinking": False},
    }
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions",
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0 = time.monotonic()
    ttft = None
    timings = None
    text = []
    with urllib.request.urlopen(req, timeout=3600) as r:
        for raw in r:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            obj = json.loads(data)
            if "timings" in obj:
                timings = obj["timings"]
            for ch in obj.get("choices", []):
                c = (ch.get("delta") or {}).get("content")
                if c:
                    if ttft is None:
                        ttft = time.monotonic() - t0
                    text.append(c)
    total = time.monotonic() - t0
    return {"ttft_s": ttft, "total_s": total, "timings": timings, "text_head": "".join(text)[:200]}


def wait_ready(proc, log_path, timeout=900):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if proc.poll() is not None:
            return False
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2) as r:
                if r.status == 200 and json.loads(r.read()).get("status") == "ok":
                    return True
        except Exception:
            pass
        time.sleep(1)
    return False


ALLOC_FAIL = re.compile(r"(out of memory|cudaMalloc failed|failed to allocate|unable to allocate|failed to load model)", re.I)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rig", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--quant", required=True)
    ap.add_argument("--file", required=True)
    ap.add_argument("--server", required=True)
    ap.add_argument("--mode", choices=["cpu", "gpu"], required=True)
    ap.add_argument("--fit", choices=["off", "on"], default="off", help="GPU only; 'on' is the reported-only arm")
    ap.add_argument("--prompt-l", required=True, help="long-context.txt; the first 7,000 characters are used")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    tag = f"{a.rig}_{a.model}_{a.quant}" + ("_fiton" if a.fit == "on" else "")
    jl = open(os.path.join(a.out, tag + ".jsonl"), "a")
    log_path = os.path.join(a.out, tag + ".server.log")

    def emit(rec):
        rec.update({"rig": a.rig, "model": a.model, "quant": a.quant, "fit": a.fit, "time": now()})
        jl.write(json.dumps(rec) + "\n")
        jl.flush()
        print(json.dumps(rec)[:300], flush=True)

    p_l = P_L_PREFIX + open(a.prompt_l, encoding="utf-8").read()[:7000]
    prompts = {"P-S": [{"role": "user", "content": P_S}], "P-L": [{"role": "user", "content": p_l}]}

    cmd = [os.path.expanduser(a.server), "-m", os.path.expanduser(a.file), "-c", "4096", "-np", "1", "--jinja",
           "--cache-ram", "0", "--reasoning-budget", "0", "--host", "127.0.0.1", "--port", str(PORT)]
    if a.mode == "cpu":
        cmd += ["-t", "8", "-ngl", "0"]
    else:
        cmd += ["-ngl", "99", "-fa", "on", "-t", "4", "--fit", a.fit]

    gpu = a.mode == "gpu"
    idle = {}
    if gpu:
        idle["card_used_idle_MiB"] = int(nvsmi(["--query-gpu=memory.used", "--format=csv,noheader,nounits"]) or 0)
    emit({"event": "start", "cmd": cmd, "MemAvailable_kB": int(open("/proc/meminfo").read().split("MemAvailable:")[1].split()[0]),
          "cpu_temp_C": cpu_temp_max(), **idle})

    logf = open(log_path, "w")
    proc = subprocess.Popen(cmd, stdout=logf, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        ok = wait_ready(proc, log_path)
        logtext = open(log_path, errors="replace").read()
        if not ok:
            m = ALLOC_FAIL.search(logtext)
            emit({"event": "load", "result": "fails", "exit_code": proc.poll(),
                  "evidence": (m.group(0) if m else logtext[-400:])})
            return
        emit({"event": "load", "result": "listening"})

        sampler = Sampler(proc.pid, gpu)
        sampler.start()
        for pname in ("P-S", "P-L"):
            for attempt in (1, 2):
                try:
                    w = request(prompts[pname])
                except Exception as e:
                    emit({"event": "load", "result": "fails", "evidence": f"warm-up request failed: {e}"})
                    return
                emit({"event": "warmup", "prompt": pname, "attempt": attempt, **w})
                st_after_warm = read_status(proc.pid)
                sw0 = swap_counts()
                sampler.temp_max = None
                sampler.pcie = []
                runs = []
                for i in range(SCORED):
                    r = request(prompts[pname])
                    t = r["timings"] or {}
                    runs.append(r)
                    emit({"event": "scored", "prompt": pname, "attempt": attempt, "rep": i + 1,
                          "gen_tok_s": t.get("predicted_per_second"), "predicted_n": t.get("predicted_n"),
                          "prompt_n": t.get("prompt_n"), "prompt_ms": t.get("prompt_ms"), **r})
                sw1 = swap_counts()
                st_end = read_status(proc.pid)
                gens = [(x["timings"] or {}).get("predicted_per_second") or 0 for x in runs]
                med = sorted(gens)[1]
                spread = (max(gens) - min(gens)) / med if med else None
                voids = []
                if spread is None or spread > 0.05:
                    voids.append(f"spread {spread}")
                if (sw1["pswpin"] - sw0["pswpin"]) or (sw1["pswpout"] - sw0["pswpout"]):
                    voids.append(f"swap {sw1['pswpin']-sw0['pswpin']}/{sw1['pswpout']-sw0['pswpout']}")
                if any((x["timings"] or {}).get("predicted_n") != N_PREDICT for x in runs):
                    voids.append("predicted_n != 256")
                if sampler.temp_max is not None and sampler.temp_max > 90:
                    voids.append(f"cpu temp {sampler.temp_max}")
                if gpu and sampler.pcie and min(sampler.pcie) < (3, 16):
                    voids.append(f"pcie {min(sampler.pcie)}")
                ttfts = sorted(x["ttft_s"] for x in runs)
                emit({"event": "cell", "prompt": pname, "attempt": attempt, "gen_median": med, "gen_all": gens,
                      "spread": spread, "ttft_median_s": ttfts[1], "ttft_all_s": ttfts,
                      "status_after_warmup": st_after_warm, "status_end": st_end,
                      "cpu_temp_max_C": sampler.temp_max,
                      "pid_vram_peak_MiB": sampler.pid_vram_peak if gpu else None,
                      "card_used_peak_MiB": sampler.card_used_peak if gpu else None,
                      "pcie_min": min(sampler.pcie) if (gpu and sampler.pcie) else None,
                      "void": voids})
                if not voids:
                    break
                if attempt == 2:
                    emit({"event": "cell_unscored", "prompt": pname, "void": voids})
        sampler.stop()
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(30)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
        logf.close()
        emit({"event": "end"})


if __name__ == "__main__":
    main()
