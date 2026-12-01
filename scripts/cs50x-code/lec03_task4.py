from bisect import bisect_left

# Отсортированный список: чётные числа от 0 до 1 999 998 (1 000 000 чисел)
numbers = list(range(0, 2_000_000, 2))


def linear_search(a, x):
    """Линейный поиск. Возвращает (индекс или -1, число шагов)."""
    steps = 0
    for i, value in enumerate(a):
        steps += 1
        if value == x:
            return i, steps
    return -1, steps


def binary_search(a, x):
    """Бинарный поиск. Возвращает (индекс или -1, число шагов)."""
    left, right = 0, len(a) - 1
    steps = 0
    while left <= right:
        steps += 1
        middle = (left + right) // 2
        if a[middle] == x:
            return middle, steps
        if x < a[middle]:
            right = middle - 1
        else:
            left = middle + 1
    return -1, steps


def with_bisect(a, x):
    """Библиотечный бинарный поиск: bisect_left даёт место, где x стоял бы."""
    i = bisect_left(a, x)
    return i if i < len(a) and a[i] == x else -1


# Худший случай для линейного поиска: число стоит в конце.
# Число 777 отсутствует: все числа в списке чётные.
for x in (1_999_998, 777_776, 777):
    i1, s1 = linear_search(numbers, x)
    i2, s2 = binary_search(numbers, x)
    i3 = with_bisect(numbers, x)
    print(f"x={x}: линейный {i1} за {s1} шагов, бинарный {i2} за {s2} шагов, bisect {i3}")
