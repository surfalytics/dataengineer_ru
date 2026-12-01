# Сортировка списка словарей: key и reverse
students = [
    {"name": "Hermione", "house": "Gryffindor"},
    {"name": "Harry", "house": "Gryffindor"},
    {"name": "Ron", "house": "Gryffindor"},
    {"name": "Draco", "house": "Slytherin"},
]


def get_name(student):
    return student["name"]


def get_house(student):
    return student["house"]


# Передаём саму функцию, без скобок: sorted вызовет её для каждого словаря
print([s["name"] for s in sorted(students, key=get_name)])

# reverse=True меняет порядок на обратный
print([s["name"] for s in sorted(students, key=get_name, reverse=True)])

# Другой ключ: сортируем по дому. Внутри дома порядок остаётся прежним
print([(s["house"], s["name"]) for s in sorted(students, key=get_house)])

# Частая ошибка: скобки после имени функции
try:
    sorted(students, key=get_name())
except TypeError as error:
    print("ошибка:", error)
