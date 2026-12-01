def noisy():
    print("  старт")
    yield 1
    print("  между")
    yield 2
    print("  конец")


for value in noisy():
    print("получили", value)

print("---")


def count_up(n):
    for i in range(n):
        yield i


gen = count_up(3)
print(next(gen), next(gen), next(gen))
try:
    next(gen)
except StopIteration:
    print("StopIteration: значения кончились")

print("---")
gen = count_up(3)
print(sum(gen))
print(sum(gen))  # генератор уже пуст
