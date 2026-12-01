import doctest


def meow(n):
    """
    Вернуть строку, где слово meow повторено n раз, по одному в строке.

    :param n: сколько раз мяукнуть
    :type n: int
    :raise TypeError: если n не int
    :return: строка из n мяуканий
    :rtype: str

    >>> print(meow(2), end="")
    meow
    meow
    >>> meow(0)
    ''
    """
    return "meow\n" * n


print(meow.__doc__.strip().splitlines()[0])
print(doctest.testmod())
