# k-means с нуля: назначаем точки, двигаем центры, повторяем до покоя
import numpy as np

rng = np.random.default_rng(0)
points = np.vstack([rng.normal(c, 0.6, size=(30, 2)) for c in [(0, 0), (5, 0), (2.5, 4)]])


def kmeans(points, k, seed):
    r = np.random.default_rng(seed)
    centers = points[r.choice(len(points), k, replace=False)]   # случайный старт
    labels = None
    for step in range(1, 100):
        dist = np.linalg.norm(points[:, None, :] - centers[None, :, :], axis=2)
        new_labels = dist.argmin(axis=1)                         # ближайший центр
        if labels is not None and (new_labels == labels).all():
            break                                                # никто не сменил кластер
        labels = new_labels
        centers = np.array([points[labels == j].mean(axis=0) if (labels == j).any() else centers[j]
                            for j in range(k)])                  # центр в среднем своих точек
    cost = float(((points - centers[labels]) ** 2).sum())
    return centers, labels, step, cost


centers, labels, step, cost = kmeans(points, 3, seed=0)
print("шагов до покоя:", step)
print("центры:", np.round(centers, 2).tolist())
print("размеры кластеров:", np.bincount(labels).tolist())
print("сумма квадратов расстояний до центров по разным стартам:")
for seed in range(6):
    print(f"  старт {seed}: {kmeans(points, 3, seed)[3]:.1f}")
