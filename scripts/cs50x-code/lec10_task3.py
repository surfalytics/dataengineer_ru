from bisect import bisect_left

# Отсортированные ключи: 0, 3, 6, ... 2997
keys = [i * 3 for i in range(1000)]
as_list = list(keys)
as_dict = {key: True for key in keys}
queries = [0, 300, 2997, 1500, 1501, 5000]


# Список: проверяем элементы по одному
def find_in_list(values, x):
    steps = 0
    for index, value in enumerate(values):
        steps += 1
        if value == x:
            return index, steps
    return -1, steps


# Отсортированный список: бинарный поиск
def find_binary(values, x):
    left, right = 0, len(values) - 1
    steps = 0
    while left <= right:
        steps += 1
        middle = (left + right) // 2
        if values[middle] == x:
            return middle, steps
        if x < values[middle]:
            right = middle - 1
        else:
            left = middle + 1
    return -1, steps


total = {"list": 0, "bisect": 0, "dict": 0}
for x in queries:
    index_list, steps_list = find_in_list(as_list, x)
    index_bin, steps_bin = find_binary(keys, x)

    # bisect из стандартной библиотеки даёт то же место
    place = bisect_left(keys, x)
    from_bisect = place if place < len(keys) and keys[place] == x else -1
    assert index_list == index_bin == from_bisect

    # Словарь: один поиск по ключу, считаем за один шаг
    in_dict = x in as_dict
    assert in_dict == (index_list != -1)

    total["list"] += steps_list
    total["bisect"] += steps_bin
    total["dict"] += 1
    print(x, "найден" if in_dict else "нет", "| список:", steps_list, "| bisect:", steps_bin, "| dict: 1")

print("Всего шагов:", total)
