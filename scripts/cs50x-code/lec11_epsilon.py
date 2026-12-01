# Исследовать или использовать: три блюда в меню, оценки с шумом.
import random

TRUE_MEAN = [6.0, 8.0, 5.0]  # настоящая средняя оценка блюд (агент её не знает)


def rate(dish, rng):
    return rng.gauss(TRUE_MEAN[dish], 1.0)


def dinner_log(epsilon, visits=1000, seed=1):
    rng = random.Random(seed)
    value = [0.0, 0.0, 0.0]   # что агент думает о каждом блюде
    count = [0, 0, 0]
    total = 0.0
    for _ in range(visits):
        if rng.random() < epsilon:                 # исследуем: случайное блюдо
            dish = rng.randrange(3)
        else:                                      # используем: лучшее из известных
            dish = value.index(max(value))
        reward = rate(dish, rng)
        count[dish] += 1
        value[dish] += (reward - value[dish]) / count[dish]  # среднее по оценкам
        total += reward
    return count, total / visits


for eps in (0.0, 0.1):
    count, avg = dinner_log(eps)
    print(f"epsilon={eps}: заказы по блюдам {count}, средняя оценка {avg:.2f}")
