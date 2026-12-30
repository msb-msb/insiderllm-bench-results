"""Blind copies for PLAN.md. Runs on Tamanna. Assigns A/B per scene with the system's random source, writes the key to
~/anime-ab-2026-12/KEY-do-not-open.json (never printed), prints only its salted sha256. ComfyUI stores the graph (with the model
file names) in each mp4, so clips are re-encoded with metadata removed, both sides at the same settings.
  python make_blind.py ../run1/result.json ../blind        (refuses to run twice: the key can't be redrawn)"""
import av, hashlib, json, os, secrets, sys
res, out = json.load(open(sys.argv[1])), sys.argv[2]
KEY = os.path.expanduser("~/anime-ab-2026-12/KEY-do-not-open.json")
assert not os.path.exists(KEY), "key exists"
by = {(r["scene"], r["model"]): r["clips"][0]["file"] for r in res["runs"] if not r["error"] and r["clips"]}
scenes = sorted({s for s, _ in by}); assert len(by) == 12 and len(scenes) == 6, (len(by), scenes)
key = {s: dict(zip("AB", (["wan22", "animegen"] if secrets.randbelow(2) else ["animegen", "wan22"]))) for s in scenes}
os.makedirs(out)
for s in scenes:
    for side, model in key[s].items():
        with av.open(by[s, model]) as i, av.open(os.path.join(out, f"{s}-{side}.mp4"), "w", options={"movflags": "+faststart"}) as o:
            v = o.add_stream("libx264", rate=16, options={"crf": "14", "preset": "slow"}); v.width, v.height, v.pix_fmt = 832, 480, "yuv420p"
            n = 0
            for f in i.decode(video=0):
                g = av.VideoFrame.from_ndarray(f.to_ndarray(format="rgb24"), format="rgb24"); g.pts = n; n += 1
                o.mux(v.encode(g))
            o.mux(v.encode()); assert n == 81, (s, n)
blob = json.dumps({"salt": secrets.token_hex(16), "key": key}, sort_keys=True)
fd = os.open(KEY, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600); os.write(fd, blob.encode()); os.close(fd)
print("key sha256", hashlib.sha256(blob.encode()).hexdigest())
