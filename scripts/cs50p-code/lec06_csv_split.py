# Разбор CSV вручную: split и распаковка. И почему этого мало
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

Path("students.csv").write_text(
    "Hermione,Gryffindor\nHarry,Gryffindor\nRon,Gryffindor\nDraco,Slytherin\n"
)
students = []
with open("students.csv") as file:
    for line in file:
        name, house = line.rstrip().split(",")
        students.append({"name": name, "house": house})
for student in students:
    print(f"{student['name']} is in {student['house']}")

# Адрес с запятой внутри кавычек ломает split
Path("homes.csv").write_text('Harry,"Number Four, Privet Drive"\nRon,The Burrow\n')
with open("homes.csv") as file:
    for line in file:
        parts = line.rstrip().split(",")
        print(parts)
        try:
            name, home = parts
        except ValueError as error:
            print("ошибка:", error)
