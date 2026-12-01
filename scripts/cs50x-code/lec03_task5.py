import random

comparisons = 0  # сколько раз мы сравнили два числа


def merge(left, right):
    """Сливает два отсортированных списка в один."""
    global comparisons
    out = []
    i = j = 0
    while i < len(left) and j < len(right):
        comparisons += 1
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    # Один из списков кончился: остаток второго уже отсортирован
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def merge_sort(a):
    """Сортировка слиянием: рекурсивно делим пополам и сливаем."""
    if len(a) <= 1:  # базовый случай: один элемент уже отсортирован
        return a
    middle = len(a) // 2
    return merge(merge_sort(a[:middle]), merge_sort(a[middle:]))


small = [5, 2, 9, 1, 7, 3, 8, 6]
result = merge_sort(small)
print(small, "->", result, "| сравнений:", comparisons)
print("совпало с sorted:", result == sorted(small))

# Тысяча случайных чисел с фиксированным seed: результат один при каждом запуске
rng = random.Random(50)
big = [rng.randint(0, 9999) for _ in range(1000)]
comparisons = 0
result = merge_sort(big)
print("1000 чисел, сравнений:", comparisons)
print("совпало с sorted:", result == sorted(big))
