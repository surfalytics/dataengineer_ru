#!/usr/bin/env python3
"""Chapter 7 (Follow the Money) diagrams. Usage: ch07_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- main: expected (even) vs real (power law) returns ----------
# bars are boxes aligned at the baseline y=420
def bar(i, x, h, color, w=90):
    return N(i, str(i[-1]), x, 420 - h, color, w, h)

D["ch07-power-law-vs-normal"] = dict(items=[
    T("Ожидание: доходы компаний примерно равны", 0, -60, 22, "#1971c2"),
    bar("a1", 0, 70, "p"), bar("a2", 110, 110, "p"), bar("a3", 220, 150, "p"),
    bar("a4", 330, 110, "p"), bar("a5", 440, 70, "p"),
    T("Реальность: степенной закон", 700, -60, 22, "#e03131"),
    N("b1", "1", 700, 60, "r", 130, 360),
    bar("b2", 850, 40, "y", 70), bar("b3", 940, 35, "y", 70),
    bar("b4", 1030, 30, "y", 70), bar("b5", 1120, 25, "y", 70),
    T("Одна компания приносит больше, чем все остальные вместе", 700, 450, 18, GRAY),
], edges=[])

# ---------- Instagram arithmetic ----------
D["ch07-instagram-math"] = dict(items=[
    N("i1", "Чек в Instagram\n$250 000 (2010)", 0, 0, "p", 320, 110),
    N("i2", "Facebook покупает\nза $1 млрд (2012)", 560, 0, "g", 320, 110),
    N("i3", "Фонд получает\n$78 млн (312x)", 1120, 0, "g", 320, 110),
    N("i4", "Размер фонда\n$1,5 млрд", 1120, 240, "q", 320, 110),
    N("i5", "Нужно 19 таких Instagram,\nчтобы выйти в ноль", 480, 240, "r", 320, 110),
], edges=[E("i1", "i2", "через 2 года"), E("i2", "i3", "доля фонда"),
          E("i3", "i4", "сравним с"), E("i4", "i5", "$1,5 млрд / $78 млн")])

# ---------- portfolio of 10 companies over time ----------
D["ch07-portfolio-years"] = dict(items=[
    N("y0", "Старт\n10 компаний выглядят\nпохоже", 0, 0, "p", 340, 130),
    N("y1", "Годы 2-5\nОдни падают, другие растут,\nразница не ясна", 500, 0, "y", 340, 130),
    N("y2", "Год 10\nОдна доминирует,\nвсе остальные позади", 1000, 0, "r", 340, 130),
], edges=[E("y0", "y1", "время"), E("y1", "y2", "время")])

if __name__ == "__main__":
    run_all(D)
