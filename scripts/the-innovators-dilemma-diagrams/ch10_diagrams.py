#!/usr/bin/env python3
"""Chapter 10 (electric car case) diagrams. Usage: ch10_diagrams.py [name ...]  (no args = all)
The trajectories chart is a scheme: shapes follow the book (flat demand, steeper technology), numbers are our own."""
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


# ---------- main: four questions of the manager ----------
D["ch10-four-questions"] = dict(items=[
    N("q1", "1. Это disruptive\ntechnology?", 0, 0, "p", 260, 90),
    N("q2", "2. Где первый\nрынок?", 330, 0, "p", 260, 90),
    N("q3", "3. Какие продукт,\nтехнология и каналы?", 660, 0, "p", 260, 90),
    N("q4", "4. Какая\nорганизация?", 990, 0, "p", 260, 90),
    N("a1", "Да: спрос растёт\nмедленнее технологии,\nсвойства «другие»", 0, 190, "y", 260, 120),
    N("a2", "Не в основном\nсегменте: ищем\nпробами, план обучения", 330, 190, "y", 260, 120),
    N("a3", "Простой, дешёвый,\nбез прорыва в батареях,\nновые каналы", 660, 190, "y", 260, 120),
    N("a4", "Независимая\nорганизация, малая,\nс давлением на cash", 990, 190, "g", 260, 120),
    T("Автор рассуждает как менеджер программы электромобиля в крупном автопроизводителе", 0, 350, 18),
], edges=[E("q1", "q2"), E("q2", "q3"), E("q3", "q4"),
          E("q1", "a1"), E("q2", "a2"), E("q3", "a3"), E("q4", "a4")])

# ---------- Fig 10.1: trajectories (scheme) ----------
tr_items, tr_edges = [], []
for pref, pts, k in [
    ("md", [(0, 250), (700, 232)], "r"),        # market demand, <1% per year
    ("ev", [(0, 430), (700, 130)], "y"),        # electric vehicle, 2-4% per year
]:
    i_, e_ = line(pref, pts, k)
    tr_items += i_
    tr_edges += e_
ax_i, ax_e = line("ax", [(-20, 480), (-20, 60)], "n")
tr_items += ax_i
tr_edges += ax_e
tr_items += [
    T("Качество продукта\n(дальность, разгон)", -20, 10, 18, GRAY),
    T("Время", 330, 490, 18, GRAY),
    T("Спрос основного рынка:\nрост меньше 1% в год", 60, 180, 18, "#e03131"),
    T("Электромобиль:\nрост 2-4% в год", 60, 380, 18, "#f08c00"),
    T("Сегодня электромобиль\nниже спроса, но линия круче.\nПо оценке автора, дальность\nпересечёт спрос около 2015,\nразгон около 2020", 520, 300, 18, GRAY),
]
D["ch10-trajectories"] = dict(items=tr_items, edges=tr_edges)

# ---------- two approaches: mainstream automakers vs the author ----------
rows = [
    ("Рынок", "Основной сегмент:\nминивэн, Ranger", "Новый рынок, где слабости\nстановятся силой"),
    ("Продукт", "Копия бензиновой машины,\n1 600 фунтов батарей", "Простой, надёжный,\nдешёвый, быстро меняется"),
    ("Технология", "Ждут прорыва\nв батареях", "Проверенные компоненты,\nпрорыв не нужен"),
    ("Каналы", "Обычные дилеры", "Новые каналы сбыта"),
    ("Организация", "Внутри основной\nкомпании", "Независимая малая\nорганизация"),
]
ap_items = [
    T("Как делают Chrysler и Ford", 0, -50, 20, "#e03131"),
    T("Что предлагает автор", 620, -50, 20, "#2f9e44"),
]
ap_edges = []
for i, (name, left, right) in enumerate(rows):
    y = i * 150
    ap_items += [
        N(f"l{i}", left, 0, y, "r", 360, 100),
        N(f"r{i}", right, 620, y, "g", 360, 100),
        T(name, 400, y + 38, 18, GRAY),
    ]
    ap_edges.append(E(f"l{i}", f"r{i}", dashed=True))
D["ch10-two-approaches"] = dict(items=ap_items, edges=ap_edges)

if __name__ == "__main__":
    run_all(D)
