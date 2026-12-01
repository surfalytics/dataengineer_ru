# Сначала читаем все имена в список, потом сортируем
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

Path("names.txt").write_text("Hermione\nHarry\nRon\nDraco\n")

names = []
with open("names.txt") as file:
    for line in file:
        names.append(line.rstrip())

for name in sorted(names):
    print(f"hello, {name}")

print(sorted(names, reverse=True))
