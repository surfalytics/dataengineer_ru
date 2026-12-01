import pytest


def parse_percent(text):
    value = int(text)  # int("abc") сам вызывает ValueError
    if not 0 <= value <= 100:
        raise ValueError(f"процент вне диапазона 0-100: {value}")
    return value


def test_valid():
    assert parse_percent("42") == 42


def test_borders():
    assert parse_percent("0") == 0
    assert parse_percent("100") == 100


def test_too_big():
    with pytest.raises(ValueError):
        parse_percent("101")


def test_negative():
    with pytest.raises(ValueError):
        parse_percent("-1")


def test_not_a_number():
    with pytest.raises(ValueError):
        parse_percent("abc")


for name, func in list(globals().items()):
    if name.startswith("test_"):
        func()
        print("PASS", name)
