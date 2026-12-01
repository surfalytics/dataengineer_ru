# Маленький «pytest» примерно из десятка строк: находит функции test_*,
# запускает каждую и ловит AssertionError.


def square(n):
    return n + n  # ошибка: нужно n * n


def test_positive():
    assert square(2) == 4
    assert square(3) == 9


def test_negative():
    assert square(-2) == 4
    assert square(-3) == 9


def test_zero():
    assert square(0) == 0


def run_all_tests():
    passed = failed = 0
    for name, func in list(globals().items()):
        if name.startswith("test_") and callable(func):
            try:
                func()
                print("PASS", name)
                passed += 1
            except AssertionError:
                print("FAIL", name)
                failed += 1
    print(f"{failed} failed, {passed} passed")


run_all_tests()
