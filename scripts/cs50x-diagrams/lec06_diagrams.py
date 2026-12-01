#!/usr/bin/env python3
"""CS50x lecture 6 (Python) diagrams. Usage: lec06_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main diagram, constructs of C and their Python forms
D["lec06-c-python"] = dict(items=[
    T("Те же кирпичики: как они записываются в C и в Python", 0, -50, 22, "#1971c2"),
    T("C", 130, 0, 20, "#1971c2"),
    T("Python", 600, 0, 20, "#2f9e44"),
    N("c1", "printf(\"hi\\n\");", 0, 50, "p", 330, 70),
    N("c2", "int n = 0;  n++;", 0, 150, "p", 330, 70),
    N("c3", "if (...) { } else if", 0, 250, "p", 330, 70),
    N("c4", "x || y", 0, 350, "p", 330, 70),
    N("c5", "for (int i = 0; i < 3; i++)", 0, 450, "p", 330, 70),
    N("c6", "массив и struct", 0, 550, "p", 330, 70),
    N("c7", "strcmp(s, t) == 0", 0, 650, "p", 330, 70),
    N("p1", "print(\"hi\")", 470, 50, "g", 330, 70),
    N("p2", "n = 0;  n += 1", 470, 150, "g", 330, 70),
    N("p3", "if ...:  /  elif ...:", 470, 250, "g", 330, 70),
    N("p4", "x or y", 470, 350, "g", 330, 70),
    N("p5", "for i in range(3):", 470, 450, "g", 330, 70),
    N("p6", "list, dict и объект", 470, 550, "g", 330, 70),
    N("p7", "s == t", 470, 650, "g", 330, 70),
], edges=[E("c1", "p1"), E("c2", "p2"), E("c3", "p3"), E("c4", "p4"), E("c5", "p5"), E("c6", "p6"), E("c7", "p7")])

# own: compiler vs interpreter
D["lec06-run"] = dict(items=[
    T("C: два шага. Python: один шаг", 0, -50, 22, "#1971c2"),
    N("c1", "hello.c\nисходный код", 0, 0, "n", 250, 110),
    N("c2", "clang\nкомпилятор", 500, 0, "p", 250, 110),
    N("c3", "hello\nмашинный код", 1000, 0, "y", 250, 110),
    N("c4", "./hello\nрезультат", 1500, 0, "g", 250, 110),
    N("p1", "hello.py\nисходный код", 0, 260, "n", 250, 110),
    N("p2", "python\nинтерпретатор\n(читает и выполняет\nстроку за строкой)", 500, 250, "p", 250, 140),
    N("p4", "результат", 1500, 260, "g", 250, 110),
], edges=[E("c1", "c2", "make / clang"), E("c2", "c3"), E("c3", "c4", "запуск"),
          E("p1", "p2", "python hello.py"), E("p2", "p4")])

# own: try / except / else
D["lec06-try"] = dict(items=[
    T("try / except / else: что выполняется", 0, -50, 22, "#1971c2"),
    N("t", "try:\nn = int(text)", 0, 120, "y", 280, 110),
    N("ok", "ошибки нет", 450, 0, "g", 250, 80),
    N("el", "else:\nработаем с n", 850, 0, "g", 280, 100),
    N("bad", "int() сообщает\nValueError", 450, 240, "r", 250, 100),
    N("ex", "except ValueError:\nпечатаем «not integer»", 850, 240, "r", 320, 100),
    N("go", "программа идёт дальше", 1300, 120, "n", 280, 90),
], edges=[E("t", "ok"), E("ok", "el"), E("t", "bad"), E("bad", "ex"),
          E("el", "go", dashed=True), E("ex", "go", dashed=True)])

# own: list of dicts vs one dict
D["lec06-dict"] = dict(items=[
    T("Телефонная книга: список словарей и один словарь", 0, -50, 22, "#1971c2"),
    Z("people: список словарей", -20, -10, 560, 570),
    Z("people: один словарь", 640, -10, 560, 570),
    N("l1", "{name: Ada,\n number: +1-555-0100}", 20, 50, "p", 480, 90),
    N("l2", "{name: Linus,\n number: +1-555-0101}", 20, 230, "p", 480, 90),
    N("l3", "{name: Grace,\n number: +1-555-0102}", 20, 410, "p", 480, 90),
    N("d1", "Ada  →  +1-555-0100", 680, 50, "g", 480, 90),
    N("d2", "Linus  →  +1-555-0101", 680, 230, "g", 480, 90),
    N("d3", "Grace  →  +1-555-0102", 680, 410, "g", 480, 90),
], edges=[E("l1", "l2", "ищем по очереди"), E("l2", "l3"), E("d1", "d2", "ключ сразу даёт значение", dashed=True), E("d2", "d3", dashed=True)])

if __name__ == "__main__":
    run_all(D)
