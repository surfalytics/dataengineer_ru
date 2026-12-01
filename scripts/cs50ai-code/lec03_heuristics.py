"""MAC (AC-3 после каждого шага), MRV, степень и LCV: сколько шагов нужно поиску."""
import random
from collections import deque


def make_problem(n, p, seed):
    rng = random.Random(seed)
    edges = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < p]
    nb = {v: set() for v in range(n)}
    for a, b in edges:
        nb[a].add(b)
        nb[b].add(a)
    return nb


def ac3(domains, nb, arcs):
    queue = deque(arcs)
    while queue:
        x, y = queue.popleft()
        keep = [vx for vx in domains[x] if any(vx != vy for vy in domains[y])]
        if len(keep) < len(domains[x]):
            domains[x] = keep
            if not keep:
                return False
            queue.extend((z, x) for z in nb[x] - {y})
    return True


def solve(nb, colors, mrv=False, degree=False, lcv=False, mac=False):
    """Возвращает (решение, число попыток назначить значение)."""
    stats = {"tries": 0}

    def pick(domains, assignment):
        free = [v for v in nb if v not in assignment]
        if mrv or degree:
            key = lambda v: ((len(domains[v]) if mrv else 0), -(len(nb[v]) if degree else 0))
            return min(free, key=key)
        return free[0]

    def order(var, domains, assignment):
        if not lcv:
            return list(domains[var])
        def ruled_out(value):
            return sum(value in domains[z] for z in nb[var] if z not in assignment)
        return sorted(domains[var], key=ruled_out)

    def rec(assignment, domains):
        if len(assignment) == len(nb):
            return assignment
        var = pick(domains, assignment)
        for value in order(var, domains, assignment):
            stats["tries"] += 1
            if any(assignment.get(z) == value for z in nb[var]):
                continue
            new_dom = {v: list(d) for v, d in domains.items()}
            new_dom[var] = [value]
            if mac and not ac3(new_dom, nb, [(z, var) for z in nb[var]]):
                continue
            result = rec({**assignment, var: value}, new_dom)
            if result is not None:
                return result
        return None

    return rec({}, {v: list(range(colors)) for v in nb}), stats["tries"]


# Задача 1: семь курсов из лекции (A..G = 0..6), три дня
course = {0: {1, 2}, 1: {0, 2, 3, 4}, 2: {0, 1, 4, 5}, 3: {1, 4}, 4: {1, 2, 3, 5, 6}, 5: {2, 4, 6}, 6: {4, 5}}
# Задача 2: случайный граф из 40 вершин и 3 цвета (решение есть)
big = make_problem(40, 0.11, seed=2)

configs = [
    ("обычный перебор", {}),
    ("только степень", dict(degree=True)),
    ("только MAC", dict(mac=True)),
    ("MAC + MRV + степень", dict(mac=True, mrv=True, degree=True)),
    ("MAC + MRV + степень + LCV", dict(mac=True, mrv=True, degree=True, lcv=True)),
]
print(f"{'метод':28}{'7 курсов':>10}{'40 вершин':>12}")
for name, kw in configs:
    s1, t1 = solve(course, 3, **kw)
    s2, t2 = solve(big, 3, **kw)
    print(f"{name:28}{t1:>10}{t2:>12}" + ("" if s2 else "  (нет решения)"))
