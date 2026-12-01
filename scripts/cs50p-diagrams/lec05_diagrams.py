#!/usr/bin/env python3
"""CS50P lecture 5 (Unit Tests) diagrams. Usage: lec05_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: how pytest finds and runs tests (main diagram)
D["lec05-pytest-flow"] = dict(items=[
    T("Как pytest находит и запускает тесты", 0, -50, 22, "#1971c2"),
    N("cmd", "Команда\npytest test_calculator.py", 0, 0, "n", 260, 110),
    N("find", "Ищет в файле\nфункции с именем\ntest_...", 330, 0, "p", 260, 110),
    N("run", "Запускает каждую\nфункцию отдельно", 660, 0, "p", 260, 110),
    N("ok", "Все assert верны:\nточка .", 1000, -80, "g", 260, 100),
    N("bad", "assert не верен:\nAssertionError,\nбуква F", 1000, 70, "r", 260, 110),
    N("sum", "Итог:\n2 failed, 1 passed", 1330, 0, "y", 260, 110),
], edges=[E("cmd", "find"), E("find", "run"), E("run", "ok"), E("run", "bad"),
          E("ok", "sum"), E("bad", "sum")])

# own: three test functions, one failing assert stops only its own function
D["lec05-categories"] = dict(items=[
    T("Квадрат с ошибкой n + n: что видят три теста", 0, -50, 22, "#1971c2"),
    Z("test_positive", -20, -10, 330, 330),
    Z("test_negative", 360, -10, 330, 330),
    Z("test_zero", 740, -10, 330, 330),
    N("p1", "assert square(2) == 4\nверно: 2 + 2 = 4", 0, 40, "g", 290, 90),
    N("p2", "assert square(3) == 9\nневерно: 6", 0, 160, "r", 290, 90),
    N("n1", "assert square(-2) == 4\nневерно: -4", 380, 40, "r", 290, 90),
    N("n2", "assert square(-3) == 9\nне выполняется:\nфункция уже остановилась", 380, 160, "n", 290, 100),
    N("z1", "assert square(0) == 0\nверно: 0 + 0 = 0", 760, 40, "g", 290, 90),
    N("rp", "FAIL", 0, 400, "r", 290, 70),
    N("rn", "FAIL", 380, 400, "r", 290, 70),
    N("rz", "PASS", 760, 400, "g", 290, 70),
], edges=[E("p1", "p2"), E("n1", "n2"), E("p2", "rp"), E("n2", "rn"), E("z1", "rz")])

# own: a function that prints cannot be checked with assert; one that returns can
D["lec05-side-effect"] = dict(items=[
    T("Побочный эффект или возвращаемое значение", 0, -50, 22, "#1971c2"),
    Z("Версия с print: тест нечего сравнивать", -20, -10, 1100, 190),
    N("a1", "hello_print(\"David\")", 0, 40, "n", 260, 90),
    N("a2", "print выводит текст\nна экран (побочный эффект)", 330, 40, "q", 300, 90),
    N("a3", "Функция возвращает None:\nassert ... == \"hello, David\"\nпадает", 700, 40, "r", 340, 100),
    Z("Версия с return: тест сравнивает значение", -20, 240, 1100, 190),
    N("b1", "hello(\"David\")", 0, 290, "n", 260, 90),
    N("b2", "return f\"hello, {to}\"", 330, 290, "p", 300, 90),
    N("b3", "assert hello(\"David\")\n== \"hello, David\"\nпроходит; print делает main", 700, 290, "g", 340, 100),
], edges=[E("a1", "a2"), E("a2", "a3"), E("b1", "b2"), E("b2", "b3")])

if __name__ == "__main__":
    run_all(D)
