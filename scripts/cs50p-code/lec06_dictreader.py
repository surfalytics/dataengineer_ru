# DictReader: первая строка файла — имена колонок
import csv
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

def read_students(path):
    with open(path) as file:
        reader = csv.DictReader(file)
        return sorted(reader, key=lambda row: row["name"])


Path("students2.csv").write_text(
    'name,home\nHarry,"Number Four, Privet Drive"\nRon,The Burrow\nDraco,Malfoy Manor\n'
)
print("--- DictReader")
for row in read_students("students2.csv"):
    print(f"{row['name']} is from {row['home']}")

# Меняем порядок колонок и добавляем новую: код не трогаем
Path("students3.csv").write_text(
    "home,name,house\n"
    '"Number Four, Privet Drive",Harry,Gryffindor\n'
    "The Burrow,Ron,Gryffindor\n"
    "Malfoy Manor,Draco,Slytherin\n"
)
print("--- другой порядок колонок")
for row in read_students("students3.csv"):
    print(f"{row['name']} is from {row['home']}")
print(dict(read_students("students3.csv")[0]))
