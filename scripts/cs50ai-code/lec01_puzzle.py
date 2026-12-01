"""Лекция 1: головоломка про факультеты. 16 символов и перебор 65 536 моделей."""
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

people = ["gilderoy", "pomona", "minerva", "horace"]
houses = ["gryffindor", "hufflepuff", "ravenclaw", "slytherin"]
names = [f"{p}_{h}" for p in people for h in houses]      # 16 символов

# Условия, которые нам дали (кладём первыми: ложная часть быстро останавливает перебор)
kb = [("or", "gilderoy_gryffindor", "gilderoy_ravenclaw"),
      ("not", "pomona_slytherin"),
      "minerva_gryffindor"]
# Правила задачи: у каждого есть факультет
for p in people:
    kb.append(("or", *[f"{p}_{h}" for h in houses]))
# У человека не больше одного факультета
for p in people:
    for h1 in houses:
        for h2 in houses:
            if h1 != h2:
                kb.append(("imp", f"{p}_{h1}", ("not", f"{p}_{h2}")))
# В факультете не больше одного человека
for h in houses:
    for p1 in people:
        for p2 in people:
            if p1 != p2:
                kb.append(("imp", f"{p1}_{h}", ("not", f"{p2}_{h}")))

print("символов:", len(names), ", предложений в KB:", len(kb))
worlds = []
for values in product([False, True], repeat=len(names)):
    model = dict(zip(names, values))
    if all(evaluate(s, model) for s in kb):
        worlds.append(model)
print("перебрано моделей:", 2 ** len(names), ", подходящих миров:", len(worlds))
for n in names:
    if all(w[n] for w in worlds):
        print("точно:", n)
