"""Глава 6: решения заданий практики."""
import numpy as np

# Задание 1: importance sampling для логов двух действий
actions = ["A"] * 6 + ["B"] * 4                  # лог: что делала поведенческая политика
reward = {"A": 10, "B": 2}
beta = {"A": 0.5, "B": 0.5}                      # поведенческая политика
pi = {"A": 0.9, "B": 0.1}                        # целевая политика
plain = np.mean([reward[a] for a in actions])
weighted = np.mean([pi[a] / beta[a] * reward[a] for a in actions])
true_value = sum(pi[a] * reward[a] for a in pi)
print("без поправки:", round(float(plain), 2), "с поправкой:", round(float(weighted), 2), "точно:", true_value)

# Задание 2: обрезанная цель PPO
def ppo_objective(r, adv, eps=0.2):
    return min(r * adv, float(np.clip(r, 1 - eps, 1 + eps)) * adv)

for r, adv in [(1.4, 2), (1.4, -2), (0.6, 2), (0.6, -2)]:
    print(f"r={r}, A={adv}: {ppo_objective(r, adv):.2f}")

# Задание 3: цель TD3 и мягкое обновление целевой сети
reward_t, gamma, q1, q2 = 1.0, 0.9, 5.0, 4.2
print("цель DDPG:", reward_t + gamma * q1, "цель TD3:", reward_t + gamma * min(q1, q2))
theta, target, tau = 1.0, 0.0, 0.1
for step in range(3):
    target = tau * theta + (1 - tau) * target
    print(f"шаг {step + 1}: целевой вес {target:.3f}")
