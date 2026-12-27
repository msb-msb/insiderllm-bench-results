#!/usr/bin/env python3
"""Does Qwen 3.5 9B think when no thinking setting is given? Usage: think_check.py llamacpp|ollama BASE_URL OUT.jsonl"""
import json, sys, time, urllib.request
eng, base, out = sys.argv[1:4]
PROMPTS = {"tz": "What time zone is Tokyo in?",
           "fridge": "Give me one sentence on how a refrigerator works.",
           "math": "A shirt costs $40 after a 20% discount. What was the original price?"}
def post(path, body):
    r = urllib.request.Request(base + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=280))
def rec(**k):
    f.write(json.dumps(k) + "\n"); f.flush()
    print(k["arm"], k["prompt"], "| thinking chars", k["thinking_chars"], "| answer chars", k["answer_chars"], "| tokens", k["tokens"], "| finish", k["finish"])
f = open(out, "w")
if eng == "llamacpp":
    for arm, kw in [("unset", None), ("false", False), ("true", True)]:
        b = {"messages": [{"role": "user", "content": PROMPTS["tz"]}]}
        if kw is not None: b["chat_template_kwargs"] = {"enable_thinking": kw}
        print("rendered prompt,", arm, repr(post("/apply-template", b)["prompt"]))
jobs = [("unset", p, PROMPTS[p]) for p in PROMPTS] + [("false", p, PROMPTS[p]) for p in PROMPTS]
jobs += [("unset+/no_think in message", "tz", PROMPTS["tz"] + " /no_think")]
for arm, p, text in jobs:
    msg = [{"role": "user", "content": text}]
    if eng == "llamacpp":
        b = {"messages": msg, "max_tokens": 6000}
        if arm == "false": b["chat_template_kwargs"] = {"enable_thinking": False}
        d = post("/v1/chat/completions", b); c = d["choices"][0]; m = c["message"]
        th, an, tok, fin = m.get("reasoning_content") or "", m.get("content") or "", d["usage"]["completion_tokens"], c["finish_reason"]
    else:
        b = {"model": "qwen3.5:9b", "messages": msg, "stream": False, "options": {"num_predict": 6000, "num_ctx": 8192}}
        if arm == "false": b["think"] = False
        d = post("/api/chat", b); m = d["message"]
        th, an, tok, fin = m.get("thinking") or "", m.get("content") or "", d["eval_count"], d["done_reason"]
    rec(engine=eng, arm=arm, prompt=p, request=b, thinking_chars=len(th), answer_chars=len(an), tokens=tok, finish=fin, thinking=th, answer=an)
