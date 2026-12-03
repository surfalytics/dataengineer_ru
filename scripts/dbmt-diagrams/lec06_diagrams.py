#!/usr/bin/env python3
"""Lecture 6 (multivalued dependencies and 4NF) diagrams. Usage: lec06_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# ---------- main map of the lecture ----------
D["lec06-map"] = dict(items=[
    T("Как зависимости ведут к нормальным формам", 0, -60, 24, "#1971c2"),
    N("fd", "Функциональные\nзависимости\nA → B", 0, 0, "p", 280, 120),
    N("bcnf", "BCNF\nлевая часть —\nключ", 460, 0, "g", 280, 120),
    N("mvd", "Многозначные\nзависимости\nA →→ B", 0, 260, "pu", 280, 120),
    N("nf4", "4NF\nлевая часть любой\nнетривиальной MVD — ключ", 460, 260, "g", 340, 120),
    N("split", "Декомпозиция:\n(A, B) и\n(A, остальное)", 920, 260, "y", 280, 120),
    T("4NF сильнее BCNF: каждое отношение в 4NF уже в BCNF", 0, 430, 20, "#868e96"),
], edges=[E("fd", "bcnf", "даёт"), E("mvd", "nf4", "даёт"), E("nf4", "split", "чиним"), E("fd", "mvd", "частный случай", dashed=True)])

# ---------- tuples t, u -> generated v, w ----------
D["lec06-mvd-tuples"] = dict(items=[
    T("A →→ B: если есть t и u с равным A, то есть и v, и w", 0, -60, 24, "#1971c2"),
    T("столбцы:  A | B | остальное", 0, 10, 20, "#868e96"),
    N("given", "t:  a   b1   r1\nu:  a   b2   r2", 0, 60, "p", 300, 140),
    N("v", "v:  a   b1   r2\n(B из t, остальное из u)", 560, 0, "g", 340, 110),
    N("w", "w:  a   b2   r1\n(B из u, остальное из t)", 560, 190, "g", 340, 110),
], edges=[E("given", "v", "порождает"), E("given", "w", "порождает")])

# ---------- decomposition of example 2 ----------
D["lec06-decompose-ex2"] = dict(items=[
    T("Пример 2: от одного отношения к трём в 4NF", 0, -60, 24, "#1971c2"),
    N("r", "R\nssn, college, date,\nmajor, hobby", 450, 0, "p", 280, 120),
    N("a1", "A1\nssn, college,\ndate, major", 150, 220, "pu", 280, 120),
    N("a2", "A2\nssn, college,\ndate, hobby", 750, 220, "pu", 280, 120),
    N("a4", "A4\nssn, college,\nmajor", 0, 440, "g", 280, 120),
    N("a3", "A3\nssn, college,\ndate", 450, 440, "g", 280, 120),
    N("a5", "A5\nssn, college,\nhobby", 900, 440, "g", 280, 120),
    T("шаг 1: MVD ssn, college, date →→ major", 0, 170, 18, "#1971c2"),
    T("шаг 2: FD ssn, college → date", 0, 570, 18, "#1971c2"),
], edges=[E("r", "a1", "MVD"), E("r", "a2", "MVD"), E("a1", "a4", "FD"), E("a1", "a3", "FD"), E("a2", "a3", "FD"), E("a2", "a5", "FD")])

if __name__ == "__main__":
    run_all(D)
