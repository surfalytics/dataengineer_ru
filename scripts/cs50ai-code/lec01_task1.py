"""Практика 1: кто виноват? Один виновный, и ровно одно показание правдивое."""
from itertools import product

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
    raise ValueError(op)

names = ["a", "b", "c"]                      # a - виноват Аня, b - Борис, c - Вера
# Показания: Аня: "Это Борис". Борис: "Это не я". Вера: "Аня лжёт", то есть Борис не виноват
says = [
    "b",
    ("not", "b"),
    ("not", "b"),
]

solutions = []
for values in product([False, True], repeat=3):
    m = dict(zip(names, values))
    one_guilty = sum(m.values()) == 1
    one_true = sum(evaluate(s, m) for s in says) == 1
    if one_guilty and one_true:
        solutions.append(m)

print("подходящих миров:", len(solutions))
for m in solutions:
    print("виноват:", [n for n in names if m[n]])
