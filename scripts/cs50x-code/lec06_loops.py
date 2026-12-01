# Циклы: for с range, while и обход символов
for i in range(3):
    print("meow", i)

for _ in range(2):          # _ значит: имя нам не нужно
    print("purr")

for animal in ["cat", "dog", "bird"]:   # три элемента списка дают три повтора
    print("meow", animal)

i = 0
while i < 3:
    print("i =", i)
    i += 1

before = "hi!"
for c in before:            # на каждом шаге c — один символ
    print(c.upper(), end="")
print()
print(before.upper())       # метод строки делает то же самое одним вызовом
