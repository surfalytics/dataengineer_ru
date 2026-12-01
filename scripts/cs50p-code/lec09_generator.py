import sys


def sheep_list(n):
    flock = []
    for i in range(n):
        flock.append("🐑" * (i + 1))
    return flock


def sheep_gen(n):
    for i in range(n):
        yield "🐑" * (i + 1)


for row in sheep_list(4):
    print(row)
print("---")
for row in sheep_gen(4):
    print(row)

# Память: список хранит все значения, генератор помнит только своё место.
# Размеры зависят от версии Python, у вас числа могут чуть отличаться.
N = 1_000_000
as_list = list(range(N))
as_gen = (x for x in range(N))
print("список :", sys.getsizeof(as_list), "байт")
print("генератор:", sys.getsizeof(as_gen), "байт")
print(sum(x * x for x in range(N)))
