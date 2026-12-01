# Задача 5: один вопрос в SQL (sqlite3) и в Python
import sqlite3
from collections import defaultdict

ORDERS = [("Москва", 1200), ("Казань", 800), ("Москва", 300), ("Пермь", 450),
          ("Казань", 150), ("Москва", 500), ("Пермь", 50), ("Сочи", 700)]

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE orders (city TEXT, amount INTEGER)")
con.executemany("INSERT INTO orders VALUES (?, ?)", ORDERS)  # по одному ? на колонку

# Вариант 1: считает база
rows = con.execute(
    "SELECT city, COUNT(*) AS n, SUM(amount) AS total "
    "FROM orders GROUP BY city ORDER BY total DESC, city"
).fetchall()
for city, n, total in rows:
    print(city, n, total)

# Вариант 2: то же в Python, словарём
totals = defaultdict(int)
counts = defaultdict(int)
for city, amount in ORDERS:
    totals[city] += amount
    counts[city] += 1
by_python = sorted(((c, counts[c], totals[c]) for c in totals),
                   key=lambda item: (-item[2], item[0]))

print("Ответы совпали:", by_python == rows)
