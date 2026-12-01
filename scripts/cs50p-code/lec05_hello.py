def hello_print(to="world"):
    print(f"hello, {to}")  # побочный эффект: ничего не возвращает


def hello(to="world"):
    return f"hello, {to}"  # возвращаемое значение: его можно проверить


result = hello_print("David")
print("вернула:", result)
print("равно строке?", result == "hello, David")


def test_default():
    assert hello() == "hello, world"


def test_argument():
    assert hello("David") == "hello, David"


def test_names():
    for name in ["Hermione", "Harry", "Ron"]:
        assert hello(name) == f"hello, {name}"


for name, func in list(globals().items()):
    if name.startswith("test_"):
        try:
            func()
            print("PASS", name)
        except AssertionError:
            print("FAIL", name)
