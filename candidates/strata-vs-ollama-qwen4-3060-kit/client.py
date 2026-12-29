#!/usr/bin/env python3
"""The one client for all three engines (standard library only). It talks to a server somebody else started; it never starts one.

  client.py order ARM SET                                      the shuffled cell order for this arm and set (off|on)
  client.py cell ENGINE URL MODEL ARM SET LENGTH TEXT OUT      one speed cell on a FRESH server; appends one JSON row
  client.py quality ENGINE URL MODEL ARM OUT                   the 60 quality items
  client.py load ENGINE URL MODEL                              load test: 16 tokens out, prints no speeds
  client.py replies ENGINE URL MODEL ARM OUT                   one reply to each of the 8 prompts; token counts and endings only, no speeds
  client.py selftest                                           checks the warm-up rule and the order without a server

ENGINE: llamacpp | strata | ollama. SET: off (drafting off) | on. TEXT: prose | code. LENGTH: 128 1024 4096 16384 (tokens, whole prompt).
Warm-up: requests repeat until two in a row are within 5% (larger / smaller <= 1.05) on decode speed and, above 128 tokens, on prefill
speed too. At most 5. Then 5 scored requests. If 5 warm-ups don't settle, the cell is still scored and flagged settled=false. The first
request is always reported on its own. Every request starts with 16 fresh digits, so no prompt cache can answer.
No engine is told to ignore end-of-text, because Ollama's and Strata's chat endpoints can't be. The prompt asks for a long continuation, and a
cell with any reply under 256 tokens is flagged short=true."""
import json, os, random, statistics, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261227
LENGTHS, TEXTS = [128, 1024, 4096, 16384], ["prose", "code"]
MAX_WARM, SCORED, OUT_TOKENS, CTX = 5, 5, 256, 32768

def order(arm, set_):
    cells = [(n, t) for n in LENGTHS for t in TEXTS]
    random.Random(f"{SEED}-{arm}-{set_}").shuffle(cells)
    return cells
def nonce(*parts):
    r = random.Random("-".join(map(str, (SEED,) + parts)))
    return "".join(r.choice("0123456789") for _ in range(16))
def body(engine, model, text, n, set_):
    msg = [{"role": "user", "content": text}]
    if engine == "ollama":
        opt = {"temperature": 0, "num_predict": n, "num_ctx": CTX}
        if set_ == "off": opt["draft_num_predict"] = 0
        return "/api/chat", {"model": model, "messages": msg, "stream": True, "think": False, "options": opt}
    b = {"model": model, "messages": msg, "stream": True, "stream_options": {"include_usage": True}, "temperature": 0, "max_tokens": n,
         "chat_template_kwargs": {"enable_thinking": False}}
    if engine == "llamacpp": b["cache_prompt"] = False
    return "/v1/chat/completions", b
def ask(engine, url, model, text, n, set_):
    """Times come from this client's clock: first and last piece of text. Token counts and the engine's own figures are logged beside them."""
    path, b = body(engine, model, text, n, set_)
    req = urllib.request.Request(url + path, json.dumps(b).encode(), {"Content-Type": "application/json"})
    t0 = time.perf_counter(); first = last = None; reply, think, own, usage, fin = [], [], {}, {}, None
    with urllib.request.urlopen(req, timeout=1800) as r:
        for line in r:
            line = line.decode().strip()
            if engine != "ollama":
                if not line.startswith("data:") or line == "data: [DONE]": continue
                line = line[5:]
            elif not line: continue
            d = json.loads(line)
            if "error" in d: raise RuntimeError(d["error"])
            if engine == "ollama":
                m = d.get("message", {}); c, th = m.get("content"), m.get("thinking")
                if d.get("done"): fin = d.get("done_reason"); own = {k: v for k, v in d.items() if k != "message"}; usage = {"prompt_tokens": d.get("prompt_eval_count"), "completion_tokens": d.get("eval_count")}
            else:
                ch = (d.get("choices") or [{}])[0]; m = ch.get("delta") or {}; c, th = m.get("content"), m.get("reasoning_content")
                fin = ch.get("finish_reason") or fin; usage = d.get("usage") or usage
                own.update({k: v for k, v in d.items() if k in ("timings", "strata", "stats", "usage")})
            if c or th:
                last = time.perf_counter(); first = first or last
                if c: reply.append(c)
                if th: think.append(th)
    return dict(ttft=first and first - t0, span=first and last - first, usage=usage, own=own, finish=fin, reply="".join(reply), thinking="".join(think))
def speeds(r, n_prompt):
    out = r["usage"].get("completion_tokens") or 0
    return dict(prefill=n_prompt / r["ttft"] if r["ttft"] else None, decode=(out - 1) / r["span"] if r["span"] and out > 1 else None)
def close(a, b): return bool(a and b) and max(a, b) / min(a, b) <= 1.05
def settled(rows, length):
    return len(rows) >= 2 and close(rows[-1]["decode"], rows[-2]["decode"]) and (length == 128 or close(rows[-1]["prefill"], rows[-2]["prefill"]))
def cell(engine, url, model, arm, set_, length, text, out, send=None):
    p = json.load(open(os.path.join(HERE, "prompts.json")))[f"{text}-{length}"] if send is None else {"text": "{NONCE}", "tokens": length}
    def one(i):
        r = (send or ask)(engine, url, model, p["text"].replace("{NONCE}", nonce(arm, set_, length, text, i)), OUT_TOKENS, set_)
        return {**speeds(r, p["tokens"]), **r}
    warm = []
    while len(warm) < MAX_WARM and not settled(warm, length): warm.append(one(len(warm)))
    score = [one(100 + i) for i in range(SCORED)]
    med = lambda k: statistics.median([s[k] for s in score if s[k]] or [0])
    row = dict(arm=arm, engine=engine, set=set_, length=length, text=text, warmups=len(warm), settled=settled(warm, length), first=warm[0],
               prefill=med("prefill"), decode=med("decode"), counts_off=any(abs((s["usage"].get("prompt_tokens") or 0) / p["tokens"] - 1) > .01 for s in score),
               short=any((s["usage"].get("completion_tokens") or 0) < OUT_TOKENS for s in score), warm=warm, scored=score, time=time.strftime("%FT%TZ", time.gmtime()))
    if out: open(out, "a").write(json.dumps(row) + "\n")
    return row
def main(a):
    if a[0] == "order": print(json.dumps(order(a[1], a[2])))
    elif a[0] == "cell":
        r = cell(*a[1:6], int(a[6]), a[7], a[8]); print({k: r[k] for k in ("arm", "set", "length", "text", "warmups", "settled", "prefill", "decode")})
    elif a[0] == "quality":
        for it in json.load(open(os.path.join(HERE, "quality_items.json"))):
            r = ask(a[1], a[2], a[3], it["prompt"], 1024, "off")
            open(a[5], "a").write(json.dumps(dict(arm=a[4], id=it["id"], reply=r["reply"], finish=r["finish"], thinking_chars=len(r["thinking"]))) + "\n")
    elif a[0] == "load":
        r = ask(a[1], a[2], a[3], "Name the capital of France in one word.", 16, "off")
        print(json.dumps(dict(reply=r["reply"], thinking_chars=len(r["thinking"]), finish=r["finish"], usage=r["usage"])))
    elif a[0] == "replies":
        done = {json.loads(l)["prompt"] for l in open(a[5]) if json.loads(l)["arm"] == a[4]} if os.path.exists(a[5]) else set()
        for k, p in json.load(open(os.path.join(HERE, "prompts.json"))).items():
            if k in done: continue
            r = ask(a[1], a[2], a[3], p["text"].replace("{NONCE}", nonce("replies", a[4], k)), OUT_TOKENS, "off")
            row = dict(arm=a[4], prompt=k, want=p["tokens"], prompt_tokens=r["usage"].get("prompt_tokens"), tokens=r["usage"].get("completion_tokens"), finish=r["finish"], thinking_chars=len(r["thinking"]), reply=r["reply"])
            open(a[5], "a").write(json.dumps(row, ensure_ascii=False) + "\n"); print({**row, "reply": r["reply"][:50]}, flush=True)
    elif a[0] == "selftest":
        def fake(seq):
            it = iter(seq)
            def send(*_):
                v = next(it); return dict(ttft=1024 / v[0], span=255 / v[1], usage=dict(prompt_tokens=1024, completion_tokens=256), own={}, finish="length", reply="", thinking="")
            return send
        run = lambda seq, n=1024: cell("llamacpp", "", "", "X", "off", n, "prose", None, fake(seq))
        flat = [(400, 30)] * 10
        r = run(flat); assert (r["warmups"], r["settled"]) == (2, True) and abs(r["decode"] - 30) < 1e-6
        r = run([(400, 20), (400, 26), (400, 29), (400, 30)] + flat); assert (r["warmups"], r["settled"]) == (4, True) and abs(r["first"]["decode"] - 20) < 1e-6
        r = run([(400, 10), (400, 20), (400, 30), (400, 40), (400, 50)] + flat); assert (r["warmups"], r["settled"]) == (5, False)
        r = run([(100, 30), (200, 30), (205, 30)] + flat); assert r["warmups"] == 3
        r = run([(100, 30), (200, 30)] + flat, 128); assert r["warmups"] == 2
        o = order("E3", "off"); assert sorted(o) == sorted((n, t) for n in LENGTHS for t in TEXTS) and o == order("E3", "off")
        ns = {nonce("E3", "off", 128, "prose", i) for i in list(range(5)) + list(range(100, 105))}; assert len(ns) == 10 and all(len(x) == 16 for x in ns)
        print("selftest ok: warm-up rule, order and fresh prefixes")
    else: sys.exit(__doc__)
if __name__ == "__main__": main(sys.argv[1:] or [""])
