# Проверка многозначной зависимости A ->> B прямо по определению из лекции.
from itertools import product


def missing_tuples(rows, cols, a, b):
    """Для каждой пары кортежей t, u с равным A строим v: A и B берём из t, остальное из u.
    Возвращаем те v, которых в отношении нет. Пустой список значит, что A ->> B выполняется."""
    ia = [cols.index(c) for c in a]
    ib = [cols.index(c) for c in b]
    rest = [i for i in range(len(cols)) if i not in ia and i not in ib]
    have = set(rows)
    missing = set()
    for t, u in product(rows, rows):  # пары в обоих порядках: так получаем и v, и w
        if all(t[i] == u[i] for i in ia):
            v = [None] * len(cols)
            for i in ia + ib:
                v[i] = t[i]
            for i in rest:
                v[i] = u[i]
            if tuple(v) not in have:
                missing.add(tuple(v))
    return sorted(missing)


cols = ("ssn", "college", "hobby")
two = [(123, "Stanford", "trumpet"), (123, "Berkeley", "tennis")]
full = two + [(123, "Stanford", "tennis"), (123, "Berkeley", "trumpet")]

print("1. Два кортежа студента 123, ssn ->> college:", missing_tuples(two, cols, ("ssn",), ("college",)))
print("2. Все четыре комбинации, ssn ->> college:", missing_tuples(full, cols, ("ssn",), ("college",)))
print("3. Те же четыре, ssn ->> hobby:", missing_tuples(full, cols, ("ssn",), ("hobby",)))

# Функциональная зависимость college -> state даёт и многозначную.
fd_cols = ("college", "state", "student")
fd_rows = [("Stanford", "CA", 123), ("Stanford", "CA", 234), ("MIT", "MA", 345)]
print("4. FD college -> state как college ->> state:", missing_tuples(fd_rows, fd_cols, ("college",), ("state",)))

# Тривиальная: A и B вместе покрывают все атрибуты, остатка нет.
print("5. Тривиальная (ssn, college) ->> hobby:", missing_tuples(two, cols, ("ssn", "college"), ("hobby",)))

# Правило разбиения для MVD не работает: A ->> BC верно, а A ->> B нет.
abcd = ("A", "B", "C", "D")
rows = [(1, "x", "p", "m"), (1, "x", "p", "n"), (1, "y", "q", "m"), (1, "y", "q", "n")]
print("6. A ->> BC:", missing_tuples(rows, abcd, ("A",), ("B", "C")))
print("7. A ->> B :", missing_tuples(rows, abcd, ("A",), ("B",)))
