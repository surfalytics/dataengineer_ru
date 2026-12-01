# lambda: функция без имени, записанная прямо в месте использования
students = [
    {"name": "Hermione", "house": "Gryffindor"},
    {"name": "Harry", "house": "Gryffindor"},
    {"name": "Ron", "house": "Gryffindor"},
    {"name": "Draco", "house": "Slytherin"},
]


def get_name(student):
    return student["name"]


# Эти две записи делают одно и то же
by_def = sorted(students, key=get_name)
by_lambda = sorted(students, key=lambda student: student["name"])
print(by_def == by_lambda)

# У lambda может быть несколько параметров
add = lambda x, y: x + y
print(add(2, 3))

# Ключ может быть кортежем: сначала дом, потом имя
for s in sorted(students, key=lambda s: (s["house"], s["name"])):
    print(s["house"], s["name"])
