import os
import tempfile

# Задача 6: байты строки и файл. Пишем текст, читаем его обратно как байты.
words = ["Hi!", "Привет"]

with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, "words.txt")

    # Запись: текст кодируется в UTF-8, по одному слову на строке
    with open(path, "w", encoding="utf-8") as f:
        for word in words:
            f.write(word + "\n")

    # Чтение: режим "rb" отдаёт байты как есть
    with open(path, "rb") as f:
        data = f.read()

print("байты файла:", data.hex(" "))
print("всего байтов:", len(data))

for word in words:
    raw = word.encode("utf-8")
    print(f"{word}: символов {len(word)}, байтов {len(raw)}, hex {raw.hex(' ')}")
