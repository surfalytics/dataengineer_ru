# Запись и чтение через with: readlines, rstrip, цикл по файлу
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

# Готовим файл. with сам закроет его после записи каждого имени
for name in ["Hermione", "Harry", "Ron", "Draco"]:
    with open("names.txt", "a") as file:
        file.write(f"{name}\n")

# readlines отдаёт список строк вместе с "\n"
with open("names.txt") as file:
    lines = file.readlines()
print(lines)

# Ошибка: print добавляет свой "\n", получаются пустые строки
for line in lines[:2]:
    print("hello,", line)

# Исправление: rstrip() убирает "\n" справа
for line in lines[:2]:
    print("hello,", line.rstrip())

# Короче: цикл по самому файлу, строка за строкой
with open("names.txt") as file:
    for line in file:
        print("hello,", line.rstrip())
