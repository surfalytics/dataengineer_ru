"""Глава 11: нормализуем наблюдения (среднее 0, стандартное отклонение 1) на ходу."""
import numpy as np
import gymnasium as gym


class RunningNorm:
    """Скользящее среднее и разброс по алгоритму Велфорда."""

    def __init__(self, size):
        self.n, self.mean, self.m2 = 0, np.zeros(size), np.zeros(size)

    def update(self, x):
        self.n += 1
        delta = x - self.mean
        self.mean += delta / self.n
        self.m2 += delta * (x - self.mean)

    def std(self):
        return np.sqrt(self.m2 / max(self.n - 1, 1)) + 1e-8

    def __call__(self, x):
        return (x - self.mean) / self.std()


env = gym.make("CartPole-v1")
env.action_space.seed(0)
norm = RunningNorm(4)
raw = []
obs, info = env.reset(seed=0)
for _ in range(2000):
    norm.update(obs)
    raw.append(obs)
    obs, r, terminated, truncated, info = env.step(env.action_space.sample())
    if terminated or truncated:
        obs, info = env.reset()

raw = np.array(raw)
scaled = np.array([norm(x) for x in raw])
np.set_printoptions(precision=2, suppress=True)
print("до:    среднее", raw.mean(axis=0), "std", raw.std(axis=0))
print("после: среднее", scaled.mean(axis=0), "std", scaled.std(axis=0))
