from decimal import Decimal


def run_all_tests():
    for name, func in list(globals().items()):
        if name.startswith("test_"):
            try:
                func()
                print("PASS", name)
            except AssertionError:
                print("FAIL", name)


# Версия 1: через float
def to_cents(price):
    return int(float(price) * 100)


def test_whole():
    assert to_cents("12") == 1200


def test_spaces():
    assert to_cents(" 7.5 ") == 750


def test_zero():
    assert to_cents("0") == 0


def test_cents_rounding():
    assert to_cents("19.99") == 1999
    assert to_cents("0.29") == 29


print("Версия 1 (float):")
run_all_tests()


# Версия 2: через Decimal
def to_cents(price):
    return int(Decimal(price.strip()) * 100)


print("Версия 2 (Decimal):")
run_all_tests()
