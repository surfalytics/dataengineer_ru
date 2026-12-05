import math
import random
import statistics


def estimate_slope(rng, n_points, noise):
    """Данные: y = exp(2x) + шум. Оцениваем наклон k в модели y = k * exp(2x) + b."""
    xs = [2.5 * i / (n_points - 1) for i in range(n_points)]
    f = [math.exp(2 * x) for x in xs]
    ys = [v + rng.gauss(0, noise) for v in f]
    mean_f, mean_y = sum(f) / n_points, sum(ys) / n_points
    cov = sum((a - mean_f) * (b - mean_y) for a, b in zip(f, ys))
    var = sum((a - mean_f) ** 2 for a in f)
    return cov / var


cases = {
    "мало данных, сильный шум": (100, 25.0),
    "много данных, сильный шум": (1000, 25.0),
    "мало данных, слабый шум": (100, 1.0),
}
rng = random.Random(10)
for name, (n_points, noise) in cases.items():
    estimates = [estimate_slope(rng, n_points, noise) for _ in range(300)]
    spread = statistics.stdev(estimates)
    print(f"{name:27} точек={n_points:4} шум={noise:4}  разброс оценки={spread:.4f}")
