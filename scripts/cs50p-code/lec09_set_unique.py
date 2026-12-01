# Наш пример: уникальные страны в списке заказов
orders = [
    {"id": 1, "country": "DE"},
    {"id": 2, "country": "FR"},
    {"id": 3, "country": "DE"},
    {"id": 4, "country": "PL"},
    {"id": 5, "country": "fr "},  # грязное значение
]

# Способ 1: список и проверка «уже видели?»
countries_list = []
for order in orders:
    if order["country"] not in countries_list:
        countries_list.append(order["country"])
print(sorted(countries_list))

# Способ 2: множество само убирает повторы
countries = set()
for order in orders:
    countries.add(order["country"])
print(sorted(countries))
print("DE" in countries, "US" in countries)

# Грязные значения множество не исправит: "fr " и "FR" для него разные строки.
# Сначала чистим, потом добавляем.
clean = set()
for order in orders:
    clean.add(order["country"].strip().upper())
print(sorted(clean))
