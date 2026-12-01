"""Лекция 1: пять логических связок, таблицы истинности и проверка равносильности."""
from itertools import product

# Высказывание: строка (символ) или кортеж ("not", a), ("and", a, b), ("or", a, b),
# ("imp", a, b), ("iff", a, b).
def evaluate(s, model):
    if isinstance(s, str):
        return model[s]
    op, *args = s
    if op == "not":
        return not evaluate(args[0], model)
    if op == "and":
        return all(evaluate(a, model) for a in args)
    if op == "or":
        return any(evaluate(a, model) for a in args)
    if op == "imp":
        return (not evaluate(args[0], model)) or evaluate(args[1], model)
    if op == "iff":
        return evaluate(args[0], model) == evaluate(args[1], model)
    raise ValueError(op)

def all_models(names):
    for values in product([False, True], repeat=len(names)):
        yield dict(zip(names, values))

def table(title, s, names):
    print(title)
    for m in all_models(names):
        row = [str(m[n]).ljust(5) for n in names] + [str(evaluate(s, m))]
        print("  " + " ".join(row))

table("P and Q:  P     Q     результат", ("and", "P", "Q"), ["P", "Q"])
table("P or Q:   P     Q     результат", ("or", "P", "Q"), ["P", "Q"])
table("P -> Q:   P     Q     результат", ("imp", "P", "Q"), ["P", "Q"])
table("P <-> Q:  P     Q     результат", ("iff", "P", "Q"), ["P", "Q"])

def equivalent(a, b, names):
    return all(evaluate(a, m) == evaluate(b, m) for m in all_models(names))

P, Q = "P", "Q"
print("P -> Q  равносильно  not P or Q:",
      equivalent(("imp", P, Q), ("or", ("not", P), Q), [P, Q]))
print("not (P and Q)  равносильно  not P or not Q:",
      equivalent(("not", ("and", P, Q)), ("or", ("not", P), ("not", Q)), [P, Q]))
print("P <-> Q  равносильно  (P -> Q) and (Q -> P):",
      equivalent(("iff", P, Q), ("and", ("imp", P, Q), ("imp", Q, P)), [P, Q]))
print("P -> Q  равносильно  Q -> P:",
      equivalent(("imp", P, Q), ("imp", Q, P), [P, Q]))
