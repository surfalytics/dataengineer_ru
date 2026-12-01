"""Задача коммивояжёра: соседний маршрут = переворот куска пути (замена двух рёбер)."""
import itertools
import math
import random


def make_cities(n, seed):
    rng = random.Random(seed)
    return [(rng.randint(0, 100), rng.randint(0, 100)) for _ in range(n)]


def length(cities, route):
    n = len(route)
    return sum(math.dist(cities[route[i]], cities[route[(i + 1) % n]]) for i in range(n))


def random_neighbor(route, rng):
    i, j = sorted(rng.sample(range(1, len(route)), 2))
    return route[:i] + route[i:j + 1][::-1] + route[j + 1:]      # меняем два ребра


def hill_climb(cities, route, rng, steps):
    for _ in range(steps):
        n = random_neighbor(route, rng)
        if length(cities, n) < length(cities, route):
            route = n
    return route


def anneal(cities, route, rng, steps, start_temp):
    for t in range(1, steps + 1):
        temperature = start_temp * (1 - t / (steps + 1))
        n = random_neighbor(route, rng)
        delta = length(cities, route) - length(cities, n)       # > 0, если сосед короче
        if delta > 0 or rng.random() < math.exp(delta / temperature):
            route = n
    return route


# 1. 10 городов: точный перебор возможен. Первый город фиксируем: 9! = 362 880 порядков.
cities = make_cities(10, seed=5)
optimum = min(length(cities, (0,) + p) for p in itertools.permutations(range(1, 10)))
r = random.Random(0)
start = [0] + r.sample(range(1, 10), 9)
print("10 городов. Случайный маршрут:", round(length(cities, start), 1))
print("  hill climbing:", round(length(cities, hill_climb(cities, start, r, 2000)), 1))
print("  отжиг:        ", round(length(cities, anneal(cities, start, r, 6000, 30)), 1))
print("  точный перебор:", round(optimum, 1), "(всего маршрутов без фиксации:", math.factorial(10), ")")

# 2. 40 городов: перебрать нельзя (39! маршрутов). Сравниваем два метода на 10 запусках.
cities = make_cities(40, seed=9)
hc, sa = [], []
for seed in range(10):
    r = random.Random(seed)
    start = [0] + r.sample(range(1, 40), 39)
    hc.append(length(cities, hill_climb(cities, start, r, 40000)))
    sa.append(length(cities, anneal(cities, start, r, 40000, 10)))
print("40 городов, 10 запусков, длина маршрута:")
print(f"  hill climbing: среднее {sum(hc) / 10:.0f}, лучший {min(hc):.0f}")
print(f"  отжиг:         среднее {sum(sa) / 10:.0f}, лучший {min(sa):.0f}")
