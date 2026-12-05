"""Вектора и поиск: сжатие (Matryoshka, binary), IVF и три стадии retrieval на 20 000 векторах."""
import numpy as np
from sklearn.cluster import KMeans

rng = np.random.default_rng(42)
N, D, K = 20_000, 128, 10
# Учебный «Matryoshka»: первые измерения несут больше информации (больший разброс)
scale = 1 / (1 + np.arange(D) / 10)
centers = rng.normal(size=(50, D)) * scale
X = centers[rng.integers(0, 50, N)] + rng.normal(size=(N, D)) * scale * 0.35
X /= np.linalg.norm(X, axis=1, keepdims=True)
queries = X[rng.choice(N, 200, replace=False)] + rng.normal(size=(200, D)) * scale * 0.05
queries /= np.linalg.norm(queries, axis=1, keepdims=True)
price = rng.integers(10, 200, N)
in_stock = rng.random(N) < 0.8


def top(scores, k=K):
    return np.argsort(-scores, axis=1, kind="stable")[:, :k]


def recall(found, truth):
    return float(np.mean([len(set(f) & set(t)) / len(t) for f, t in zip(found, truth)]))


truth = top(queries @ X.T)
print("1. Matryoshka: обрезаем вектор")
for dims in (128, 64, 32, 16):
    Xt, qt = X[:, :dims], queries[:, :dims]
    cand_t = top(qt @ Xt.T, 100)  # быстрый отбор 100 кандидатов по обрезанным векторам
    rr = np.array([c[np.argsort(-(X[c] @ q))[:K]] for c, q in zip(cand_t, queries)])
    print(f"   {dims:3d} измерений ({dims * 4} байт): recall@10 после rerank = {recall(rr, truth):.2f}")

print("2. Binary quantization: один бит на число (берём первые 64 измерения)")
H = 64
bits = np.packbits(X[:, :H] > 0, axis=1)
qbits = np.packbits(queries[:, :H] > 0, axis=1)
ham = np.array([np.unpackbits(bits ^ q, axis=1).sum(axis=1) for q in qbits])
print(f"   {H * 4} байт -> {bits.shape[1]} байт ({H * 4 // bits.shape[1]}x меньше)")
print(f"   recall@10 по одним битам: {recall(top(-ham.astype(float)), truth):.2f}")
for n_cand in (100, 500, 2000):
    cand = np.argsort(ham, axis=1, kind="stable")[:, :n_cand]
    rerank = np.array([c[np.argsort(-(X[c] @ q))[:K]] for c, q in zip(cand, queries)])
    print(f"   биты (top-{n_cand}) + rerank полным вектором: {recall(rerank, truth):.2f}")

print("3. IVF: 64 кластера, ищем только в nprobe ближайших")
km = KMeans(64, n_init=1, random_state=0).fit(X)
assign = km.labels_
cs = queries @ km.cluster_centers_.T
for nprobe in (1, 4, 16):
    found, scanned = [], []
    for q, c in zip(queries, cs):
        ids = np.flatnonzero(np.isin(assign, np.argsort(-c)[:nprobe]))
        found.append(ids[np.argsort(-(X[ids] @ q))[:K]])
        scanned.append(len(ids) / N)
    print(f"   nprobe={nprobe:2d}: recall@10 = {recall(found, truth):.2f}, просмотрено {np.mean(scanned):.0%} векторов")

print("4. Три стадии для запроса «в наличии, дешевле $100»")
q = queries[0]
mask = in_stock & (price < 100)
ids = np.flatnonzero(mask)
print(f"   всего {N} -> после фильтра метаданных {len(ids)}")
near = ids[np.argsort(-(X[ids] @ q))[:100]]
print(f"   -> после ANN (top-100) {len(near)}")
final = near[np.argsort(-(X[near] @ q))[:K]]
print(f"   -> после rerank {len(final)}; все в наличии и дешевле $100: {bool(np.all(mask[final]))}")
