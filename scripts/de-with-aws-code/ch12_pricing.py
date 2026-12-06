"""Глава 12: цены QuickSight и размер SPICE (цифры книги на момент написания)."""

STANDARD_USER = 12          # $ в месяц, все пользователи — и авторы, и читатели
READER_SESSION = 0.30       # $ за сессию (до 30 минут)
READER_CAP = 5              # $ максимум в месяц на читателя
READER_CAP_Q = 10           # то же, если включён QuickSight Q
SPICE_PER_AUTHOR_GB = 10    # ГБ SPICE на каждого автора
SPICE_EXTRA_GB = 0.38       # $ за 1 ГБ сверх лимита (Enterprise)


def standard_cost(users):
    return users * STANDARD_USER


def reader_cost(sessions):
    return min(sessions * READER_SESSION, READER_CAP)


def enterprise_cost(authors, readers, author_price, sessions_per_reader=30):
    return authors * author_price + readers * reader_cost(sessions_per_reader)


# Пример книги: 50 пользователей, из них 5 авторов и 45 читателей. Итог $345.
# Цена автора в тексте не названа. Её можно вывести: (345 - 45 * 5) / 5.
author_price = (345 - 45 * READER_CAP) / 5
print("Цена автора в Enterprise (выведена из примера):", author_price)
print("Standard, 50 пользователей:", standard_cost(50))
print("Enterprise, 5 авторов + 45 читателей:", enterprise_cost(5, 45, author_price))

print()
for s in (3, 10, 17, 18, 40):
    print(f"читатель, {s:>2} сессий в месяц -> ${reader_cost(s):.2f}")

print()
authors = 10
spice = authors * SPICE_PER_AUTHOR_GB
need = 130
extra = max(0, need - spice)
print(f"SPICE: {authors} авторов дают {spice} ГБ; нужно {need} ГБ; докупить {extra} ГБ")
print(f"Докупка стоит ${extra * SPICE_EXTRA_GB:.2f} в месяц")
