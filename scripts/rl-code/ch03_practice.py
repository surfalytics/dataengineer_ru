"""Глава 3: решения заданий практики и числовой пример TD-обновления."""
# Пример из текста: одно TD-обновление ценности состояния
V_s, V_next, r, gamma, alpha = 0.5, 0.8, 1.0, 0.9, 0.1
target = r + gamma * V_next
delta = target - V_s
print(f"TD-пример: цель = {target:.2f}, delta = {delta:.2f}, новая V(s) = {V_s + alpha * delta:.3f}")

# Задание 1: одно и то же событие для Q-learning и SARSA
q_sa, r, gamma, alpha = 2.0, -1.0, 1.0, 0.5
q_next = [1.0, 3.0]   # оценки двух действий в следующем состоянии
a_next = 0            # политика (epsilon-greedy) случайно выбрала действие 0
for name, nxt in (("Q-learning", max(q_next)), ("SARSA", q_next[a_next])):
    delta = r + gamma * nxt - q_sa
    print(f"{name}: delta = {delta:.1f}, новое Q = {q_sa + alpha * delta:.1f}")

# Задание 2: двухшаговая цель
rewards, gamma, alpha, q_sa, q_s2a2 = [-1.0, -1.0], 0.9, 0.5, -4.0, -10.0
G = rewards[0] + gamma * rewards[1] + gamma ** 2 * q_s2a2
print(f"G = {G:.1f}, новое Q = {q_sa + alpha * (G - q_sa):.1f}")

# Задание 3: след приемлемости на цепочке 0 -> 1 -> 2 -> цель, вознаграждение 1 в конце
for lam in (0.0, 0.5, 1.0):
    V, z, gamma, alpha = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0], 1.0, 0.5
    for s, r, v_next in ((0, 0.0, lambda: V[1]), (1, 0.0, lambda: V[2]), (2, 1.0, lambda: 0.0)):
        delta = r + gamma * v_next() - V[s]
        z[s] += 1.0
        for i in range(3):
            V[i] += alpha * delta * z[i]
            z[i] *= gamma * lam
    print(f"lambda = {lam}: V = {[round(v, 3) for v in V]}")
