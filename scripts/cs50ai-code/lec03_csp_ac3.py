"""Согласованность узлов и дуг: node consistency, Revise и AC-3."""
from collections import deque

DAYS = ["Пн", "Вт", "Ср"]

# --- 1. Два курса A и B -----------------------------------------------------
domains = {"A": list(DAYS), "B": list(DAYS)}
unary = {"A": {"Пн"}, "B": {"Пн", "Вт"}}          # A != Пн, B != Пн, B != Вт
for var, banned in unary.items():
    domains[var] = [d for d in domains[var] if d not in banned]
print("после согласованности узлов:", domains)


def revise(domains, x, y, neighbors):
    """Убираем из области X значения, для которых у Y нет пары."""
    revised = False
    for vx in list(domains[x]):
        if not any(vx != vy for vy in domains[y]):      # ограничение X != Y
            domains[x].remove(vx)
            revised = True
    return revised


def ac3(domains, edges):
    neighbors = {v: set() for v in domains}
    for a, b in edges:
        neighbors[a].add(b)
        neighbors[b].add(a)
    queue = deque((a, b) for a in domains for b in neighbors[a])
    while queue:
        x, y = queue.popleft()
        if revise(domains, x, y, neighbors):
            if not domains[x]:
                return False                             # область пуста: решения нет
            for z in neighbors[x] - {y}:
                queue.append((z, x))
    return True


print("AC-3 вернул", ac3(domains, [("A", "B")]), "->", domains)

# --- 2. Семь курсов из лекции -----------------------------------------------
EDGES = [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("B", "E"), ("D", "E"),
         ("C", "E"), ("C", "F"), ("E", "F"), ("E", "G"), ("F", "G")]
full = {v: list(DAYS) for v in "ABCDEFG"}
ac3(full, EDGES)
print("7 курсов, AC-3 без назначений:", {v: len(d) for v, d in full.items()})

# назначим A = Пн, B = Вт и снова запустим AC-3
full = {v: list(DAYS) for v in "ABCDEFG"}
full["A"], full["B"] = ["Пн"], ["Вт"]
ac3(full, EDGES)
print("после A=Пн, B=Вт:", full)
