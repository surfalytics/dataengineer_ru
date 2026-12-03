# Декомпозиция в BCNF по алгоритму лекции. Только стандартная библиотека.
from itertools import combinations

STUDENT = ["ssn", "name", "addr", "hs_code", "hs_name", "hs_city", "gpa", "priority"]
APPLY = ["college", "state", "date", "major"]
ORDER = STUDENT + APPLY  # порядок атрибутов при печати

FDS = [  # порядок как в лекции
    ({"hs_code"}, {"hs_name", "hs_city"}),
    ({"gpa"}, {"priority"}),
    ({"ssn"}, {"name", "addr", "gpa"}),
]


def show(attrs):
    return ", ".join(a for a in ORDER if a in attrs)


def closure(attrs, fds):
    """Все атрибуты, которые следуют из attrs."""
    result = set(attrs)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            if lhs <= result and not rhs <= result:
                result |= rhs
                changed = True
    return result


def keys(rel, fds):
    """Минимальные наборы атрибутов, которые определяют всё отношение."""
    found = []
    for k in range(1, len(rel) + 1):
        for x in combinations(sorted(rel), k):
            if rel <= closure(x, fds) and not any(f <= set(x) for f in found):
                found.append(set(x))
    return found


def find_violation(rel, fds):
    """Первая зависимость, которая нарушает BCNF: (левая часть, что отделяем)."""
    candidates = [(lhs, rhs) for lhs, rhs in fds if lhs <= rel]
    for k in range(1, len(rel)):  # зависимости, которые следуют из записанных
        candidates += [(set(x), set()) for x in combinations(sorted(rel), k)]
    for lhs, rhs in candidates:
        cl = closure(lhs, fds)
        implied = (cl & rel) - lhs
        if implied and not rel <= cl:  # нетривиальная, и левая часть не ключ
            return lhs, ((rhs & rel) - lhs) or implied
    return None


def decompose(name, rel, fds):
    todo, done, n = [(name, set(rel))], [], 0
    while todo:
        cur, r = todo.pop(0)
        v = find_violation(r, fds)
        if v is None:
            print(f"{cur}({show(r)}): в BCNF")
            done.append(r)
            continue
        lhs, gives = v
        print(f"{cur}({show(r)}): нарушает {show(lhs)} → {show(gives)}")
        todo += [(f"S{n + 1}", lhs | gives), (f"S{n + 2}", r - gives)]
        n += 2
    return done


if __name__ == "__main__":
    student = set(STUDENT)
    print("Ключи Student:", [show(k) for k in keys(student, FDS)])
    print("--- порядок зависимостей как в лекции ---")
    decompose("Student", student, FDS)
    print("--- обратный порядок ---")
    decompose("Student", student, FDS[::-1])
    print("--- Apply ---")
    apply_rel = {"ssn", *APPLY}
    apply_fds = [({"ssn", "college", "state"}, {"date", "major"})]
    print("Ключи Apply:", [show(k) for k in keys(apply_rel, apply_fds)])
    decompose("Apply", apply_rel, apply_fds)
