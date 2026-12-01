# Задача 4: считаем ответы опроса в CSV через Counter
import csv
import tempfile
from collections import Counter
from pathlib import Path

# Ответы набирали руками, поэтому в них разный регистр и лишние пробелы
ANSWERS = ["SQL", "Python", " sql", "dbt", "python", "Spark", "SQL ", "Python",
           "dbt", "SQL", "python ", "Spark", "SQL", "Python"]

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "survey.csv"
    with open(path, "w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["tool"])
        for answer in ANSWERS:
            writer.writerow([answer])

    counts = Counter()
    with open(path) as file:
        for row in csv.DictReader(file):
            counts[row["tool"].strip().lower()] += 1  # убираем пробелы и регистр

# сначала частые, при равенстве по алфавиту
for tool, n in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
    print(tool, n)
print("Всего ответов:", sum(counts.values()))
