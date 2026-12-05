"""Глава 10: список генераторов, которым нужен seed, и проверка двух одинаковых запусков."""
import random

import numpy as np
import torch


def seed_everything(seed):
    random.seed(seed)         # Python: replay buffer, свои выборки
    np.random.seed(seed)      # старый глобальный генератор NumPy
    torch.manual_seed(seed)   # веса и dropout в PyTorch
    return np.random.default_rng(seed)  # свой генератор для исследования (exploration)


def one_run(seed):
    rng = seed_everything(seed)
    return (round(random.random(), 4), round(float(rng.random()), 4), round(torch.rand(1).item(), 4))


print(one_run(0))
print(one_run(0))
print("запуски совпали:", one_run(0) == one_run(0))
