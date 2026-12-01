# stdin: 0
# stdin: -2
# stdin: 3
# Нет do-while: бесконечный цикл и break
while True:
    n = int(input())
    if n > 0:
        break

for _ in range(n):
    print("#")

print("?" * 4)             # строку можно умножить на число

for i in range(3):         # вложенные циклы: сетка 3 на 3
    for j in range(3):
        print("#", end="")
    print()
