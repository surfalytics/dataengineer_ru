"""Hill climbing: где поставить две больницы, чтобы дома были ближе к ним."""
import itertools
import random

W, H = 10, 6                                   # карта 10 x 6 клеток
HOUSES = [(0, 0), (1, 5), (4, 2), (5, 3), (9, 0), (9, 4)]
CELLS = [(x, y) for x in range(W) for y in range(H)]


def cost(hospitals):
    """Сумма манхэттенских расстояний от каждого дома до ближайшей больницы."""
    return sum(min(abs(x - a) + abs(y - b) for a, b in hospitals) for x, y in HOUSES)


def neighbors(hospitals):
    """Сосед: одна больница сдвинута на клетку вверх, вниз, влево или вправо."""
    result = []
    for i in range(len(hospitals)):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x, y = hospitals[i][0] + dx, hospitals[i][1] + dy
            new = list(hospitals)
            new[i] = (x, y)
            if 0 <= x < W and 0 <= y < H and len(set(new)) == len(new):
                result.append(tuple(new))
    return result


def hill_climb(start, mode="steepest", rng=None):
    """Идём к лучшему соседу, пока такой есть. Возвращаем путь по стоимости."""
    current = start
    path = [cost(current)]
    while True:
        better = [n for n in neighbors(current) if cost(n) < cost(current)]
        if not better:
            return current, path
        if mode == "steepest":            # самый лучший сосед
            current = min(better, key=cost)
        elif mode == "stochastic":        # случайный из лучших
            current = rng.choice(better)
        else:                             # first-choice: первый лучший
            current = better[0]
        path.append(cost(current))


rng = random.Random(1)
start = tuple(rng.sample(CELLS, 2))
final, path = hill_climb(start)
print("старт:", start, "стоимость пути по шагам:", path)
print("остановились в:", final, "стоимость", cost(final))

best = min(itertools.combinations(CELLS, 2), key=cost)
print("лучшее решение перебором:", best, "стоимость", cost(best))

# random-restart: 20 запусков из случайных состояний
rng = random.Random(7)
finals = []
for _ in range(20):
    s = tuple(rng.sample(CELLS, 2))
    finals.append(cost(hill_climb(s)[0]))
print("20 запусков:", finals)
print("лучший из 20:", min(finals))

# сравнение вариантов на 200 запусках
for mode in ("steepest", "stochastic", "first-choice"):
    rng = random.Random(3)
    res = [cost(hill_climb(tuple(rng.sample(CELLS, 2)), mode, rng)[0]) for _ in range(200)]
    print(f"{mode:12} среднее {sum(res) / len(res):.1f}, нашли лучшее {res.count(cost(best))} из 200")
