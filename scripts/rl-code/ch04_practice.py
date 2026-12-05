"""Глава 4: решения заданий практики."""
import numpy as np

# Задание 1: цель DQN y = r + gamma * max Q_target(s'), на конце эпизода y = r
gamma = 0.9
r = np.array([1.0, 1.0, 1.0])
done = np.array([0.0, 0.0, 1.0])
q_target_next = np.array([[2.0, 3.0], [0.0, 1.0], [5.0, 5.0]])
y = r + gamma * (1 - done) * q_target_next.max(axis=1)
print("цели y:", y.tolist())
q_online = np.array([2.0, 1.5, 0.5])
print("MSE:", round(float(np.mean((y - q_online) ** 2)), 4))

# Задание 2: вероятности выбора для prioritized replay
td = np.array([0.5, 0.5, 1.0, 2.0])
p = td / td.sum()
print("вероятности:", p.round(3).tolist())
print("во сколько раз чаще равномерной выборки:", (p * len(td)).round(2).tolist())

# Задание 3: dueling собирает Q из V и преимуществ
v = 3.0
adv = np.array([2.0, 0.0, -2.0])
q = v + adv - adv.mean()
print("Q:", q.tolist())
print("A = Q - V(среднее Q):", (q - q.mean()).tolist())
