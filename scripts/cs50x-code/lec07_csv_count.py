# Считаем любимые языки в Python: словарь, KeyError, сортировка по значению
import csv
import tempfile
from pathlib import Path

LANGUAGES = ["Python", "Python", "C", "Python", "C", "Python", "Scratch",
             "C", "Python", "C", "Python", "Scratch", "Python", "C"]

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "favorites.csv"
    with open(path, "w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["language"])
        for language in LANGUAGES:
            writer.writerow([language])

    # Ошибка: ключа ещё нет в словаре
    counts = {}
    try:
        counts["Python"] += 1
    except KeyError as error:
        print("KeyError:", error)

    # Правильно: если ключ уже есть, прибавляем; если нет, ставим 1
    with open(path) as file:
        for row in csv.DictReader(file):
            favorite = row["language"]
            if favorite in counts:
                counts[favorite] += 1
            else:
                counts[favorite] = 1

    print("Порядок вставки:", counts)

    # sorted(counts) сортирует по ключам, key=counts.get по значениям
    for favorite in sorted(counts, key=counts.get, reverse=True):
        print(f"{favorite}: {counts[favorite]}")
