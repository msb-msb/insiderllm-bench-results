import anthropic
import ollama

# USD per million tokens (input, output), Anthropic pricing page, 1 December 2026.
# Haiku 5.5's price is for prompts up to 100,000 tokens; above that it's $0.50 / $2.50.
PRICES = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}

# tier -> (model, effort). "local" runs on your own GPU through Ollama.
TIERS = {
    "local":    ("qwen3.5:9b", None),
    "simple":   ("claude-haiku-5-5", "low"),
    "standard": ("claude-sonnet-5-5", "medium"),
    "critical": ("claude-opus-5-5", "high"),
}
ORDER = ["local", "simple", "standard", "critical"]

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment


def ask(tier: str, prompt: str, max_tokens: int = 2048) -> tuple[str, float, bool]:
    """Run one prompt on one tier. Returns (answer, cost in USD, finished cleanly)."""
    model, effort = TIERS[tier]
    if tier == "local":
        r = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}], think=False)
        return r.message.content, 0.0, r.done_reason == "stop"
    r = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        output_config={"effort": effort},
        messages=[{"role": "user", "content": prompt}],
    )
    text = "".join(b.text for b in r.content if b.type == "text")
    price_in, price_out = PRICES[model]
    cost = (r.usage.input_tokens * price_in + r.usage.output_tokens * price_out) / 1_000_000
    return text, cost, r.stop_reason == "end_turn"


def route(prompt: str, start: str = "simple") -> str:
    """Start at a tier and move up one tier at a time if the answer comes back cut off or empty."""
    for tier in ORDER[ORDER.index(start):]:
        answer, cost, ok = ask(tier, prompt)
        print(f"[{tier}: {TIERS[tier][0]}, ${cost:.5f}]")
        if ok and answer.strip():
            return answer
    raise RuntimeError("no tier produced a complete answer")


if __name__ == "__main__":
    print(route("Is this valid JSON? Answer yes or no: {\"a\": 1,}", start="local"))
    print(route("In one sentence: what does a mutex do?", start="simple"))
    print(route("In two sentences: when is optimistic locking a bad idea?", start="standard"))
    print(route("In two sentences: what is the main risk of storing session tokens in localStorage?", start="critical"))
