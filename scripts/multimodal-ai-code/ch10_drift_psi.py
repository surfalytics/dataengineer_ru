"""Drift sensors: PSI по каждой modality отдельно. Mock-embeddings, фиксированный seed."""
import numpy as np

rng = np.random.default_rng(10)
DIM, N = 16, 4000


def distance_to_center(emb, center):
    return np.linalg.norm(emb - center, axis=1)


def psi(base, new, bins=10):
    """Population stability index: сумма (доля_новая - доля_базовая) * ln(новая / базовая) по корзинам."""
    edges = np.quantile(base, np.linspace(0, 1, bins + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    b = np.clip(np.histogram(base, edges)[0] / len(base), 1e-4, None)
    n = np.clip(np.histogram(new, edges)[0] / len(new), 1e-4, None)
    return float(np.sum((n - b) * np.log(n / b)))


def month(shift, share):
    """Доля share записей сдвинута на shift (в единицах sigma) по всем осям."""
    emb = rng.normal(0, 1, (N, DIM))
    moved = rng.random(N) < share
    emb[moved] += shift
    return emb


print(f"{'modality':<10}{'месяц 0':>9}{'месяц 1':>9}{'месяц 6':>9}")
for name, (s1, share1, s6) in {"video": (1.0, 0.15, 0.8), "audio": (0.0, 0.0, 0.0),
                                "ocr": (0.5, 0.10, 0.3), "telemetry": (0.0, 0.0, 0.0)}.items():
    train = rng.normal(0, 1, (N, DIM))            # распределение обучения
    center = train.mean(axis=0)
    base = distance_to_center(train, center)
    row = [psi(base, distance_to_center(rng.normal(0, 1, (N, DIM)), center)),   # новая выборка из того же распределения
           psi(base, distance_to_center(month(s1, share1), center)),
           psi(base, distance_to_center(month(s6, 1.0 if s6 else 0.0), center))]
    flag = "  <- ALERT (PSI > 0.25)" if row[2] > 0.25 else ""
    print(f"{name:<10}{row[0]:>9.3f}{row[1]:>9.3f}{row[2]:>9.3f}{flag}")
