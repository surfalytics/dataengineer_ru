#!/usr/bin/env python3
"""Chapter 0 (introduction) diagrams. Usage: ch00_diagrams.py [name ...]  (no args = all)
The trajectories chart is a scheme: shapes follow the idea of Figure I.1, the numbers are our own (see figures-ch00.md)."""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"


def dot(id, x, y, k="n"):
    """Tiny anchor node for chart lines."""
    return N(id, "", x, y, k, 8, 8)


def line(prefix, pts, k="n", dashed=False):
    """Polyline from tiny dots. Returns (items, edges)."""
    items = [dot(f"{prefix}{i}", x, y, k) for i, (x, y) in enumerate(pts)]
    edges = [E(f"{prefix}{i}", f"{prefix}{i + 1}", dashed=dashed, head=False) for i in range(len(pts) - 1)]
    return items, edges


# ---------- main: three findings -> the dilemma ----------
D["ch00-failure-framework"] = dict(items=[
    N("f1", "1. Sustaining и disruptive:\nтехнологии бывают\nдвух разных видов", 0, 0, "p", 300, 110),
    N("f2", "2. Технологии растут\nбыстрее, чем\nпотребности рынка", 380, 0, "p", 300, 110),
    N("f3", "3. Клиенты и финансы\nкомпании решают, какие\nинвестиции выглядят выгодными", 760, 0, "p", 320, 110),
    N("res", "Хорошая компания делает всё правильно:\nслушает клиентов, считает прибыль.\nИ теряет рынок (дилемма инноватора)", 340, 240, "r", 400, 120),
    T("Три вывода исследования", 0, -50, 20),
], edges=[E("f1", "res"), E("f2", "res"), E("f3", "res")])

# ---------- Fig I.1: trajectories (scheme) ----------
tr_items, tr_edges = [], []
for pref, pts, k in [
    ("hd", [(0, 150), (800, 100)], "r"),      # demand at the high end
    ("ld", [(0, 420), (800, 370)], "y"),      # demand at the low end
    ("su", [(0, 230), (800, 40)], "p"),       # sustaining technology
    ("di", [(200, 520), (800, 230)], "g"),    # disruptive technology
]:
    i_, e_ = line(pref, pts, k)
    tr_items += i_
    tr_edges += e_
ax_i, ax_e = line("ax", [(-20, 560), (-20, 0)], "n")
ay_i, ay_e = line("ay", [(-20, 560), (860, 560)], "n")
tr_items += ax_i + ay_i
tr_edges += ax_e + ay_e
tr_items += [
    T("Качество продукта", -30, -35, 18, GRAY),
    T("Время", 800, 575, 18, GRAY),
    T("Спрос в верхнем сегменте", 100, 82, 18, "#e03131"),
    T("Спрос в нижнем сегменте", 520, 405, 18, "#f08c00"),
    T("Sustaining technology:\nулучшения для текущих клиентов", 20, 0, 18, "#6741d9"),
    T("Disruptive technology:\nснизу, но растёт быстрее спроса", 440, 465, 18, "#2f9e44"),
    T("Disruptive technology догоняет\nосновных клиентов", 150, 270, 18, GRAY),
]
D["ch00-trajectories"] = dict(items=tr_items, edges=tr_edges)

# ---------- five principles ----------
rows = [
    ("Принцип 1 (гл. 5):\nкомпании зависят от клиентов\nи инвесторов", "Независимая организация\nдля disruptive technology"),
    ("Принцип 2 (гл. 6):\nмалые рынки не решают задачу\nроста больших компаний", "Организация, размер которой\nравен размеру рынка"),
    ("Принцип 3 (гл. 7):\nрынок, которого нет,\nнельзя проанализировать", "Discovery-driven planning:\nплан для обучения"),
    ("Принцип 4 (гл. 8):\nспособности организации\nопределяют её слабые места", "Найти, где живут процессы\nи ценности, и создать новые"),
    ("Принцип 5 (гл. 9):\nпредложение технологии может\nне совпасть со спросом", "Следить, как клиенты\nиспользуют продукт"),
]
fp_items, fp_edges = [], []
for i, (a, b) in enumerate(rows):
    y = i * 150
    fp_items += [N(f"p{i}", a, 0, y, "p", 400, 110), N(f"s{i}", b, 560, y, "g", 380, 110)]
    fp_edges.append(E(f"p{i}", f"s{i}", "ход"))
D["ch00-five-principles"] = dict(items=fp_items, edges=fp_edges)

if __name__ == "__main__":
    run_all(D)
