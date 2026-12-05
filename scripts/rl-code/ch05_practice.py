"""Глава 5: решения заданий практики."""
import numpy as np


def softmax(z):
    e = np.exp(z - z.max())
    return e / e.sum()


# Задание 1: один шаг REINFORCE для softmax-политики
theta = np.array([[0.5, 0.0], [0.0, 0.5]])  # строка = действие, столбец = признак
s = np.array([1.0, 2.0])
a, G, alpha = 0, 2.0, 0.1
pi = softmax(theta @ s)
score = -np.outer(pi, s)
score[a] += s                               # (1[a=b] - pi_b) * s
new_theta = theta + alpha * G * score
print("pi до:", np.round(pi, 3), " после:", np.round(softmax(new_theta @ s), 3))

# Задание 2: какой baseline даёт наименьший разброс градиента
p1 = 0.5
mean_return = {0: 100.0, 1: 105.0}
for b in (0, 50, 100, 102.5, 120):
    rng = np.random.default_rng(0)
    a = (rng.random(20000) < p1).astype(int)
    g = np.where(a == 1, 105.0, 100.0) + rng.normal(0, 5, 20000)
    est = (g - b) * np.where(a == 1, 1 - p1, -p1)
    print(f"baseline = {b:5}: std = {est.std():6.2f}")

# Задание 3: шаг actor-critic
theta = np.zeros((2, 2))
s = np.array([1.0, 0.0])
a, r, gamma, alpha = 1, 1.0, 0.9, 0.5
v_s, v_next = 2.0, 2.5
delta = r + gamma * v_next - v_s
pi = softmax(theta @ s)
score = -np.outer(pi, s)
score[a] += s
new_theta = theta + alpha * delta * score
print("delta =", round(delta, 2), " pi(a) до:", round(float(pi[a]), 3), " после:", round(float(softmax(new_theta @ s)[a]), 3))
