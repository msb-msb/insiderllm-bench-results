#!/usr/bin/env python3
"""Scorer. `score_quality.py selftest` checks the items; `score_quality.py REPLIES.jsonl` scores one arm (rows: id, reply, finish).
Maths: the last "ANSWER:" line must hold the right number. Python: the first code block (or the whole reply) must pass every test, run in
a separate process that can't open a socket (a seccomp filter, no root needed), an empty folder, 10 s of CPU and 1 GB of memory. No partial marks."""
import ctypes, json, os, re, resource, struct, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = {i["id"]: i for i in json.load(open(os.path.join(HERE, "quality_items.json")))}
def no_network():
    """In the child, before Python starts: x86-64 only; socket(41), socketpair(53) and io_uring_setup(425) return EPERM."""
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10)); resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
    ld = lambda k: struct.pack("HBBI", 0x20, 0, 0, k); jeq = lambda k, t, f: struct.pack("HBBI", 0x15, t, f, k); ret = lambda k: struct.pack("HBBI", 0x06, 0, 0, k)
    prog = ld(4) + jeq(0xC000003E, 1, 0) + ret(0x80000000) + ld(0) + jeq(41, 3, 0) + jeq(53, 2, 0) + jeq(425, 1, 0) + ret(0x7FFF0000) + ret(0x00050001)
    buf = ctypes.create_string_buffer(prog, len(prog)); fprog = struct.pack("HxxxxxxP", len(prog) // 8, ctypes.addressof(buf))
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(38, 1, 0, 0, 0) or libc.prctl(22, 2, ctypes.c_char_p(fprog), 0, 0): os._exit(97)
def maths(item, reply):
    m = re.findall(r"ANSWER:\s*\**\s*\$?\s*(-?[\d,]*\.?\d+)", reply)
    return bool(m) and abs(float(m[-1].replace(",", "")) - item["answer"]) < 1e-6
def python(item, reply):
    m = re.search(r"```(?:python|py)?[ \t]*\n(.*?)```", reply, re.S)
    code = (m.group(1) if m else reply) + "\n" + "\n".join(f"assert {t}" for t in item["tests"]) + "\nprint('PASSED-ALL')\n"
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "t.py"), "w").write(code)
        try: r = subprocess.run(["python3", "-I", "t.py"], preexec_fn=no_network, cwd=d, capture_output=True, text=True, timeout=20, env={"PATH": "/usr/bin:/bin"})
        except subprocess.TimeoutExpired: return False
    return r.returncode == 0 and r.stdout.rstrip().endswith("PASSED-ALL")
def score(item, reply): return maths(item, reply) if item["kind"] == "maths" else python(item, reply)
if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        net = subprocess.run(["python3", "-c", "import socket; socket.create_connection(('1.1.1.1', 53), 3)"], preexec_fn=no_network, capture_output=True, text=True)
        assert "Operation not permitted" in net.stderr, "the sandbox could open a socket: " + net.stderr[-200:]
        for i in ITEMS.values():
            good = f"So it works.\nANSWER: {i['answer']:g}" if i["kind"] == "maths" else f"```python\n{i['reference']}\n```"
            bad = f"ANSWER: {i['answer'] + 1:g}" if i["kind"] == "maths" else f"```python\ndef {i['function']}(*a):\n    return 'x'\n```"
            assert score(i, good) and not score(i, bad), i["id"]
        print("selftest ok: 60 right answers pass, 60 wrong ones fail, no network in the sandbox")
    else:
        rows = [json.loads(l) for l in open(sys.argv[1])]
        assert sorted(r["id"] for r in rows) == sorted(ITEMS), "need each item exactly once"
        res = {r["id"]: score(ITEMS[r["id"]], r["reply"]) for r in rows}
        out = dict(maths=sum(v for k, v in res.items() if k[0] == "M"), python=sum(v for k, v in res.items() if k[0] == "P"), total=sum(res.values()), items=res)
        print(json.dumps(out))
