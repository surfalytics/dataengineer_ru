#!/usr/bin/env python3
"""Stanford Databases: Modeling and Theory, lecture 1 (relational algebra 1) diagrams. Usage: lec01_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main map. Relations go in, an operator works, a relation comes out
D["lec01-map"] = dict(items=[
    T("Реляционная алгебра: отношения на входе, отношение на выходе", 0, -60, 22, "#1971c2"),
    N("in", "Отношения\nstudent, apply, college", 0, 190, "n", 280, 100),
    N("sel", "select (σ)\nвыбор строк по условию", 420, 0, "p", 300, 90),
    N("prj", "project (π)\nвыбор столбцов", 420, 130, "p", 300, 90),
    N("crs", "cross product (×)\nвсе пары кортежей", 420, 260, "y", 300, 90),
    N("jn", "natural join и theta join\nпары, которые подходят", 420, 390, "y", 300, 90),
    N("out", "Новое отношение", 860, 190, "g", 280, 100),
    T("Результат — тоже отношение: его можно снова подать в любой оператор", 0, 520, 18),
], edges=[E("in", "sel"), E("in", "prj"), E("in", "crs"), E("in", "jn"),
          E("sel", "out"), E("prj", "out"), E("crs", "out"), E("jn", "out")])

# own: the same query as an expression, with cross product and with natural join
D["lec01-query-tree"] = dict(items=[
    T("Один запрос двумя способами: имена и GPA отклонённых на CS из больших школ", 0, -60, 22, "#1971c2"),
    Z("Через cross product", -20, -20, 1480, 290),
    N("s1", "student", 0, 20, "n", 200, 80),
    N("a1", "apply", 0, 150, "n", 200, 80),
    N("x1", "×\nвсе пары", 300, 85, "y", 220, 90),
    N("f1", "σ\nstudent.sID = apply.sID\nи sizeHS > 1000\nи major = CS и decision = R", 620, 60, "p", 380, 140),
    N("p1", "π\nsName, GPA", 1110, 85, "g", 250, 90),
    Z("Через natural join", -20, 300, 1480, 290),
    N("s2", "student", 0, 340, "n", 200, 80),
    N("a2", "apply", 0, 470, "n", 200, 80),
    N("x2", "⋈\nравные sID, один столбец", 300, 405, "y", 260, 90),
    N("f2", "σ\nsizeHS > 1000\nи major = CS и decision = R", 660, 395, "p", 340, 110),
    N("p2", "π\nsName, GPA", 1110, 405, "g", 250, 90),
], edges=[E("s1", "x1"), E("a1", "x1"), E("x1", "f1"), E("f1", "p1"),
          E("s2", "x2"), E("a2", "x2"), E("x2", "f2"), E("f2", "p2")])

# own: join is an abbreviation of cross product plus select (plus project)
D["lec01-join-rewrite"] = dict(items=[
    T("Соединения не добавляют силы: это сокращения", 0, -60, 22, "#1971c2"),
    N("nj", "E1 ⋈ E2\nnatural join", 0, 20, "y", 280, 100),
    N("nj2", "π (все атрибуты без повторов)\nσ (одноимённые атрибуты равны)\nE1 × E2", 520, 0, "p", 420, 140),
    N("tj", "E1 ⋈θ E2\ntheta join", 0, 220, "y", 280, 100),
    N("tj2", "σθ\nE1 × E2", 520, 220, "p", 420, 100),
    T("Системы баз данных берут theta join как базовую операцию.\nСлово join чаще всего значит именно его.", 0, 380, 18),
], edges=[E("nj", "nj2", "то же, что", False, False), E("tj", "tj2", "то же, что", False, False)])

if __name__ == "__main__":
    run_all(D)
