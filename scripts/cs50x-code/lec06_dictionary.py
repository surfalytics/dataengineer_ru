# Проверка орфографии из pset 5 на Python: те же четыре функции, что в C
import os
import tempfile

words = set()


def check(word):
    """Есть ли слово в словаре (без учёта регистра)."""
    return word.lower() in words


def load(dictionary):
    """Читаем файл со словами: по одному слову в строке."""
    with open(dictionary) as file:
        words.update(file.read().splitlines())
    return True


def size():
    """Сколько слов загружено."""
    return len(words)


def unload():
    """Python сам освобождает память: free не нужен."""
    return True


with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, "words.txt")
    with open(path, "w") as file:
        file.write("cat\ndog\nbird\n")
    load(path)

print("size:", size())
print("Cat:", check("Cat"))
print("fish:", check("fish"))
print("unload:", unload())
