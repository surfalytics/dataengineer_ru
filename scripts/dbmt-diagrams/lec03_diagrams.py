#!/usr/bin/env python3
"""Lecture 3 diagrams (Stanford Databases: Modeling and Theory). Usage: lec03_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main map, design by decomposition
D["lec03-decomposition-flow"] = dict(items=[
    T("Проектирование через декомпозицию: что делаем мы и что делает система", 0, -60, 22, "#1971c2"),
    N("mega", "mega relation:\nодно большое отношение\nсо всеми атрибутами", 0, 0, "p", 270, 110),
    N("props", "Свойства данных:\nфункциональные и\nмногозначные зависимости", 0, 260, "y", 270, 110),
    N("dec", "Автоматическая\nдекомпозиция", 420, 130, "g", 250, 100),
    N("nf", "Отношения в нормальной\nформе: BCNF или 4NF", 820, 130, "db", 270, 100),
    N("g1", "Нет аномалий", 1240, 20, "g", 220, 80),
    N("g2", "Нет потери информации", 1240, 260, "g", 220, 80),
], edges=[E("mega", "dec"), E("props", "dec"), E("dec", "nf"), E("nf", "g1"), E("nf", "g2")])

# own: the apply relation split into five relations
D["lec03-apply-split"] = dict(items=[
    T("Одно отношение apply (12 кортежей про Анну) и схема из пяти отношений", 0, -60, 22, "#1971c2"),
    N("apply", "apply\nssn, name, college,\nschool, city, hobby\n12 кортежей", 0, 230, "r", 300, 140),
    N("r1", "student(ssn, name)", 560, 0, "g", 300, 80),
    N("r2", "applied(ssn, college)", 560, 120, "g", 300, 80),
    N("r3", "attended(ssn, school)", 560, 240, "g", 300, 80),
    N("r4", "located(school, city)", 560, 360, "g", 300, 80),
    N("r5", "hobbies(ssn, hobby)", 560, 480, "g", 300, 80),
], edges=[E("apply", "r1"), E("apply", "r2"), E("apply", "r3"), E("apply", "r4"), E("apply", "r5")])

# lec03-normal-forms: skipped, the same picture is lec07-normal-forms

# own: multivalued dependency, C x H against C + H
D["lec03-mvd-split"] = dict(items=[
    T("Многозначная зависимость: C × H кортежей против C + H", 0, -60, 22, "#1971c2"),
    N("big", "apply(ssn, college, school)\nC × H кортежей", 0, 130, "r", 300, 110),
    N("c", "applied(ssn, college)\nC кортежей", 560, 0, "g", 300, 100),
    N("h", "attended(ssn, school)\nH кортежей", 560, 260, "g", 300, 100),
    T("Каждый факт хранится один раз", 560, 410, 20, "#2f9e44"),
], edges=[E("big", "c"), E("big", "h")])

if __name__ == "__main__":
    run_all(D)
