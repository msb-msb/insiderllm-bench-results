#!/usr/bin/env python3
"""EXPLORATORY (post-scoring, 2026-12-04). Not scored; no band. Uses q4bench.py's own bench/evict/residency code, output in run-explore/.
(b) Control residency: Qwen3.6 warm-up after a full eviction (B1) vs right after a Q4 arm left its pages cached (B2a/B2b).
    Hypothesis: the previous arm's twice-read Q4 pages sit on the active file LRU, so the control's once-read pages are reclaimed first.
(c) R-Q4-c40-ram vs R-Q4-c40-lazyNV, 3 warm reps each, ABBA order, resident fractions and meminfo logged before each scored rep.
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.realpath(__file__))
sys.argv = [sys.argv[0], "rushuna", "explore"]
sys.path.insert(0, os.path.dirname(HERE)); import q4bench as q
q.OUT = os.path.join(q.ROOT, "run-explore"); os.makedirs(q.OUT, exist_ok=True); q.RESULTS = os.path.join(q.OUT, "results.jsonl")
KEYS = ("MemAvailable", "MemFree", "Cached", "Active(file)", "Inactive(file)", "AnonPages")
def mem():
    m = {}
    for l in open("/proc/meminfo"):
        k, v = l.split(":"); 
        if k in KEYS: m[k] = int(v.split()[0]) // 1024
    return m
C36 = q.ARMS["R-C36-c40"]; Q4F = q.arm_files(*q.ARMS["R-Q4-c40-lazyNV"]); CF = q.arm_files(*C36)
WB = ["-ngl", "99", "-fa", "1", "-p", "0", "-n", "16", "-d", "0", "-r", "1", "-t", "4", "-lm", "mmap"]
def control_probe(tag, evict_q4):
    q.evict(CF + (Q4F if evict_q4 else []))
    before = {"res": q.cache_state(CF + Q4F), "mem": mem()}
    q.bench("R-C36-c40-warmup", *C36, tag=tag, base=WB, cache="explore-warmup")
    after = {"res": q.cache_state(CF + Q4F), "mem": mem()}
    q.record({"rig": "rushuna", "event": "explore_b", "tag": tag, "q4_evicted_first": evict_q4, "before": before, "after_warmup": after})
    q.log(f"EXPLORE-B {tag} q4_evicted={evict_q4} control res after warm-up {list(after['res'].values())[0]} mem {after['mem']}")
    q.evict(CF)  # leave no control pages behind for the next (c) arm
def arm(name, i):
    model, extra = q.ARMS[name]; files = q.arm_files(model, extra); q.evict(files)
    q.bench(name + "-warmup", model, extra, tag=f"X-{name}-rep{i}-warmup", base=WB, cache="warmup-discarded")
    q.record({"rig": "rushuna", "event": "explore_c_mem", "tag": f"X-{name}-rep{i}", "mem_before_scored": mem()})
    return q.bench(name, model, extra, tag=f"X-{name}-rep{i}", cache="warm")
q.log("EXPLORE start (exploratory, post-scoring)")
control_probe("X-B1-control-after-full-evict", True)
arm("R-Q4-c40-ram", 1); arm("R-Q4-c40-lazyNV", 1)
control_probe("X-B2a-control-after-lazyNV", False)
arm("R-Q4-c40-lazyNV", 2); arm("R-Q4-c40-ram", 2)
control_probe("X-B2b-control-after-ram", False)
arm("R-Q4-c40-ram", 3); arm("R-Q4-c40-lazyNV", 3)
q.log("EXPLORE done")
