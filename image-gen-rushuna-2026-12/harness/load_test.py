"""G11.3: check every arm's graph against /object_info, then load each arm's files to the loader node. No sampling."""
import json, os, signal, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from models import ORDER
HOME = os.path.expanduser("~/comfy-2026-11"); URL = "http://127.0.0.1:8188"; out = sys.argv[1]
LOADERS = ("UNETLoader", "UnetLoaderGGUF", "CLIPLoader", "VAELoader")


def get(p, data=None):
    r = urllib.request.Request(URL + p, json.dumps(data).encode() if data else None, {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=60))


log = open(out + ".comfy.log", "w")
p = subprocess.Popen([HOME + "/venv/bin/python", "main.py", "--port", "8188", "--disable-auto-launch", "--preview-method",
                      "none"], cwd=HOME + "/ComfyUI", stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
res = {"time": time.strftime("%F %T %Z"), "arms": {}}; fail = 0
try:
    for _ in range(300):
        try:
            get("/system_stats"); break
        except OSError:
            if p.poll() is not None:
                sys.exit("ComfyUI exited at startup")
            time.sleep(1)
    info = get("/object_info")
    for arm in ORDER:
        g = json.load(open(f"{HERE}/workflows/{arm}.json")); problems = []
        for k, v in g.items():
            if v["class_type"] not in info:
                problems.append(f"{k}: no node {v['class_type']}"); continue
            spec = info[v["class_type"]]["input"]; known = {**spec.get("required", {}), **spec.get("optional", {})}
            problems += [f"{k}: missing {i}" for i, s in spec.get("required", {}).items()
                         if i not in v["inputs"] and "AUTOGROW" not in str(s[0])]   # autogrow inputs may be empty
            for i, val in v["inputs"].items():
                if i.split(".")[0] not in known:
                    problems.append(f"{k}: unknown input {i}")
                elif isinstance(known.get(i, [0])[0], list) and not isinstance(val, list) and val not in known[i][0]:
                    problems.append(f"{k}: {i}={val!r} not offered")
        t = {}
        for k, v in g.items():
            if v["class_type"] in LOADERS:
                t[k] = v; t["show_" + k] = {"class_type": "PreviewAny", "inputs": {"source": [k, 0]}}
        t0 = time.time()
        try:
            pid = get("/prompt", {"prompt": t})["prompt_id"]
            while pid not in (h := get("/history/" + pid)):
                if p.poll() is not None:
                    raise RuntimeError("ComfyUI died")
                time.sleep(0.5)
            st = h[pid]["status"]
        except Exception as e:
            st = {"status_str": "error", "messages": repr(e)}
        ok = st["status_str"] == "success" and not problems; fail += not ok
        res["arms"][arm] = {"ok": ok, "graph_problems": problems, "files": [x["inputs"] for x in t.values() if x["class_type"] in LOADERS],
                            "seconds": round(time.time() - t0, 1), **({} if ok else {"status": st})}
        print(arm, "OK" if ok else "FAIL", problems, flush=True)
finally:
    if p.poll() is None:
        os.killpg(p.pid, signal.SIGINT)
        try:
            p.wait(30)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
    json.dump(res, open(out, "w"), indent=1)
sys.exit(1 if fail else 0)
