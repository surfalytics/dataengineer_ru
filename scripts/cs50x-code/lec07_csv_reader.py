# Плоский файл: CSV читаем по номеру колонки и по имени колонки
import csv
import tempfile
from pathlib import Path

# Наш пример: 14 ответов «любимый язык, любимая задача»
ROWS = [
    ("2025-10-22 10:01", "Python", "Mario"),
    ("2025-10-22 10:02", "Python", "Hello, World"),
    ("2025-10-22 10:03", "C", "Hello, World"),
    ("2025-10-22 10:04", "Python", "Tideman"),
    ("2025-10-22 10:05", "C", "Hello, It's Me"),
    ("2025-10-22 10:06", "Python", "Hello, World"),
    ("2025-10-22 10:07", "Scratch", "Mario"),
    ("2025-10-22 10:08", "C", "Tideman"),
    ("2025-10-22 10:09", "Python", "Mario"),
    ("2025-10-22 10:10", "C", "Hello, World"),
    ("2025-10-22 10:11", "Python", "Hello, It's Me"),
    ("2025-10-22 10:12", "Scratch", "Hello, World"),
    ("2025-10-22 10:13", "Python", "Tideman"),
    ("2025-10-22 10:14", "C", "Mario"),
]

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "favorites.csv"

    # csv.writer сам ставит кавычки вокруг значения с запятой
    with open(path, "w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["timestamp", "language", "problem"])
        writer.writerows(ROWS)

    print("Сырой текст файла:")
    print("\n".join(path.read_text().splitlines()[:3]))

    # 1. Читаем по номеру колонки: пропускаем первую строку с именами
    with open(path) as file:
        reader = csv.reader(file)
        next(reader)
        languages = [row[1] for row in reader]
    print("По номеру, первые 5:", languages[:5])

    # 2. Меняем порядок колонок, как в таблице Excel
    reordered = Path(folder) / "reordered.csv"
    with open(reordered, "w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["language", "problem", "timestamp"])
        for stamp, language, problem in ROWS:
            writer.writerow([language, problem, stamp])

    with open(reordered) as file:
        reader = csv.reader(file)
        next(reader)
        wrong = [row[1] for row in reader]
    print("Номер 1 после перестановки:", wrong[:3])

    # 3. DictReader берёт имена колонок из первой строки
    with open(reordered) as file:
        names = [row["language"] for row in csv.DictReader(file)]
    print("DictReader по имени:", names[:3])
