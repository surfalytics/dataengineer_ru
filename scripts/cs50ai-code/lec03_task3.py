"""Задача 3: расписание ночных заданий как CSP."""
SLOTS = ["02:00", "03:00", "04:00"]
JOBS = ["load_orders", "load_users", "load_events", "build_mart", "build_report", "export"]
CONFLICTS = [("load_orders", "load_users"), ("load_orders", "load_events"), ("load_users", "load_events"),
             ("build_mart", "build_report"), ("build_mart", "load_events"),
             ("export", "build_report"), ("export", "build_mart")]
NOT_ALLOWED = {"export": {"02:00"}}          # унарное ограничение

# согласованность узлов: убираем запрещённые значения из областей
domains = {j: [s for s in SLOTS if s not in NOT_ALLOWED.get(j, set())] for j in JOBS}


def consistent(assignment):
    return all(assignment[a] != assignment[b] for a, b in CONFLICTS if a in assignment and b in assignment)


def solutions(assignment):
    if len(assignment) == len(JOBS):
        yield assignment
        return
    job = next(j for j in JOBS if j not in assignment)
    for slot in domains[job]:
        new = {**assignment, job: slot}
        if consistent(new):
            yield from solutions(new)


found = list(solutions({}))
print("решений:", len(found))
print("первое:", found[0])
