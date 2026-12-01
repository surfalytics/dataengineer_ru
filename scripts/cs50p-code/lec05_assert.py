# assert молчит, если условие верно, и вызывает AssertionError, если нет.


def square(n):
    return n + n  # ошибка: нужно n * n


assert square(2) == 4
print("assert square(2) == 4: тихо, условие верно")

try:
    assert square(3) == 9
except AssertionError:
    print("AssertionError: 3 в квадрате не 9")

# Текст после запятой попадает в ошибку
try:
    assert square(3) == 9, f"square(3) вернул {square(3)}, ждали 9"
except AssertionError as error:
    print("AssertionError:", error)
