def countdown_broken(n):
    return countdown_broken(n - 1)  # нет базового случая


def countdown(n):
    if n == 0:  # базовый случай: здесь вызовы заканчиваются
        return 0
    return countdown(n - 1)


try:
    countdown_broken(10)
except RecursionError as error:
    print("Без базового случая:", type(error).__name__)

print("С базовым случаем:", countdown(10))
