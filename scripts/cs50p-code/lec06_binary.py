# Двоичный файл: байты записываем и читаем как есть
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

# Первые байты настоящего GIF-файла: 71 73 70 56 57 97 = "GIF89a"
data = bytes([71, 73, 70, 56, 57, 97])
with open("picture.bin", "wb") as file:
    file.write(data)

with open("picture.bin", "rb") as file:
    raw = file.read()
print(raw)
print(list(raw))
print(raw.decode("ascii"))

# Текстовый файл — те же байты, а кодировка решает, как буквы стали байтами
text = "Привет"
with open("hello.txt", "w", encoding="utf-8") as file:
    file.write(text)
print(len(text), "букв,", len(Path("hello.txt").read_bytes()), "байт в utf-8")
