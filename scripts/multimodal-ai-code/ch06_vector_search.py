"""Глава 6: векторный поиск на mock-embeddings. Точный поиск, приближённый поиск (IVF), гибридный запрос."""
import hashlib
import numpy as np
from sklearn.cluster import KMeans

DIM = 64


def word_vec(word):
    seed = int.from_bytes(hashlib.sha256(word.encode()).digest()[:4], "big")
    return np.random.default_rng(seed).normal(size=DIM)


def embed(text):  # mock: сумма случайных векторов слов, общие слова дают близкие векторы
    v = sum(word_vec(w) for w in text.lower().split())
    return v / np.linalg.norm(v)


rng = np.random.default_rng(7)
faults = ["packet loss on tower", "antenna alignment issue", "router firmware update failed",
          "signal degradation near station", "frequent disconnections router", "power outage repeater"]
noise = [f"w{i}" for i in range(40)]
rows = []
for i in range(3000):
    text = f"{rng.choice(faults)} {rng.choice(noise)} {rng.choice(noise)}"
    rows.append((i, text, int(rng.choice([11, 12, 14])), int(rng.integers(0, 90))))
E = np.array([embed(r[1]) for r in rows])
zone = np.array([r[2] for r in rows])
age = np.array([r[3] for r in rows])  # возраст инцидента в днях

# 1. Точный поиск (KNN) и приближённый (IVF: ищем только в nprobe ближайших кластерах)
km = KMeans(n_clusters=32, n_init=1, random_state=0).fit(E)
queries = np.array([embed(f"{f} {n}") for f in faults for n in noise[:8]])
for nprobe in (1, 3, 8):
    hits, scanned = 0, 0
    for q in queries:
        exact = set(np.argsort(-(E @ q))[:5])
        near = np.argsort(-(km.cluster_centers_ @ q))[:nprobe]
        cand = np.where(np.isin(km.labels_, near))[0]
        approx = set(cand[np.argsort(-(E[cand] @ q))[:5]])
        hits += len(exact & approx)
        scanned += len(cand) / len(E)
    print(f"nprobe={nprobe}: recall@5={hits / (5 * len(queries)):.2f}, просмотрено {scanned / len(queries):.0%} векторов")

# 2. Гибридный запрос: «похоже на packet loss, но только Zone 14 и последние 30 дней»
q = embed("packet loss on tower")
score = E @ q
mask = (zone == 14) & (age <= 30)
pre = np.where(mask)[0][np.argsort(-score[mask])[:10]]  # сначала фильтр, потом поиск
top = np.argsort(-score)[:10]
post = [i for i in top if mask[i]]  # сначала поиск top-10, потом фильтр
print("pre-filter:", len(pre), "результатов; post-filter:", len(post), "результатов")
print("лучший:", rows[pre[0]][1], "| zone", rows[pre[0]][2], "| день", rows[pre[0]][3], "| score", round(float(score[pre[0]]), 2))
