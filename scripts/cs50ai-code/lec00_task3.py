# Задача 3: Minimax для ним. В куче n палочек. Ход: взять 1, 2 или 3. Кто взял последнюю, тот выиграл.
from functools import lru_cache

@lru_cache(maxsize=None)
def value(n, max_turn):
    """+1: выиграл первый игрок (max), -1: выиграл второй (min)."""
    if n == 0:                            # последнюю палочку взял тот, кто ходил до нас
        return -1 if max_turn else 1
    values = [value(n - k, not max_turn) for k in (1, 2, 3) if k <= n]
    return max(values) if max_turn else min(values)

for n in range(1, 13):
    best = max((k for k in (1, 2, 3) if k <= n), key=lambda k: value(n - k, False))
    print(f"n={n:2}: значение {value(n, True):2}, лучший ход: взять {best}")
