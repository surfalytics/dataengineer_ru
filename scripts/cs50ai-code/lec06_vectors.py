# One-hot против распределённых векторов. Векторы справа заданы вручную.
import numpy as np


def cos(a, b):
    """Косинусное сходство: 1 — одно направление, 0 — ничего общего."""
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


words = ["wrote", "authored", "book", "novel", "lunch"]
one_hot = {w: np.eye(len(words))[i] for i, w in enumerate(words)}
print("one-hot, wrote и authored:", cos(one_hot["wrote"], one_hot["authored"]))
print("one-hot, book и novel:   ", cos(one_hot["book"], one_hot["novel"]))

# Наш пример: три измерения «писать», «текст», «еда», числа придуманы.
dense = {
    "wrote": np.array([0.9, 0.1, 0.0]),
    "authored": np.array([0.8, 0.2, 0.0]),
    "book": np.array([0.1, 0.9, 0.0]),
    "novel": np.array([0.2, 0.8, 0.0]),
    "lunch": np.array([0.0, 0.0, 1.0]),
}
print("dense, wrote и authored:", round(cos(dense["wrote"], dense["authored"]), 3))
print("dense, book и novel:    ", round(cos(dense["book"], dense["novel"]), 3))
print("dense, book и lunch:    ", round(cos(dense["book"], dense["lunch"]), 3))

# Аналогия king - man + woman: измерения «власть», «мужской», «человек».
vec = {
    "king": np.array([1.0, 1.0, 1.0]),
    "queen": np.array([1.0, -1.0, 1.0]),
    "man": np.array([0.0, 1.0, 1.0]),
    "woman": np.array([0.0, -1.0, 1.0]),
    "castle": np.array([1.0, 0.0, 0.0]),
}
target = vec["king"] - vec["man"] + vec["woman"]
rest = {w: v for w, v in vec.items() if w not in ("king", "man", "woman")}
best = max(rest, key=lambda w: cos(target, rest[w]))
print("king - man + woman =", target, "-> ближайшее слово:", best)
