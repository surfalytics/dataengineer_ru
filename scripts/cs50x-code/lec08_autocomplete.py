# Автодополнение из лекции: показываем слова, которые начинаются с введённого текста.
# Тот же алгоритм на JavaScript: lec08_autocomplete.js.
WORDS = ["cab", "car", "carry", "cat", "cats", "catsup", "cattle", "dog"]


def autocomplete(typed):
    if not typed:                 # пустое поле: ничего не показываем
        return []
    return [word for word in WORDS if word.startswith(typed)]


for typed in ["", "c", "cat", "cats", "x"]:
    print(f"{typed!r:<7} -> {autocomplete(typed)}")

# Линейный поиск: проверяем каждое слово. Для 100 000 слов браузер справляется за миллисекунды.
