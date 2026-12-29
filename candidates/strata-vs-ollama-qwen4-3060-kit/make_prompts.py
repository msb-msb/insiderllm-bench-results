#!/usr/bin/env python3
"""make_prompts.py LLAMA_SERVER_URL: cuts source-prose.txt and source-code.txt so that the whole rendered prompt (chat template, thinking off,
16-digit prefix) is exactly 128, 1024, 4096 or 16384 tokens by llama.cpp's own tokenizer. Writes prompts.json. No text is generated."""
import json, sys, urllib.request
URL = sys.argv[1]
def post(path, b): return json.load(urllib.request.urlopen(urllib.request.Request(URL + path, json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=120))
def count(text):
    p = post("/apply-template", {"messages": [{"role": "user", "content": text.replace("{NONCE}", "4071936528104735")}], "chat_template_kwargs": {"enable_thinking": False}})["prompt"]
    return len(post("/tokenize", {"content": p, "add_special": False, "parse_special": True})["tokens"])
ASK = {"prose": "Continue this article in the same style. Write at least 600 words and don't summarise.", "code": "Continue this C++ file from where it stops. Write at least 100 more lines of code."}
out = {}
for kind in ("prose", "code"):
    src = open(f"source-{kind}.txt", encoding="utf-8").read()
    for want in (128, 1024, 4096, 16384):
        make = lambda n, pad="": "Request {NONCE}\n\n" + src[:n] + pad + "\n\n" + ASK[kind]
        lo, hi = 0, len(src)
        while lo < hi:                       # the most characters that don't go over
            mid = (lo + hi + 1) // 2
            lo, hi = (mid, hi) if count(make(mid)) <= want else (lo, mid - 1)
        found = next(((lo - back, " x" * k) for back in range(0, 80) for k in range(0, 4) if lo - back >= 0 and count(make(lo - back, " x" * k)) == want), None)
        assert found, (kind, want)              # cutting a few characters can change the count by more than one, so nearby cuts are tried
        lo, pad = found; c = want
        out[f"{kind}-{want}"] = {"tokens": c, "text": make(lo, pad)}
        print(kind, want, "ok", lo, "characters", f"+{len(pad)//2} filler" if pad else "")
json.dump(out, open("prompts.json", "w"), indent=1, ensure_ascii=False)
