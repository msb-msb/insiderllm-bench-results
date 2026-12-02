#!/usr/bin/env python3
"""Rule-3 load test for sub-3b-speed-2026-12 (unscored).

For every GGUF in --models (filtered by --quants): start llama-server with the
locked server flags, wait for /health, send one 32-token chat request, record
PASS/FAIL, the loaded VmHWM (CPU) or per-process VRAM (GPU), and stop.
Nothing here is a measurement under the lock; it only checks that each pinned
file loads and answers on the pinned stack.
"""
import argparse, glob, json, os, re, signal, subprocess, sys, time, urllib.request

PORT = 8081
ALLOC = re.compile(r"(cudaMalloc failed|out of memory|failed to allocate|unable to load model|failed to load model|error loading model)", re.I)


def vm(pid, key):
    try:
        for line in open(f"/proc/{pid}/status"):
            if line.startswith(key + ":"):
                return int(line.split()[1])
    except OSError:
        return None


def vram(pid):
    try:
        out = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=10).stdout
        for line in out.splitlines():
            p, m = [x.strip() for x in line.split(",")]
            if int(p) == pid:
                return int(m)
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rig", required=True)
    ap.add_argument("--server", required=True)
    ap.add_argument("--models", required=True)
    ap.add_argument("--mode", choices=["cpu", "gpu"], required=True)
    ap.add_argument("--quants", default="Q4_K_M,Q8_0")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    quants = a.quants.split(",")
    files = sorted(f for f in glob.glob(os.path.join(a.models, "*.gguf")) if any(q in f for q in quants))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    out = open(a.out, "a")
    for f in files:
        cmd = [a.server, "-m", f, "-c", "4096", "-np", "1", "--jinja", "--cache-ram", "0", "--reasoning-budget", "0",
               "--host", "127.0.0.1", "--port", str(PORT)]
        cmd += ["-t", "8", "-ngl", "0"] if a.mode == "cpu" else ["-ngl", "99", "-fa", "on", "-t", "4", "--fit", "off"]
        log_path = a.out + "." + os.path.basename(f) + ".log"
        log = open(log_path, "w")
        t0 = time.time()
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
        rec = {"rig": a.rig, "file": os.path.basename(f), "mode": a.mode, "cmd": cmd,
               "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        ready = False
        while time.time() - t0 < 600:
            if p.poll() is not None:
                break
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2) as r:
                    if r.status == 200:
                        ready = True
                        break
            except Exception:
                pass
            time.sleep(0.5)
        rec["load_s"] = round(time.time() - t0, 2)
        if ready:
            body = json.dumps({"messages": [{"role": "user", "content": "Name three colours."}],
                               "max_tokens": 32, "temperature": 0, "seed": 42,
                               "chat_template_kwargs": {"enable_thinking": False}}).encode()
            try:
                req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", data=body,
                                             headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=300) as r:
                    j = json.load(r)
                txt = j["choices"][0]["message"].get("content") or ""
                rec["completion_tokens"] = j.get("usage", {}).get("completion_tokens")
                rec["reply_head"] = txt[:80]
                rec["result"] = "PASS" if txt.strip() else "FAIL_EMPTY"
            except Exception as e:
                rec["result"] = "FAIL_REQUEST"
                rec["error"] = repr(e)[:300]
            rec["VmHWM_kB"] = vm(p.pid, "VmHWM")
            if a.mode == "gpu":
                rec["vram_MiB"] = vram(p.pid)
        else:
            log.flush()
            m = ALLOC.search(open(log_path, errors="replace").read())
            rec["result"] = "FAIL_LOAD"
            rec["error"] = m.group(0) if m else f"exit {p.poll()}"
        if p.poll() is None:
            p.send_signal(signal.SIGINT)
            try:
                p.wait(30)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
        log.close()
        out.write(json.dumps(rec) + "\n")
        out.flush()
        print(rec["result"], rec["file"], rec.get("VmHWM_kB"), rec.get("vram_MiB"), rec.get("reply_head", rec.get("error")), flush=True)
        time.sleep(3)


if __name__ == "__main__":
    main()
