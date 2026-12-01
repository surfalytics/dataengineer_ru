# Режимы открытия файла: "w" пишет заново, "a" дописывает в конец
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

names = ["Hermione", "Harry", "Ron"]

# 1. Режим "w": каждое открытие стирает файл
for name in names:
    file = open("names.txt", "w")
    file.write(name)
    file.close()
print("w:", repr(Path("names.txt").read_text()))

# 2. Режим "a", но без перевода строки: имена слиплись
os.remove("names.txt")
for name in names:
    file = open("names.txt", "a")
    file.write(name)
    file.close()
print("a без \\n:", repr(Path("names.txt").read_text()))

# 3. Режим "a" и "\n" после каждого имени
os.remove("names.txt")
for name in names:
    file = open("names.txt", "a")
    file.write(f"{name}\n")
    file.close()
print("a с \\n:", repr(Path("names.txt").read_text()))
