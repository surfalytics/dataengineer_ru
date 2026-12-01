"""Лекция 1: проверка моделей (model checking) на примерах про Гарри."""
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
    if op == "iff":
        return evaluate(args[0], model) == evaluate(args[1], model)
    raise ValueError(op)

def symbols(s):
    if isinstance(s, str):
        return {s}
    return set().union(*(symbols(a) for a in s[1:]))

def all_models(names):
    for values in product([False, True], repeat=len(names)):
        yield dict(zip(names, values))

def entails(kb, query):
    """KB влечёт запрос, если запрос истинен в каждой модели, где истинна KB."""
    names = sorted(symbols(kb) | symbols(query))
    return all(evaluate(query, m) for m in all_models(names) if evaluate(kb, m))

# Пример 1: P - вторник, Q - дождь, R - Гарри бежит
kb = ("and", ("imp", ("and", "P", ("not", "Q")), "R"), "P", ("not", "Q"))
print("P      Q      R      KB истинна?")
for m in all_models(["P", "Q", "R"]):
    print(f"{str(m['P']):6} {str(m['Q']):6} {str(m['R']):6} {evaluate(kb, m)}")
print("KB влечёт R:", entails(kb, "R"))

# Пример 2: три факта про Гарри, Хагрида и Дамблдора
harry = ("and",
         ("imp", ("not", "rain"), "hagrid"),
         ("or", "hagrid", "dumbledore"),
         ("not", ("and", "hagrid", "dumbledore")),
         "dumbledore")
print("шёл дождь?          ", entails(harry, "rain"))
print("был у Хагрида?      ", entails(harry, "hagrid"))
print("не был у Хагрида?   ", entails(harry, ("not", "hagrid")))
names = ["rain", "hagrid", "dumbledore"]
print("миров, где KB истинна:", sum(evaluate(harry, m) for m in all_models(names)), "из", 2 ** len(names))

# Сколько моделей нужно перебрать
for n in (3, 10, 20, 30):
    print(f"{n} символов -> {2 ** n:,} моделей".replace(",", " "))
