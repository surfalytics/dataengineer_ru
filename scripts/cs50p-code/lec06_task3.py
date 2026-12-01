# Задача 3: изменить одну запись: прочитать всё, поправить в памяти, записать всё
import csv
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

Path("students.csv").write_text(
    "name,home\nHarry,Privet Drive\nRon,The Burrow\nDraco,Malfoy Manor\n"
)

with open("students.csv") as file:
    rows = list(csv.DictReader(file))

for row in rows:
    if row["name"] == "Harry":
        row["home"] = "Hogwarts"

with open("students.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["name", "home"])
    writer.writeheader()
    writer.writerows(rows)

print(Path("students.csv").read_text())
