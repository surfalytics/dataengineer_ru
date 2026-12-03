# Как индекс ищет без просмотра всех строк: дерево из трёх узлов и счёт шагов.
import math

# Девять названий из лекции: отсортированные, по три в узле-листе.
# Корень хранит последнее название каждого листа, кроме последнего.
leaves = [
    ["Cars", "Cars 3", "Frozen"],
    ["Luca", "Ratatouille", "Soul"],
    ["Toy Story", "Turning Red", "WALL-E"],
]
root = ["Frozen", "Soul"]


def find(title):
    steps = []
    leaf = len(root)  # по умолчанию правый лист
    for i, key in enumerate(root):
        steps.append(f"корень: {title} <= {key}?")
        if title <= key:
            leaf = i
            break
    found = title in leaves[leaf]
    steps.append(f"лист {leaf + 1}: {'нашли' if found else 'нет'}")
    return steps


for name in ["Cars", "Turning Red"]:
    print(name, "->", " | ".join(find(name)))

print()
print("Сколько сравнений нужно для одной строки")
print(f"{'строк':>10} {'полный просмотр':>16} {'бинарный поиск':>15} {'B-tree (100 ключей в узле)':>27}")
for n in [1_000, 400_000, 1_400_000]:
    scan = n  # в худшем случае смотрим каждую строку
    binary = math.ceil(math.log2(n))
    levels = 1
    while 100**levels < n:
        levels += 1
    print(f"{n:>10,} {scan:>16,} {binary:>15} {levels:>27}")
