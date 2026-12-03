#!/usr/bin/env python3
"""Lecture 5 (BCNF) diagrams. Usage: lec05_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: map of the lecture (one step of the BCNF algorithm)
D["lec05-map"] = dict(items=[
    T("Алгоритм BCNF: делим, пока есть нарушение", 0, -60, 22, "#1971c2"),
    N("mega", "Одно большое отношение R\n+ функциональные зависимости", 0, 0, "p", 300, 110),
    N("chk", "Есть зависимость A → B,\nгде A не ключ?", 480, 0, "y", 300, 110),
    N("done", "Все части в BCNF.\nСоединение даёт R", 960, 0, "g", 300, 110),
    N("split", "Делим на две части:\nR1 = A ∪ B\nR2 = A ∪ остальные атрибуты", 480, 260, "q", 300, 130),
    T("Каждую из двух частей проверяем снова", 480, 430, 18),
], edges=[E("mega", "chk"), E("chk", "done", "нет"), E("chk", "split", "да")])

# own: decomposition tree of Student
D["lec05-student-steps"] = dict(items=[
    T("Student делим по трём нарушающим зависимостям", 0, -60, 22, "#1971c2"),
    N("st", "Student\nssn, name, addr, hs_code,\nhs_name, hs_city, gpa, priority", 0, 0, "n", 440, 110),
    N("s1", "S1: hs_code, hs_name,\nhs_city", 640, 0, "g", 360, 110),
    N("s2", "S2: ssn, name, addr,\nhs_code, gpa, priority", 0, 230, "n", 440, 110),
    N("s3", "S3: gpa, priority", 640, 230, "g", 360, 110),
    N("s4", "S4: ssn, name, addr,\nhs_code, gpa", 0, 460, "n", 440, 110),
    N("s5", "S5: ssn, name, addr, gpa", 640, 460, "g", 360, 110),
    N("s6", "S6: ssn, hs_code", 0, 690, "g", 440, 110),
], edges=[E("st", "s1", "hs_code"), E("st", "s2"),
          E("s2", "s3", "gpa"), E("s2", "s4"),
          E("s4", "s5", "ssn"), E("s4", "s6")])

# own: lossy join of R(a, b, c) split by the shared attribute b
D["lec05-lossy-join"] = dict(items=[
    T("Делим по b без зависимости: соединение даёт лишние строки", 0, -60, 22, "#1971c2"),
    N("r", "R(a, b, c)\n1  2  3\n4  2  5", 0, 150, "p", 260, 150),
    N("r1", "R1(a, b)\n1  2\n4  2", 480, 0, "p", 260, 140),
    N("r2", "R2(b, c)\n2  3\n2  5", 480, 300, "p", 260, 140),
    N("j", "R1 ⋈ R2\n1  2  3\n1  2  5  (лишняя)\n4  2  3  (лишняя)\n4  2  5", 960, 120, "r", 300, 210),
], edges=[E("r", "r1", "a, b"), E("r", "r2", "b, c"), E("r1", "j"), E("r2", "j")])

if __name__ == "__main__":
    run_all(D)
