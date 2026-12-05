"""Глава 4: почему нужен experience replay. Соседние шаги похожи, случайная выборка — нет."""
import gymnasium as gym
import numpy as np

rng = np.random.default_rng(0)
env = gym.make("CartPole-v1")
angles, episode_id = [], []
obs, _ = env.reset(seed=0)
ep = 0
while len(angles) < 5_000:
    angles.append(obs[2])  # угол шеста
    episode_id.append(ep)
    obs, r, term, trunc, _ = env.step(int(rng.integers(2)))
    if term or trunc:
        obs, _ = env.reset()
        ep += 1
angles, episode_id = np.array(angles), np.array(episode_id)

# 1. Соседние шаги: корреляция угла на шаге t и на шаге t+1
print("корреляция соседних шагов:", round(float(np.corrcoef(angles[:-1], angles[1:])[0, 1]), 2))

# 2. Случайные пары из буфера
i, j = rng.integers(0, len(angles), 5_000), rng.integers(0, len(angles), 5_000)
print("корреляция случайных пар: ", round(float(np.corrcoef(angles[i], angles[j])[0, 1]), 2))

# 3. Из скольких эпизодов состоит пакет из 32 примеров
last = len(angles) - 32
print("эпизодов в пакете из 32 подряд:", len(set(episode_id[last:last + 32])))
print("эпизодов в случайном пакете из 32:", len(set(episode_id[rng.choice(len(angles), 32, replace=False)])))
