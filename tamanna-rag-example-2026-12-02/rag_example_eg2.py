import ollama

EMBED_MODEL = "embeddinggemma-2"
CHAT_MODEL = "qwen3.5:9b"
NUM_CTX = 16384  # set it yourself: Ollama's default depends on your VRAM
TOP_K = 3

# Your documents, already split into chunks (a few hundred tokens each in real use).
chunks = [
    "The office router was replaced on 14 March. The new admin password is kept in the IT safe, not in this wiki.",
    "Expense claims over $500 need a manager's approval before they are submitted to finance.",
    "The staging server runs Ubuntu 24.04 and is backed up every night at 02:00 to the NAS in the server room.",
    "New starters get a laptop on day one; the request must reach IT at least five working days before the start date.",
]

SYSTEM = (
    "Answer using ONLY the provided context. If the context doesn't contain the answer, "
    "say: I don't have enough information in the provided documents to answer this."
)


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / ((sum(x * x for x in a) ** 0.5) * (sum(y * y for y in b) ** 0.5))


chunk_vectors = ollama.embed(model=EMBED_MODEL, input=chunks).embeddings


def ask(question):
    q_vector = ollama.embed(model=EMBED_MODEL, input=question).embeddings[0]
    ranked = sorted(zip(chunks, chunk_vectors), key=lambda cv: cosine(q_vector, cv[1]), reverse=True)
    context = "\n\n".join(chunk for chunk, _ in ranked[:TOP_K])
    reply = ollama.chat(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
        options={"num_ctx": NUM_CTX, "temperature": 0},
        think=False,
    )
    return reply.message.content


print(ask("When does the staging server get backed up?"))
print(ask("What is the Wi-Fi password for guests?"))
