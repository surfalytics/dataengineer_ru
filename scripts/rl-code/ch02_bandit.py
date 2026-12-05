import numpy as np

P = np.array([0.40, 0.05])      # шанс клика: красная и зелёная кнопка
STEPS, RUNS = 250, 1000


def pick(rule, r_avg, n, t, rng, eps):
    if rule == "eps":                          # ε-greedy: иногда случайное действие
        if rng.random() < eps:
            return int(rng.integers(2))
    elif rule == "softmax":                    # softmax, температура падает со временем
        tau = 1 / (1 + 0.1 * t)
        w = np.exp((r_avg - r_avg.max()) / tau)
        return int(rng.choice(2, p=w / w.sum()))
    elif rule == "ucb":                        # бонус за редко выбираемые действия
        if n.min() == 0:
            return int(np.argmin(n))
        return int(np.argmax(r_avg + np.sqrt(np.log(t + 1) / n)))
    if r_avg[0] == r_avg[1]:                   # жадный выбор, при ничьей — случайно
        return int(rng.integers(2))
    return int(np.argmax(r_avg))


def run(rule, eps=0.1, seed=0):
    rng = np.random.default_rng(seed)
    best = np.zeros(STEPS)
    for _ in range(RUNS):
        r_avg, n = np.zeros(2), np.zeros(2)
        for t in range(STEPS):
            a = pick(rule, r_avg, n, t, rng, eps)
            r = float(rng.random() < P[a])     # среда: клик с шансом P[a]
            n[a] += 1
            r_avg[a] += (r - r_avg[a]) / n[a]  # онлайн-среднее
            best[t] += (a == 0)                # 0 — красная, лучшая кнопка
    return best / RUNS


for name, rule, eps in [("eps=1.0", "eps", 1.0), ("eps=0.5", "eps", 0.5),
                        ("eps=0.1", "eps", 0.1), ("softmax", "softmax", 0),
                        ("ucb", "ucb", 0)]:
    b = run(rule, eps)
    print(f"{name:8s} шаг 10: {b[9]:.2f}  шаг 50: {b[49]:.2f}  шаги 200-250: {b[-50:].mean():.2f}")
print("теория для eps-greedy на пределе: (2 - eps) / 2 =", [(2 - e) / 2 for e in (1.0, 0.5, 0.1)])
