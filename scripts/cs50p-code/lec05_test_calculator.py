# output: varies
import pytest

from lec05_calculator import square


def test_positive():
    assert square(2) == 4
    assert square(3) == 9


def test_negative():
    assert square(-2) == 4
    assert square(-3) == 9


def test_zero():
    assert square(0) == 0


def test_str():
    with pytest.raises(TypeError):
        square("cat")


if __name__ == "__main__":
    # То же, что команда `pytest lec05_test_calculator.py -q` в терминале
    raise SystemExit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
