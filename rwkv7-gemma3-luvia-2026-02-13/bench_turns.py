import urllib.request, time, json, sys

model = sys.argv[1] if len(sys.argv) > 1 else "rwkv7:2.9b"
turns = int(sys.argv[2]) if len(sys.argv) > 2 else 10

questions = [
    "What is beekeeping?",
    "What are Layens hives?",
    "How do you harvest honey?",
    "What is the newspaper method for combining colonies?",
    "How do you treat varroa mites naturally?",
    "What flowers are best for bees in California?",
    "How do you split a colony in spring?",
    "What is a swarm trap and how do you use one?",
    "How do you overwinter a hive in mild climates?",
    "Summarize everything we discussed about beekeeping.",
]

messages = []
print(f"\nModel: {model}")
print(f"{'Turn':<6} {'Tokens':<8} {'Time':>7} {'tok/s':>8}")
print("-" * 35)

for i in range(min(turns, len(questions))):
    messages.append({"role": "user", "content": questions[i]})
    data = json.dumps({"model": model, "messages": messages, "stream": False}).encode()
    req = urllib.request.Request("http://localhost:11434/api/chat",
        data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        d = json.loads(resp.read())
    msg = d.get("message", {}).get("content", "")
    messages.append({"role": "assistant", "content": msg})
    
    ev = d.get("eval_count", 0)
    dur = d.get("eval_duration", 1) / 1e9
    tps = ev / dur if dur > 0 else 0
    print(f"{i+1:<6} {ev:<8} {dur:>6.1f}s {tps:>7.1f}")

