#!/usr/bin/env python3
"""Diagrams of lecture 2 (relational algebra 2). Usage: lec02_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main map of the lecture: six core operators and three shortcuts built on them
D["lec02-core-and-shortcuts"] = dict(items=[
    T("Ядро реляционной алгебры и сокращения", 0, -70, 22, "#1971c2"),
    Z("Ядро: шесть операторов", -30, -10, 1810, 190),
    N("sel", "σ select\nвыбор строк", 0, 55, "p", 250, 100),
    N("proj", "π project\nвыбор столбцов", 300, 55, "p", 250, 100),
    N("cross", "× cross product\nвсе пары кортежей", 600, 55, "p", 250, 100),
    N("union", "∪ union\nобъединение", 900, 55, "g", 250, 100),
    N("minus", "− difference\nразность", 1200, 55, "g", 250, 100),
    N("ren", "ρ rename\nпереименование", 1500, 55, "y", 250, 100),
    Z("Сокращения: выражаются через ядро", -30, 250, 1810, 200),
    N("nat", "⋈ natural join\nπ над σ над ×", 300, 310, "n", 250, 100),
    N("theta", "⋈θ theta join\nσ над ×", 600, 310, "n", 250, 100),
    N("inter", "∩ intersection\nE1 − (E1 − E2)", 1200, 310, "n", 250, 100),
], edges=[E("nat", "proj", dashed=True), E("theta", "cross", dashed=True),
          E("inter", "minus", dashed=True)])

# own: how to get names of students who did not apply: difference + join back
D["lec02-join-back"] = dict(items=[
    T("Имена студентов без заявок: разность и join back", 0, -70, 22, "#1971c2"),
    N("st1", "student", 0, 0, "db", 220, 90),
    N("ap", "apply", 0, 190, "db", 220, 90),
    N("p1", "π sid\nвсе номера", 330, 0, "p", 220, 90),
    N("p2", "π sid\nномера с заявками", 330, 190, "p", 220, 90),
    N("diff", "− разность\n{567, 789}", 660, 95, "g", 220, 90),
    N("jb", "⋈ join back\nс student", 990, 95, "y", 220, 90),
    N("st2", "student", 990, 290, "db", 220, 90),
    N("res", "π sname\nGary, Washington", 1320, 95, "q", 250, 90),
], edges=[E("st1", "p1"), E("ap", "p2"), E("p1", "diff"), E("p2", "diff"),
          E("diff", "jb"), E("st2", "jb"), E("jb", "res")])

# own: self join with rename: pairs of colleges in one state
D["lec02-self-join"] = dict(items=[
    T("Пары колледжей одного штата: два переименования и одно условие", 0, -70, 22, "#1971c2"),
    N("c1", "college", 0, 0, "db", 220, 90),
    N("c2", "college", 0, 190, "db", 220, 90),
    N("r1", "ρ C1(n1, s, e1)", 330, 0, "y", 250, 90),
    N("r2", "ρ C2(n2, s, e2)", 330, 190, "y", 250, 90),
    N("j", "⋈ natural join\nравные s", 710, 95, "g", 230, 90),
    N("sel", "σ n1 < n2", 1070, 95, "p", 220, 90),
    N("out", "(Berkeley, Stanford)", 1420, 95, "q", 250, 90),
    T("7 пар: каждый с собой и оба порядка", 710, 215, 18),
    T("осталась 1 пара из 7", 1070, 215, 18),
], edges=[E("c1", "r1"), E("c2", "r2"), E("r1", "j"), E("r2", "j"),
          E("j", "sel"), E("sel", "out")])

# own: expression tree for GPA of students applying to CS in California
D["lec02-expression-tree"] = dict(items=[
    T("Дерево выражения: GPA студентов, которые подали заявку на CS в Калифорнии", 0, -70, 22, "#1971c2"),
    N("top", "π gpa", 350, 0, "q", 250, 90),
    N("mid", "σ state = 'CA' и major = 'CS'", 350, 170, "p", 250, 100),
    N("jn", "⋈ естественное соединение\nтрёх отношений", 350, 350, "g", 250, 100),
    N("l1", "college", 0, 540, "db", 220, 90),
    N("l2", "apply", 365, 540, "db", 220, 90),
    N("l3", "student", 730, 540, "db", 220, 90),
], edges=[E("l1", "jn"), E("l2", "jn"), E("l3", "jn"), E("jn", "mid"), E("mid", "top")])

if __name__ == "__main__":
    run_all(D)
