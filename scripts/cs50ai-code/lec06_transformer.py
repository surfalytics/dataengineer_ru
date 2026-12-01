# Самовнимание: все слова считаются разом, но порядок без позиций теряется.
import numpy as np

rng = np.random.default_rng(3)
D = 8
emb = {w: rng.normal(0, 1, D) for w in ["holmes", "gave", "book", "watson"]}


def positions(n, d):
    """Позиционное кодирование: свой вектор для каждой позиции (синусы и косинусы)."""
    pos = np.arange(n)[:, None]
    freq = 1 / 10000 ** (np.arange(0, d, 2) / d)
    pe = np.zeros((n, d))
    pe[:, 0::2], pe[:, 1::2] = np.sin(pos * freq), np.cos(pos * freq)
    return pe


def self_attention(X):
    """Каждое слово смотрит на все слова. Одна матричная операция, без цикла по словам."""
    scores = X @ X.T / np.sqrt(X.shape[1])
    w = np.exp(scores) / np.exp(scores).sum(axis=1, keepdims=True)
    return w @ X


a = ["holmes", "gave", "book", "watson"]       # Холмс отдал книгу Ватсону
b = ["watson", "gave", "book", "holmes"]       # Ватсон отдал книгу Холмсу
for use_pos in (False, True):
    out = {}
    for name, s in (("a", a), ("b", b)):
        X = np.array([emb[w] for w in s])
        if use_pos:
            X = X + positions(len(s), D)
        out[name] = self_attention(X)[s.index("gave")]
    same = np.allclose(out["a"], out["b"])
    print(f"позиции {'есть' if use_pos else 'нет '}: "
          f"вектор слова gave одинаков в обеих фразах: {same}")
