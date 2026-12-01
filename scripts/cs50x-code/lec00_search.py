# Лекция 0: три алгоритма поиска страницы в телефонной книге.
# Считаем, сколько раз мы смотрим на страницу в худшем случае.

def linear(pages, target):
    """Страница за страницей."""
    looks = 0
    for page in pages:
        looks += 1
        if page == target:
            return looks
    return looks


def by_two(pages, target):
    """Через одну страницу. Если проскочили, возвращаемся на одну назад."""
    looks = 0
    i = 1
    while i < len(pages):
        looks += 1
        if pages[i] == target:
            return looks
        if pages[i] > target:
            return looks + 1
        i += 2
    return looks + 1


def binary(pages, target):
    """Открываем середину и отбрасываем половину."""
    left, right = 0, len(pages) - 1
    looks = 0
    while left <= right:
        middle = (left + right) // 2
        looks += 1
        if pages[middle] == target:
            return looks
        if pages[middle] > target:
            right = middle - 1
        else:
            left = middle + 1
    return looks


for n in (1000, 2000):
    pages = list(range(1, n + 1))
    worst = {}
    for name, search in (("по одной", linear), ("по две", by_two), ("бинарный", binary)):
        worst[name] = max(search(pages, target) for target in pages)
    print(n, "страниц, худший случай:", worst)
