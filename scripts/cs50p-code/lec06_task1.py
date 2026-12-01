# Задача 1: сумма заказов по странам из CSV с запятой внутри поля
import csv
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

Path("orders.csv").write_text(
    "order_id,country,amount,note\n"
    '1,DE,120.50,"Berlin, Mitte"\n'
    "2,FR,80.00,\n"
    "3,DE,45.25,\n"
    '4,PL,200.00,"Warsaw, Praga"\n'
    "5,FR,19.99,\n"
)

totals = {}
with open("orders.csv") as file:
    for row in csv.DictReader(file):
        country = row["country"]
        totals[country] = totals.get(country, 0) + float(row["amount"])

for country, total in sorted(totals.items(), key=lambda pair: pair[1], reverse=True):
    print(f"{country} {total:.2f}")
