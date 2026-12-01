# Задача 5: что функция может изменить у вызывающего, а что нет.

def swap_ints(a, b):
    # Меняем местами только локальные имена: у вызывающего ничего не меняется
    a, b = b, a


def swap_items(items, i, j):
    # Меняем элементы в самом списке: вызывающий видит результат
    items[i], items[j] = items[j], items[i]


def reset(items):
    # Новый список достаётся локальному имени, исходный список остаётся как был
    items = []
    return items


x, y = 3, 7
swap_ints(x, y)
print("после swap_ints:", x, y)

numbers = [3, 7, 5]
swap_items(numbers, 0, 1)
print("после swap_items:", numbers)

reset(numbers)
print("после reset:", numbers)
