"""Глава 1: цикл «агент — среда» на CartPole. Политика, вознаграждение, суммарное вознаграждение."""
import gymnasium as gym
import numpy as np


def mean_return(policy, episodes=20, seed=0):
    env = gym.make("CartPole-v1")
    rng = np.random.default_rng(seed)
    returns = []
    for ep in range(episodes):
        obs, info = env.reset(seed=seed + ep)
        total, done = 0.0, False
        while not done:
            action = policy(obs, rng)
            obs, reward, terminated, truncated, info = env.step(action)
            total += reward  # среда даёт +1 за каждый шаг, пока шест стоит
            done = terminated or truncated
        returns.append(total)
    env.close()
    return float(np.mean(returns))


def random_policy(obs, rng):
    return int(rng.integers(2))  # 0 — толкнуть влево, 1 — вправо


def rule_policy(obs, rng):
    angle, angular_velocity = obs[2], obs[3]
    return int(angle + angular_velocity > 0)  # толкаем туда, куда падает шест


print("случайная политика:", mean_return(random_policy))
print("правило «толкай вслед за шестом»:", mean_return(rule_policy))
