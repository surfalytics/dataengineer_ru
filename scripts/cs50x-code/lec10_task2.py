import csv
import sqlite3
import tempfile
from pathlib import Path

# Маленькая выгрузка заказов: в трёх строках плохие данные
RAW = """order_id,country,amount
1,PL,120.50
2,DE,80
3,PL,abc
4,DE,
5,FR,45.25
6,PL,30
7,DE,-
8,FR,70.75
"""

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "orders.csv"
    path.write_text(RAW, encoding="utf-8")

    good = []
    bad = []
    with path.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            try:
                amount = float(row["amount"])
            except ValueError:
                bad.append(row["order_id"])
                continue
            good.append((int(row["order_id"]), row["country"], amount))

print("Хороших строк:", len(good))
print("Плохие order_id:", bad)

# Грузим в SQLite; значения подставляет библиотека через ?
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE orders (order_id INTEGER PRIMARY KEY, country TEXT, amount REAL)")
db.executemany("INSERT INTO orders VALUES (?, ?, ?)", good)

query = """
SELECT country, COUNT(*) AS orders, ROUND(SUM(amount), 2) AS revenue
FROM orders
GROUP BY country
ORDER BY revenue DESC
"""
for country, orders, revenue in db.execute(query):
    print(country, orders, revenue)
db.close()
