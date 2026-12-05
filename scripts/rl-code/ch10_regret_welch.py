"""Глава 10: regret и сравнение двух алгоритмов по нескольким seed."""
import numpy as np

MEANS = np.array([0.2, 0.5, 0.8, 0.6, 0.3])  # средние вознаграждения 5 рук бандита


def run(eps, seed, steps=500):
    """Один полный запуск epsilon-greedy. Возвращает regret за весь запуск."""
    rng = np.random.default_rng(seed)
    q, n, regret = np.zeros(5), np.zeros(5), 0.0
    for _ in range(steps):
        a = int(rng.integers(5)) if rng.random() < eps else int(q.argmax())
        r = rng.normal(MEANS[a], 1.0)
        n[a] += 1
        q[a] += (r - q[a]) / n[a]
        regret += MEANS.max() - MEANS[a]  # сколько потеряли против лучшей руки
    return regret


def welch(a, b):
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    t = (a.mean() - b.mean()) / np.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    return t, df


def permutation_p(a, b, rounds=5000, seed=0):
    rng = np.random.default_rng(seed)
    pool, observed, hits = np.concatenate([a, b]), abs(a.mean() - b.mean()), 0
    for _ in range(rounds):
        rng.shuffle(pool)
        hits += abs(pool[:len(a)].mean() - pool[len(a):].mean()) >= observed
    return hits / rounds


def sample(eps, n, offset):
    return np.array([run(eps, offset + i) for i in range(n)])


for n in (3, 10, 30):
    a, b = sample(0.10, n, 0), sample(0.0, n, 1000)
    t, df = welch(a, b)
    print(f"n={n:2d}: regret A={a.mean():6.1f}  B={b.mean():6.1f}  t={t:5.2f}  df={df:5.1f}  p(перестановки)={permutation_p(a, b):.3f}")

# Пилотный запуск: оцениваем разброс и считаем нужное число запусков (уровень 0,05, мощность 0,8)
pilot_a, pilot_b = sample(0.10, 5, 5000), sample(0.0, 5, 6000)
sigma = np.sqrt((pilot_a.var(ddof=1) + pilot_b.var(ddof=1)) / 2)
delta = abs(pilot_a.mean() - pilot_b.mean())
need = 2 * (1.96 + 0.84) ** 2 * sigma ** 2 / delta ** 2
print(f"пилот: sigma={sigma:.1f}, разница средних={delta:.1f}, нужно запусков на алгоритм: {int(np.ceil(need))}")
