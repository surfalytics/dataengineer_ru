# Ручной тест: печатаем сообщение, если результат не тот.
# В этой версии square с ошибкой: складывает вместо умножения.


def square(n):
    return n + n  # ошибка: нужно n * n


def test_square():
    if square(2) != 4:
        print("2 в квадрате не 4")
    if square(3) != 9:
        print("3 в квадрате не 9")
    if square(-2) != 4:
        print("-2 в квадрате не 4")
    if square(0) != 0:
        print("0 в квадрате не 0")


test_square()
