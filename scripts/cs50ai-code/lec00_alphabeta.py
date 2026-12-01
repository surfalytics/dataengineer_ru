# Лекция 0: альфа-бета-отсечение на маленьком дереве. Ход max, затем ход min.
import random

tree = [[4, 8, 5], [9, 3, 7], [2, 4, 6]]    # три хода у max, у каждого три ответа min

def minimax(tree):
    seen, best = 0, float("-inf")
    for leaves in tree:
        v = float("inf")
        for x in leaves:
            seen += 1
            v = min(v, x)
        best = max(best, v)
    return best, seen

def alphabeta(tree):
    seen, best, skipped = 0, float("-inf"), []   # best - лучшее, что max уже гарантировал себе
    for leaves in tree:
        v = float("inf")
        for i, x in enumerate(leaves):
            seen += 1
            v = min(v, x)
            if v <= best:                        # min уже может свести этот ход к best или ниже
                skipped += leaves[i + 1:]        # остальные листья не смотрим
                break
        best = max(best, v)
    return best, seen, skipped

print("Minimax:     ", minimax(tree))
print("Альфа-бета:  ", alphabeta(tree))

random.seed(1)
total = 0
for _ in range(1000):
    t = [[random.randint(-9, 9) for _ in range(3)] for _ in range(3)]
    assert minimax(t)[0] == alphabeta(t)[0]      # значение корня всегда одно и то же
    total += alphabeta(t)[1]
print("1000 случайных деревьев: значения совпали, в среднем листьев просмотрено", total / 1000, "из 9")
