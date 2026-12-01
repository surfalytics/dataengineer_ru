# Модуль csv: reader отдаёт строки файла списками
import csv
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

# reader: строка файла приходит списком. Что за колонка — знаем только мы
Path("students.csv").write_text(
    'Harry,"Number Four, Privet Drive"\nRon,The Burrow\nDraco,Malfoy Manor\n'
)
students = []
with open("students.csv") as file:
    reader = csv.reader(file)
    for name, home in reader:
        students.append({"name": name, "home": home})
for student in sorted(students, key=lambda s: s["name"]):
    print(f"{student['name']} is from {student['home']}")
