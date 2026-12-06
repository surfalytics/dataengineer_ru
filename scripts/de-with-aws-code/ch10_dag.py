"""Глава 10: DAG из рис. 10.1. Порядок запуска по «волнам» и проверка цикла."""

EDGES = [("A", "B"), ("A", "C"), ("B", "F"), ("B", "D"), ("C", "D"), ("D", "E")]


def waves(edges):
    deps = {}  # задача -> задачи, от которых она зависит
    for up, down in edges:
        deps.setdefault(up, set())
        deps.setdefault(down, set()).add(up)
    done, result = set(), []
    while len(done) < len(deps):
        ready = sorted(t for t in deps if t not in done and deps[t] <= done)
        if not ready:
            raise ValueError("в графе есть цикл: это не DAG")
        result.append(ready)
        done |= set(ready)
    return result


for n, wave in enumerate(waves(EDGES), 1):
    print(f"волна {n}: {' '.join(wave)}  (эти задачи идут параллельно)")

try:
    waves(EDGES + [("F", "A")])  # F возвращается к A
except ValueError as err:
    print("с ребром F -> A:", err)
