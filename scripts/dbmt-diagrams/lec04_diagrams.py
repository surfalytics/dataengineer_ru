#!/usr/bin/env python3
"""Lecture 4 (Functional dependencies) diagrams. Usage: lec04_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: map of the lecture (main diagram)
D["lec04-map"] = dict(items=[
    T("Карта лекции: от одной зависимости к ключам и проектированию", 0, -50, 22, "#1971c2"),
    N("fd", "Функциональная\nзависимость A → B\nравные A дают равные B", 0, 150, "p", 270, 120),
    N("key", "Ключ:\nA определяет\nвсе атрибуты", 360, 0, "g", 250, 110),
    N("rul", "Правила вывода:\nрасщепление,\nобъединение,\nтранзитивность", 360, 150, "q", 250, 130),
    N("clo", "Замыкание A+:\nвсе, что определяет A", 360, 320, "y", 250, 110),
    N("keys", "Поиск всех ключей:\nпроверяем наборы\nот малых к большим", 720, 60, "g", 270, 120),
    N("fol", "Следует ли\nзависимость из набора:\nB входит в A+", 720, 260, "y", 270, 120),
    N("bc", "Дальше: BCNF\nи проектирование\nсхемы", 1080, 150, "pu", 250, 120),
], edges=[E("fd", "key"), E("fd", "rul"), E("fd", "clo"),
          E("clo", "keys"), E("clo", "fol"), E("key", "keys"),
          E("keys", "bc"), E("fol", "bc")])

# own: the template of two tuples
D["lec04-fd-template"] = dict(items=[
    T("Как читать A → B: две строки отношения R(A, B, C)", 0, -50, 22, "#1971c2"),
    N("ha", "Атрибуты A", 0, 0, "n", 260, 70),
    N("hb", "Атрибуты B", 340, 0, "n", 260, 70),
    N("hc", "Атрибуты C", 680, 0, "n", 260, 70),
    N("ta", "t: a", 0, 220, "p", 260, 90),
    N("tb", "t: b", 340, 220, "g", 260, 90),
    N("tc", "t: c1", 680, 220, "y", 260, 90),
    N("ua", "u: a", 0, 440, "p", 260, 90),
    N("ub", "u: b", 340, 440, "g", 260, 90),
    N("uc", "u: c2", 680, 440, "y", 260, 90),
], edges=[E("ha", "ta", head=False), E("hb", "tb", head=False), E("hc", "tc", head=False),
          E("ta", "ua", "A равны", head=False), E("tb", "ub", "B обязаны\nсовпасть", head=False),
          E("tc", "uc", "C любые", dashed=True, head=False)])

# own: closure of {ssn, hs_code} step by step
D["lec04-closure"] = dict(items=[
    T("Замыкание {ssn, hs_code}: шаг за шагом до всех атрибутов", 0, -50, 22, "#1971c2"),
    N("s0", "Начало:\nssn, hs_code", 0, 0, "n", 240, 110),
    N("s1", "+ s_name, address, gpa\nвсего 5 атрибутов", 500, 0, "p", 280, 110),
    N("s2", "+ priority\nвсего 6 атрибутов", 1040, 0, "q", 260, 110),
    N("s3", "+ hs_name, hs_city\nвсе 8 атрибутов", 1560, 0, "g", 280, 110),
    N("key", "Значит, {ssn, hs_code}\n— ключ отношения student", 1560, 230, "y", 280, 110),
], edges=[E("s0", "s1", "ssn → s_name,\naddress, gpa"), E("s1", "s2", "gpa → priority"),
          E("s2", "s3", "hs_code →\nhs_name, hs_city"), E("s3", "key", "A+ = все")])

if __name__ == "__main__":
    run_all(D)
