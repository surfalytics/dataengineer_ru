from math import log2

# Выгрузка из системы: 300 разных id и три повтора
ids = [(i * 7919) % 1009 for i in range(300)]
ids += [ids[5], ids[100], ids[100]]
n = len(ids)


# Способ 1: два вложенных цикла, считаем сравнения
def with_loops(values):
    steps = 0
    found = set()
    for i in range(len(values)):
        for j in range(i + 1, len(values)):
            steps += 1
            if values[i] == values[j]:
                found.add(values[i])
    return sorted(found), steps


# Способ 2: сортируем и сравниваем соседей
def with_sort(values):
    ordered = sorted(values)
    steps = 0
    found = set()
    for i in range(1, len(ordered)):
        steps += 1
        if ordered[i] == ordered[i - 1]:
            found.add(ordered[i])
    return sorted(found), steps


# Способ 3: множество запоминает уже виденные id
def with_set(values):
    seen = set()
    found = set()
    steps = 0
    for value in values:
        steps += 1
        if value in seen:
            found.add(value)
        seen.add(value)
    return sorted(found), steps


dup_loops, steps_loops = with_loops(ids)
dup_sort, steps_sort = with_sort(ids)
dup_set, steps_set = with_set(ids)

print("Строк в выгрузке:", n)
print("Повторы:", dup_loops)
print("Все три способа дали один ответ:", dup_loops == dup_sort == dup_set)
print("Вложенные циклы, сравнений:", steps_loops)
print("Сортировка: сравнений соседей", steps_sort, "плюс сама сортировка, около", round(n * log2(n)))
print("Множество, проверок:", steps_set)
