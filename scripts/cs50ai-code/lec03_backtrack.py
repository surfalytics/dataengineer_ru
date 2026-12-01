"""Поиск с возвратом (backtracking) для расписания экзаменов из лекции."""
DAYS = ["Пн", "Вт", "Ср"]
VARS = list("ABCDEFG")
EDGES = [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("B", "E"), ("D", "E"),
         ("C", "E"), ("C", "F"), ("E", "F"), ("E", "G"), ("F", "G")]
steps = 0


def consistent(assignment):
    return all(assignment[a] != assignment[b] for a, b in EDGES if a in assignment and b in assignment)


def backtrack(assignment, trace=None):
    global steps
    if len(assignment) == len(VARS):
        return assignment
    var = next(v for v in VARS if v not in assignment)      # первая свободная переменная
    for day in DAYS:
        new = {**assignment, var: day}
        steps += 1
        if not consistent(new):
            if trace is not None:
                trace.append(f"{var}={day} конфликт")
            continue
        if trace is not None:
            trace.append(f"{var}={day} ок")
        result = backtrack(new, trace)
        if result is not None:
            return result
        if trace is not None:
            trace.append(f"возврат: {var}={day} не привёл к решению")
    return None


trace = []
solution = backtrack({}, trace)
print("решение:", solution)
print("попыток назначить значение:", steps)
print("первые 14 шагов:")
for line in trace[:14]:
    print("  ", line)
print("возвратов в этом прогоне:", sum(line.startswith("возврат") for line in trace))


def all_solutions(assignment):
    if len(assignment) == len(VARS):
        return 1
    var = next(v for v in VARS if v not in assignment)
    return sum(all_solutions({**assignment, var: d}) for d in DAYS if consistent({**assignment, var: d}))


print("всего решений:", all_solutions({}))
