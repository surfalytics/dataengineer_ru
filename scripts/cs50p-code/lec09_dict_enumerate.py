names = ["Ada", "Grace", "Linus"]

records = [{"name": name, "team": "data"} for name in names]
print(records)

team = {name: "data" for name in names}
print(team)

lengths = {name: len(name) for name in names}
print(lengths)

# Нумерация: два способа
for i in range(len(names)):
    print(i + 1, names[i])

for i, name in enumerate(names, start=1):
    print(i, name)

# Словарь как индекс: быстрый поиск заказа по id
orders = [{"id": 7, "amount": 120}, {"id": 9, "amount": 45}]
by_id = {order["id"]: order for order in orders}
print(by_id[9])

# Номер строки файла для сообщения об ошибке
for line_no, line in enumerate(["10", "x", "30"], start=1):
    if not line.isdigit():
        print("строка", line_no, "не число:", line)
