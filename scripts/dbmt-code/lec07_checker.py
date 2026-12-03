# Проверяем разбиение отношения: каждая часть в BCNF? все зависимости сохранены?
from itertools import combinations


def closure(attrs, fds):
    """Замыкание атрибутов: всё, что следует из attrs по зависимостям fds."""
    result = set(attrs)
    changed = True
    while changed:
        changed = False
        for left, right in fds:
            if set(left) <= result and not set(right) <= result:
                result |= set(right)
                changed = True
    return result


def first_violation(rel, fds):
    """Первая зависимость X -> Y внутри rel, где X не суперключ."""
    for n in range(1, len(rel)):
        for x in combinations(sorted(rel), n):
            inside = closure(x, fds) & set(rel)
            if inside > set(x) and inside != set(rel):
                return "".join(x) + " -> " + "".join(sorted(inside - set(x)))
    return None


def not_preserved(rels, fds):
    """Зависимости, которые нельзя проверить без соединения частей."""
    lost = []
    for left, right in fds:
        z = set(left)
        grown = True
        while grown:
            grown = False
            for r in rels:
                new = z | (closure(z & set(r), fds) & set(r))
                if new != z:
                    z, grown = new, True
        if not set(right) <= z:
            lost.append(left + " -> " + right)
    return lost


def report(title, rels, fds):
    bad = [first_violation(r, fds) for r in rels]
    bad = [b for b in bad if b]
    lost = not_preserved(rels, fds)
    print(title, [("".join(r)) for r in rels])
    print("  BCNF:", "да" if not bad else "нет, нарушение " + bad[0])
    print("  потеряны:", ", ".join(lost) if lost else "ничего")


if __name__ == "__main__":
    # Пример 1. S=ssn, C=college, D=date, M=major
    fds1 = [("SC", "DM"), ("D", "C")]
    print("Исходное SCDM, BCNF:", "да" if not first_violation("SCDM", fds1) else "нет, " + first_violation("SCDM", fds1))
    report("Пример 1:", ["DC", "SDM"], fds1)

    # Пример 2. S=ssn, H=школа, G=GPA, P=приоритет
    fds2 = [("S", "G"), ("G", "P"), ("S", "P")]
    report("Пример 2, порядок лектора:", ["SP", "SG", "SH"], fds2)
    report("Пример 2, начать с G -> P:", ["GP", "SG", "SH"], fds2)
    report("Пример 2, две части:", ["SGP", "SH"], fds2)
