# Record-only helper (not on the page): the page script's chunks and cosine ranking, for both embedders.
import ast

import ollama

tree = ast.parse(open("rag_example.py").read())
chunks = next(
    ast.literal_eval(n.value)
    for n in tree.body
    if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "chunks"
)


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / ((sum(x * x for x in a) ** 0.5) * (sum(y * y for y in b) ** 0.5))


for m in ["embeddinggemma", "embeddinggemma-2"]:
    cv = ollama.embed(model=m, input=chunks).embeddings
    print(m, "dims", len(cv[0]))
    for q in ["When does the staging server get backed up?", "What is the Wi-Fi password for guests?"]:
        qv = ollama.embed(model=m, input=q).embeddings[0]
        r = sorted(((cosine(qv, v), i) for i, v in enumerate(cv)), reverse=True)
        print("  ", q, [(i, round(s, 3)) for s, i in r])
