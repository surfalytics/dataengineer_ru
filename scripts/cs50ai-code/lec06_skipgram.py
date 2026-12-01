# Крошечный skip-gram (идея word2vec) на numpy: слово предсказывает соседей.
import numpy as np

rng = np.random.default_rng(0)

# Наш корпус: слова из одной «роли» стоят в одинаковом окружении.
MEALS, FOODS = ["breakfast", "lunch", "dinner"], ["eggs", "soup", "pasta"]
BOOKS = ["book", "novel", "memoir"]
sentences = []
for _ in range(60):
    sentences.append(f"for {rng.choice(MEALS)} he ate {rng.choice(FOODS)}".split())
    sentences.append(f"she read the {rng.choice(BOOKS)} at night".split())

vocab = sorted({w for s in sentences for w in s})
ix = {w: i for i, w in enumerate(vocab)}
V, D, WINDOW = len(vocab), 6, 2

# Пары (центральное слово, слово из контекста).
pairs = [(ix[s[i]], ix[s[j]]) for s in sentences for i in range(len(s))
         for j in range(max(0, i - WINDOW), min(len(s), i + WINDOW + 1)) if j != i]

W_in = rng.normal(0, 0.1, (V, D))     # векторы слов, их мы и ищем
W_out = rng.normal(0, 0.1, (D, V))    # веса выходного слоя
for epoch in range(40):
    for c, ctx in pairs:
        h = W_in[c]
        p = np.exp(h @ W_out)
        p /= p.sum()                   # softmax: вероятность каждого слова
        p[ctx] -= 1                    # градиент: «вероятность минус правда»
        grad_h = W_out @ p
        W_out -= 0.05 * np.outer(h, p)
        W_in[c] -= 0.05 * grad_h


def cos(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


for a, b in [("breakfast", "lunch"), ("book", "novel"), ("breakfast", "book")]:
    print(f"{a} - {b}: {cos(W_in[ix[a]], W_in[ix[b]]):.2f}")

near = sorted((w for w in vocab if w != "book"),
              key=lambda w: -cos(W_in[ix["book"]], W_in[ix[w]]))
print("ближайшие к book:", near[:3])
