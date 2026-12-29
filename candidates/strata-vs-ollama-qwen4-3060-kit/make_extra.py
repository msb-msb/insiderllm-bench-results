#!/usr/bin/env python3
"""make_extra.py LLAMA_SERVER_URL: writes extra_prompts.json. The 512-token sweep prompt (same prose source, same rules as make_prompts.py) and the
six sanity prompts D must match C on. Counts tokens only; no text is generated."""
import json, sys, urllib.request
URL = sys.argv[1]
def post(path, b): return json.load(urllib.request.urlopen(urllib.request.Request(URL + path, json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=120))
def count(text):
    p = post("/apply-template", {"messages": [{"role": "user", "content": text.replace("{NONCE}", "4071936528104735")}], "chat_template_kwargs": {"enable_thinking": False}})["prompt"]
    return len(post("/tokenize", {"content": p, "add_special": False, "parse_special": True})["tokens"])
src = open("source-prose.txt", encoding="utf-8").read(); ask = "Continue this article in the same style. Write at least 600 words and don't summarise."
make = lambda n, pad="": "Request {NONCE}\n\n" + src[:n] + pad + "\n\n" + ask
lo, hi = 0, len(src)
while lo < hi: mid = (lo + hi + 1) // 2; lo, hi = (mid, hi) if count(make(mid)) <= 512 else (lo, mid - 1)
n, pad = next((lo - b, " x" * k) for b in range(80) for k in range(4) if count(make(lo - b, " x" * k)) == 512)
sanity = ["What is 17 times 23? Reply with the number only.", "What is the capital of Australia? Reply with one word.", "What is the chemical symbol for sodium? Reply with the symbol only.",
          "What is the smallest prime number greater than 31? Reply with the number only.", "List the first five square numbers, starting at 1, separated by commas. Reply with the list only.",
          "In Python, what does len('strawberry') return? Reply with the number only."]
json.dump({"sweep-512": {"tokens": 512, "text": make(n, pad)}, "sanity": sanity}, open("extra_prompts.json", "w"), indent=1, ensure_ascii=False); print("ok", n, "characters", len(pad) // 2, "filler")
