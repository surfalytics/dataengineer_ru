"""Лекция 1: перевод в CNF и вывод по резолюции."""

# Высказывание: строка-символ или кортеж ("not", a), ("and", ...), ("or", ...), ("imp", a, b), ("iff", a, b)
def eliminate(s):
    """Шаги 1-2: убираем <-> и ->."""
    if isinstance(s, str):
        return s
    op, *a = s
    a = [eliminate(x) for x in a]
    if op == "iff":
        return ("and", ("or", ("not", a[0]), a[1]), ("or", ("not", a[1]), a[0]))
    if op == "imp":
        return ("or", ("not", a[0]), a[1])
    return (op, *a)

def push_not(s):
    """Шаг 3: двигаем not внутрь по законам де Моргана, двойное отрицание убираем."""
    if isinstance(s, str):
        return s
    op, *a = s
    if op == "not" and not isinstance(a[0], str):
        inner_op, *b = a[0]
        if inner_op == "not":
            return push_not(b[0])
        flipped = "or" if inner_op == "and" else "and"
        return (flipped, *[push_not(("not", x)) for x in b])
    return (op, *[push_not(x) for x in a])

def merge(x, y):
    """Шаг 4: раскрываем or над and (закон распределения)."""
    if not isinstance(x, str) and x[0] == "and":
        return ("and", *[merge(p, y) for p in x[1:]])
    if not isinstance(y, str) and y[0] == "and":
        return ("and", *[merge(x, q) for q in y[1:]])
    return ("or", x, y)

def distribute(s):
    if isinstance(s, str) or s[0] == "not":
        return s
    op, *a = s
    a = [distribute(x) for x in a]
    if op == "and":
        return ("and", *a)
    result = a[0]
    for b in a[1:]:
        result = merge(result, b)
    return result

def to_cnf(s):
    return distribute(push_not(eliminate(s)))

def text(s):
    if isinstance(s, str):
        return s
    op, *a = s
    if op == "not":
        return "¬" + text(a[0])
    sign = {"and": " ∧ ", "or": " ∨ ", "imp": " → ", "iff": " ↔ "}[op]
    return "(" + sign.join(text(x) for x in a) + ")"

print(text(("imp", ("or", "P", "Q"), "R")), "в CNF:", text(to_cnf(("imp", ("or", "P", "Q"), "R"))))

# Дизъюнкт - множество литералов: "A" или "~A". Одинаковые литералы склеиваются сами (factoring).
def parts(s):
    if not isinstance(s, str) and s[0] == "and":
        for x in s[1:]:
            yield from parts(x)
    else:
        yield s

def literals(s):
    if isinstance(s, str):
        return {s}
    if s[0] == "not":
        return {"~" + s[1]}
    return set().union(*(literals(x) for x in s[1:]))

def show(clause):
    ordered = sorted(clause, key=lambda lit: lit.lstrip("~"))
    return "(" + " ∨ ".join(ordered).replace("~", "¬") + ")" if clause else "()"

def negate(lit):
    return lit[1:] if lit.startswith("~") else "~" + lit

def resolve(c1, c2):
    for lit in sorted(c1):
        if negate(lit) in c2:
            yield (c1 - {lit}) | (c2 - {negate(lit)})

def entails(kb, query, trace=False):
    """KB влечёт запрос, если (KB and not запрос) даёт пустой дизъюнкт."""
    clauses = []
    for part in parts(to_cnf(("and", kb, ("not", query)))):
        c = frozenset(literals(part))
        if c not in clauses:
            clauses.append(c)
    if trace:
        print("дизъюнкты:", ", ".join(show(c) for c in clauses))
    while True:
        added = False
        for i in range(len(clauses)):
            for j in range(i):
                for r in resolve(clauses[i], clauses[j]):
                    if trace and (not r or r not in clauses):
                        print(f"  {show(clauses[j])} + {show(clauses[i])} => {show(r)}")
                    if not r:
                        return True                       # пустой дизъюнкт: противоречие
                    if r not in clauses:
                        clauses.append(r)
                        added = True
        if not added:
            return False                                  # новых дизъюнктов нет

kb = ("and", ("or", "A", "B"), ("or", ("not", "B"), "C"), ("not", "C"))
print("KB влечёт A:", entails(kb, "A", trace=True))
print("KB влечёт C:", entails(kb, "C"))
print("факторизация:", show(next(resolve(frozenset({"P", "Q", "S"}), frozenset({"~P", "R", "S"})))))
