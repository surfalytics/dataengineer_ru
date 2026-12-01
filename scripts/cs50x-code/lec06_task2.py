# Задача 2: сумма чисел, плохие значения пропускаем
items = ["10", "abc", "7", "3.5", "-2", ""]

total = 0
bad = []
for item in items:
    try:
        total += int(item)
    except ValueError:
        bad.append(item)

print("total:", total)
print("bad:", bad)
