"""Лекция 1: логика первого порядка на конечном мире. Кванторы - это all() и any()."""

people = ["minerva", "pomona", "horace", "gilderoy"]       # константы
houses = ["gryffindor", "hufflepuff", "ravenclaw", "slytherin"]
domain = people + houses                                     # все объекты мира

# Предикаты: Person(x), House(x), Belongs(x, y)
Person = set(people)
House = set(houses)
Belongs = {("minerva", "gryffindor"), ("pomona", "hufflepuff"),
           ("gilderoy", "ravenclaw"), ("horace", "slytherin")}

def implies(a, b):
    return (not a) or b

def forall(f):
    return all(f(x) for x in domain)

def exists(f):
    return any(f(x) for x in domain)

print("символов в логике высказываний:", len(people) * len(houses))
print("констант в логике первого порядка:", len(domain))

# Person(minerva) и House(gryffindor)
print("Person(minerva):", "minerva" in Person)
print("not House(minerva):", "minerva" not in House)

# ∀x. Belongs(x, gryffindor) → ¬Belongs(x, hufflepuff)
s1 = forall(lambda x: implies((x, "gryffindor") in Belongs, (x, "hufflepuff") not in Belongs))
print("для всех x: из gryffindor следует не hufflepuff:", s1)

# ∃x. House(x) ∧ Belongs(minerva, x)
s2 = exists(lambda x: x in House and ("minerva", x) in Belongs)
print("существует факультет, где учится Минерва:", s2)

# ∀x. Person(x) → (∃y. House(y) ∧ Belongs(x, y))
def every_person_has_house():
    return forall(lambda x: implies(x in Person,
                                    exists(lambda y: y in House and (x, y) in Belongs)))
print("каждый человек учится на каком-то факультете:", every_person_has_house())
Belongs.discard(("horace", "slytherin"))                     # уберём один факт
print("то же после удаления факта про Horace:", every_person_has_house())
