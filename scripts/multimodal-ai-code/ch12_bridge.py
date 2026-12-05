"""Async upgrade bridge: проецируем старые embeddings (8 измерений) в новое пространство (12 измерений)."""
import numpy as np

rng = np.random.default_rng(12)
OLD_DIM, NEW_DIM = 8, 12

# Игрушечная «правда»: новая модель — это неизвестное нам преобразование старого пространства + шум
hidden = rng.normal(size=(OLD_DIM, NEW_DIM))
old = rng.normal(size=(300, OLD_DIM))
new = old @ hidden + rng.normal(scale=0.8, size=(300, NEW_DIM))

# Обучаем матрицу проекции на 200 парах тикетов, у которых есть оба embedding
train, test = slice(0, 200), slice(200, 300)
W, *_ = np.linalg.lstsq(old[train], new[train], rcond=None)


def cos(a, b):
    return (a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1))


proj = old[test] @ W
print(f"матрица проекции: {W.shape}")
print(f"cosine(проекция, настоящий новый embedding): {cos(proj, new[test]).mean():.3f}")
print(f"cosine без моста (случайная пара):         {cos(old[test] @ rng.normal(size=(OLD_DIM, NEW_DIM)), new[test]).mean():.3f}")
