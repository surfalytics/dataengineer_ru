# Задача 1: сколько состояний у головоломки 2x3 и сколько ходов нужно в худшем случае.
from collections import deque

GOAL = (1, 2, 3, 4, 5, 0)                 # 0 - пустая клетка

def neighbors(s):
    i = s.index(0)
    r, c = divmod(i, 3)
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < 2 and 0 <= nc < 3:
            j = nr * 3 + nc
            t = list(s)
            t[i], t[j] = t[j], t[i]       # сдвигаем плитку в пустую клетку
            yield tuple(t)

dist = {GOAL: 0}                          # расстояние от цели; ходы обратимы, так что это же и путь к цели
queue = deque([GOAL])
while queue:
    s = queue.popleft()
    for t in neighbors(s):
        if t not in dist:
            dist[t] = dist[s] + 1
            queue.append(t)

print("достижимых состояний:", len(dist))
print("ходов в худшем случае:", max(dist.values()))
by_depth = [sum(1 for d in dist.values() if d == k) for k in range(max(dist.values()) + 1)]
print("состояний на каждом шаге от цели:", by_depth)
hardest = max(dist, key=lambda s: (dist[s], s))
print("самая трудная расстановка:", hardest, "| ходов до цели:", dist[hardest])
