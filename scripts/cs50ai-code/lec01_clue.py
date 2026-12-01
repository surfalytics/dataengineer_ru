"""Лекция 1: инженерия знаний на примере игры Clue (Cluedo)."""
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

def all_models(names):
    for values in product([False, True], repeat=len(names)):
        yield dict(zip(names, values))

people = ["mustard", "plum", "scarlet"]
rooms = ["ballroom", "kitchen", "library"]
weapons = ["knife", "revolver", "wrench"]
names = people + rooms + weapons          # 9 символов, 512 моделей

# Правила игры: в конверте один человек, одна комната, одно оружие
knowledge = [("or", *people), ("or", *rooms), ("or", *weapons)]

def report(step):
    kb = ("and", *knowledge)
    worlds = [m for m in all_models(names) if evaluate(kb, m)]   # миры, где KB истинна
    yes = [n for n in names if all(m[n] for m in worlds)]
    maybe = [n for n in names if any(m[n] for m in worlds) and not all(m[n] for m in worlds)]
    print(f"{step}: миров {len(worlds):3}, точно {yes}, возможно {maybe}")

report("0 правила игры         ")
knowledge += [("not", "mustard"), ("not", "kitchen"), ("not", "revolver")]
report("1 свои три карты       ")
knowledge.append(("or", ("not", "scarlet"), ("not", "library"), ("not", "wrench")))
report("2 неудачная догадка    ")
knowledge.append(("not", "plum"))
report("3 увидели карту Plum   ")
knowledge.append(("not", "ballroom"))
report("4 увидели карту ballroom")
