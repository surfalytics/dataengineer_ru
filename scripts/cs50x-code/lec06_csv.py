# Запись в CSV: csv.writer и csv.DictWriter
import csv
import os
import tempfile

with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, "phonebook.csv")

    # with сам закроет файл
    with open(path, "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Ada", "+1-555-0100"])

    with open(path, "a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["name", "number"])
        writer.writerow({"name": "Linus", "number": "+1-555-0101"})
        # в имени есть запятая: csv сам возьмёт значение в кавычки
        writer.writerow({"name": "Hopper, Grace", "number": "+1-555-0102"})

    with open(path) as file:
        for line in file.read().splitlines():
            print(line)
