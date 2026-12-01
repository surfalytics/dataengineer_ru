"""Практика 3: каждый факт убирает миры. Считаем, сколько миров осталось."""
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
    if op == "imp":
        return (not evaluate(args[0], model)) or evaluate(args[1], model)
    raise ValueError(op)

names = ["rain", "hagrid", "dumbledore"]
worlds = [dict(zip(names, v)) for v in product([False, True], repeat=3)]
print("миров в начале:", len(worlds))

facts = [
    ("если не было дождя, Гарри был у Хагрида", ("imp", ("not", "rain"), "hagrid")),
    ("Гарри был у Хагрида или у Дамблдора", ("or", "hagrid", "dumbledore")),
    ("но не у обоих сразу", ("not", ("and", "hagrid", "dumbledore"))),
    ("Гарри был у Дамблдора", "dumbledore"),
]
for text, fact in facts:
    worlds = [m for m in worlds if evaluate(fact, m)]
    print(f"осталось миров: {len(worlds)}. Факт: {text}")
print("осталось:", worlds)
