#!/usr/bin/env python3
"""EXPLORATORY (2026-12-07). Not scored; no band. P6 MTP arms on the UPDATED Qwen4 MTP weights (Qwen e45bb952, Unsloth rev
400b9113: new Q8_0 head, shard 1 with the new blk.40 grafted by Unsloth's graft_mtp.py) on llama.cpp b13012 (4066b9d4).
Same prompts, request sequence, eviction, sampler and server flags as q4bench.tamanna_mtp, -ncmoe 0 (P6's k).
Modes: off (new shard 1), new builtin/md at n-max 3 (P6's value) and n-max 2 (Unsloth's new advice), plus the OLD
weights at n-max 3 as a same-session anchor against the 12-05 old-weight rows. Rotation: r1 as listed, r2 reversed,
r3 rotated by 3. Output: run-mtp1207/.
"""
import os, sys, time, secrets, subprocess
HERE = os.path.dirname(os.path.realpath(__file__))
sys.argv = [sys.argv[0], "tamanna", "explore"]
sys.path.insert(0, os.path.dirname(HERE)); import q4bench as q
q.OUT = os.path.join(q.ROOT, "run-mtp1207"); os.makedirs(q.OUT, exist_ok=True); q.RESULTS = os.path.join(q.OUT, "results.jsonl")
q.BIN = os.path.join(q.ROOT, "llama.cpp-b13012/build/bin"); q.ENV = dict(os.environ, LD_LIBRARY_PATH=q.BIN)
NEW = os.path.join(q.ROOT, "model-mtp1207"); OLD = os.path.join(q.ROOT, "model")
Q4 = "Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf"; HEAD = "mtp-Qwen4-35B-A3B-Q8_0.gguf"

def spec(n, md_dir=None):
    return ["--spec-type", "draft-mtp", "--spec-draft-n-max", str(n)] + (["-md", os.path.join(md_dir, HEAD)] if md_dir else [])

MODES = {  # name: (shard 1 dir, extra args)
    "off":      (NEW, []),
    "new-b3":   (NEW, spec(3)),
    "new-md3":  (NEW, spec(3, NEW)),
    "new-b2":   (NEW, spec(2)),
    "new-md2":  (NEW, spec(2, NEW)),
    "old-b3":   (OLD, spec(3)),
    "old-md3":  (OLD, spec(3, OLD)),
}
long_ctx = open(os.path.join(q.ROOT, "long-context.txt")).read()
smi = lambda f: subprocess.run(["nvidia-smi", f"--query-gpu={f}", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
q.record({"rig": "tamanna", "event": "explore_mtp1207_start", "driver": smi("driver_version"), "persistence": smi("persistence_mode"),
          "power_limit": smi("power.limit"), "bin": q.BIN, "ts": time.strftime("%Y-%m-%dT%H:%M:%S")})
q.log(f"EXPLORE mtp1207 start; driver {smi('driver_version')}")

def run(mode, rnd):
    d, extra = MODES[mode]; model = os.path.join(d, Q4)
    args = ["-m", model, "-c", "32768", "-np", "1", "-fa", "on", "--cache-ram", "0", "-lzm", "off"] + extra
    tag = f"x-mtp1207-r{rnd}-{mode}"
    q.check_guard(tag); q.wait_idle()
    st = q.evict(q.arm_files(model, extra)); q.record({"rig": "tamanna", "event": "evict", "tag": tag, "resident_after_evict": st})
    p, lp = q.start_server(args, tag)
    if p is None:
        q.log(f"{tag} server failed"); q.record({"rig": "tamanna", "event": "server_fail", "tag": tag}); return
    s = q.Sampler(p.pid); s.start()
    try:
        q.chat("Say hello.", 32, lp)  # warm-up, discarded
        for kind, n in (("short", 512), ("long", 256)):
            for role in ("prime", "measured"):
                content = f"Request id {secrets.token_hex(4)}.\n" + (q.SHORT if kind == "short" else long_ctx + q.LONG_TAIL)
                r = q.chat(content, n, lp)
                q.record({"rig": "tamanna", "arm": "X-MTP1207", "build": "b13012", "mode": mode, "round": rnd, "prompt": kind, "role": role,
                          "ncmoe": 0, "cache": "warm", "argv": args, "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **r})
                q.log(f"{tag} {kind} {role} tg={r['tg_tps']:.2f} pp={r['pp_tps']:.1f} draft {r['draft_n_accepted']}/{r['draft_n']}")
    finally:
        s.halt.set(); s.join(); q.stop_server(p)
        q.record({"rig": "tamanna", "event": "mtp_server_mem", "tag": tag, **s.summary()})

order = list(MODES)
for rnd, seq in ((1, order), (2, order[::-1]), (3, order[3:] + order[:3])):
    for m in seq:
        run(m, rnd)
q.log("EXPLORE mtp1207 done")
