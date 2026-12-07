#!/usr/bin/env python3
"""EXPLORATORY (2026-12-05, post-ship). Not scored; no band. P6 MTP arms (off / builtin / md) on llama.cpp b13012
(4066b9d4, includes qwen4exp MTP fixes 0a069810e and a105b1924) vs the pinned b12977 (1579b025).
Same prompts, request sequence, eviction, sampler and mode rotation as q4bench.tamanna_mtp, at -ncmoe 0 (P6's k).
The driver changed after P6 (580.178.04 -> 580.196.07, unattended-upgrades 2026-12-05), so b12977 is re-run on the
current driver too; builds alternate by round (r1 new,old  r2 old,new  r3 new,old). Output: run-b13012/.
"""
import os, sys, time, secrets, subprocess
HERE = os.path.dirname(os.path.realpath(__file__))
sys.argv = [sys.argv[0], "tamanna", "explore"]
sys.path.insert(0, os.path.dirname(HERE)); import q4bench as q
q.OUT = os.path.join(q.ROOT, "run-b13012"); os.makedirs(q.OUT, exist_ok=True); q.RESULTS = os.path.join(q.OUT, "results.jsonl")
BUILDS = {"b13012": os.path.join(q.ROOT, "llama.cpp-b13012/build/bin"), "b12977": os.path.join(q.ROOT, "llama.cpp/build/bin")}

def use(build):
    q.BIN = BUILDS[build]; q.ENV = dict(os.environ, LD_LIBRARY_PATH=q.BIN)

long_ctx = open(os.path.join(q.ROOT, "long-context.txt")).read()
base = ["-m", q.CFG["q4"], "-c", "32768", "-np", "1", "-fa", "on", "--cache-ram", "0", "-lzm", "off"]
mtp_builtin = ["--spec-type", "draft-mtp", "--spec-draft-n-max", "3"]
MODES = {"off": [], "builtin": mtp_builtin, "md": mtp_builtin + ["-md", q.CFG["mtp"]]}
smi = lambda f: subprocess.run(["nvidia-smi", f"--query-gpu={f}", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
q.record({"rig": "tamanna", "event": "explore_b13012_start", "driver": smi("driver_version"), "persistence": smi("persistence_mode"),
          "builds": BUILDS, "ts": time.strftime("%Y-%m-%dT%H:%M:%S")})
q.log(f"EXPLORE b13012 MTP start; driver {smi('driver_version')}")

def run(build, rnd):
    use(build)
    rot = ["off", "builtin", "md"]
    for mode in rot[rnd - 1:] + rot[:rnd - 1]:
        q.check_guard(f"{build}-r{rnd}-{mode}"); q.wait_idle()
        args = base + MODES[mode]; tag = f"x-{build}-r{rnd}-{mode}"
        st = q.evict(q.arm_files(q.CFG["q4"], MODES[mode])); q.record({"rig": "tamanna", "event": "evict", "tag": tag, "resident_after_evict": st})
        p, lp = q.start_server(args, tag)
        if p is None:
            q.log(f"{tag} server failed"); q.record({"rig": "tamanna", "event": "server_fail", "tag": tag}); continue
        s = q.Sampler(p.pid); s.start()
        try:
            q.chat("Say hello.", 32, lp)  # warm-up, discarded
            for kind, n in (("short", 512), ("long", 256)):
                for role in ("prime", "measured"):
                    content = f"Request id {secrets.token_hex(4)}.\n" + (q.SHORT if kind == "short" else long_ctx + q.LONG_TAIL)
                    r = q.chat(content, n, lp)
                    q.record({"rig": "tamanna", "arm": "X-MTP", "build": build, "mode": mode, "round": rnd, "prompt": kind, "role": role,
                              "ncmoe": 0, "cache": "warm", "argv": args, "bin": q.BIN, "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **r})
                    q.log(f"{tag} {kind} {role} tg={r['tg_tps']:.2f} pp={r['pp_tps']:.1f} draft {r['draft_n_accepted']}/{r['draft_n']}")
        finally:
            s.halt.set(); s.join(); q.stop_server(p)
            q.record({"rig": "tamanna", "event": "mtp_server_mem", "tag": tag, **s.summary()})

for rnd, order in ((1, ["b13012", "b12977"]), (2, ["b12977", "b13012"]), (3, ["b13012", "b12977"])):
    for b in order:
        run(b, rnd)
q.log("EXPLORE b13012 MTP done")
