# Запись CSV: writer (список) и DictWriter (словарь)
import csv
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

people = [
    ("Harry", "Number Four, Privet Drive"),
    ("Ron", "The Burrow"),
    ("Draco", "Malfoy Manor"),
]

# 1. writer: значения идут слева направо в том порядке, как в списке
with open("students.csv", "w", newline="") as file:
    writer = csv.writer(file)
    for name, home in people:
        writer.writerow([name, home])
print(Path("students.csv").read_text())

# 2. DictWriter: порядок колонок задаёт fieldnames, а не словарь
with open("students2.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["name", "home"])
    writer.writeheader()
    for name, home in people:
        writer.writerow({"home": home, "name": name})

# 3. Режим "a" добавляет строку в конец
with open("students2.csv", "a", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["name", "home"])
    writer.writerow({"name": "Luna", "home": "Ottery St Catchpole"})
print(Path("students2.csv").read_text())
