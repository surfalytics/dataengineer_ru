# Записи телефонной книги: словари вместо struct
book = [
    {"name": "Carter", "group": "work", "number": 4150},
    {"name": "David", "group": "home", "number": 7733},
    {"name": "Yuliia", "group": "work", "number": 1209},
    {"name": "Bob", "group": "home", "number": 5521},
    {"name": "Anna", "group": "work", "number": 9004},
]


def show(title, rows):
    print(title)
    for r in rows:
        print(f"  {r['name']:<7} {r['group']:<5} {r['number']}")


# 1. По имени: key говорит, какое поле сравнивать
show("по имени:", sorted(book, key=lambda r: r["name"]))

# 2. Сначала по группе, потом по имени: ключ — кортеж
show("по группе, потом по имени:", sorted(book, key=lambda r: (r["group"], r["name"])))

# 3. По номеру, от большего к меньшему
show("по номеру, по убыванию:", sorted(book, key=lambda r: r["number"], reverse=True))

# Исходный список не изменился: sorted делает новый список
print("первая запись исходного списка:", book[0]["name"])
