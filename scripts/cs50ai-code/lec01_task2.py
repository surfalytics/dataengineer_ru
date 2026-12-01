"""Практика 2: два вывода, один верный и один нет. Ищем контрпример перебором моделей."""
from itertools import product

def evaluate(s, model):
    if isinstance(s, str):
        return model[s]
    op, *args = s
    if op == "not":
        return not evaluate(args[0], model)
    if op == "and":
        return all(evaluate(a, model) for a in args)
    if op == "imp":
        return (not evaluate(args[0], model)) or evaluate(args[1], model)
    raise ValueError(op)

def counterexample(kb, query, names):
    """Первая модель, где KB истинна, а запрос ложен. None, если следствие есть."""
    for values in product([False, True], repeat=len(names)):
        m = dict(zip(names, values))
        if evaluate(kb, m) and not evaluate(query, m):
            return m
    return None

# 1) (P -> Q) and (Q -> R)  влечёт  (P -> R)?
kb1 = ("and", ("imp", "P", "Q"), ("imp", "Q", "R"))
print("цепочка импликаций:", counterexample(kb1, ("imp", "P", "R"), ["P", "Q", "R"]))

# 2) (P -> Q) and Q  влечёт  P?  Это частая ошибка: «из следствия выводят причину»
kb2 = ("and", ("imp", "P", "Q"), "Q")
print("из Q делаем вывод P:", counterexample(kb2, "P", ["P", "Q"]))
