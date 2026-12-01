#!/usr/bin/env python3
"""CS50P course overview diagram. Usage: course_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: the map of the course. Row 1: lectures 0-4 (not summarized, base of Python).
# Row 2: lectures 5-9 (summarized here), right to left.
D["course-map"] = dict(items=[
    T("Карта курса CS50P: от основ Python к рабочему коду", 0, -60, 22, "#1971c2"),
    Z("Лекции 0–4: основы (не разобраны, см. CS50x лекция 6)", -30, -10, 1700, 180),
    N("l0", "0. Функции\nи переменные", 0, 30, "n", 280, 110),
    N("l1", "1. Условия", 340, 30, "n", 280, 110),
    N("l2", "2. Циклы", 680, 30, "n", 280, 110),
    N("l3", "3. Исключения", 1020, 30, "n", 280, 110),
    N("l4", "4. Библиотеки", 1360, 30, "n", 280, 110),
    Z("Лекции 5–9: разобраны в конспекте", -30, 250, 1700, 200),
    N("l5", "5. Модульные тесты\nassert, pytest", 1360, 300, "g", 280, 120),
    N("l6", "6. Работа с файлами\nopen, with, csv", 1020, 300, "p", 280, 120),
    N("l7", "7. Регулярные\nвыражения\nre", 680, 300, "y", 280, 120),
    N("l8", "8. Объектно-\nориентированное\nпрограммирование", 340, 300, "pu", 280, 120),
    N("l9", "9. Остальное\nв Python\nset, yield, argparse", 0, 300, "q", 280, 120),
], edges=[E("l0", "l1"), E("l1", "l2"), E("l2", "l3"), E("l3", "l4"), E("l4", "l5"),
          E("l5", "l6"), E("l6", "l7"), E("l7", "l8"), E("l8", "l9")])

if __name__ == "__main__":
    run_all(D)
