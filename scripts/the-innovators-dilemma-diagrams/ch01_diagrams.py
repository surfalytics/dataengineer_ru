#!/usr/bin/env python3
"""Chapter 1 (hard disk drive industry) diagrams. Usage: ch01_diagrams.py [name ...]  (no args = all)
Charts are schemes: lines use the growth rates from the book, the start points are our own (see figures-ch01.md)."""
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


# ---------- main: who leads in which kind of change ----------
D["ch01-who-leads"] = dict(items=[
    Z("Sustaining technology: лучше для текущих клиентов", -20, -70, 600, 400),
    N("s1", "Тонкоплёночные\nголовки и диски", 0, 0, "p", 250, 90),
    N("s2", "Winchester, RLL,\nмагниторезистивные\nголовки", 310, 0, "p", 250, 100),
    N("sr", "Первыми были\nуже сильные компании\n(в каждом случае)", 155, 190, "g", 260, 100),
    T("Сложно и дорого, но клиенты ждут именно этого", 20, 300, 18),
    Z("Disruptive technology: меньше диски, другие свойства", 640, -70, 640, 400),
    N("d1", "Диски 8, 5,25\nи 3,5 дюйма", 660, 0, "y", 250, 90),
    N("d2", "Диски\n1,8 дюйма", 970, 0, "y", 250, 90),
    N("dr", "Первыми были\nновички рынка\n(в каждом случае)", 815, 190, "r", 260, 100),
    T("8 дюймов: через 2 года 4 из 6 производителей новички. 5,25: 80%. 1,8: 98% рынка", 660, 300, 18),
], edges=[E("s1", "sr"), E("s2", "sr"), E("d1", "dr"), E("d2", "dr")])

# ---------- Fig 1.4: S-curves of head technologies ----------
sc_items, sc_edges = [], []
for pref, pts, k in [
    ("f", [(0, 430), (70, 410), (140, 370), (210, 320), (270, 290), (330, 280)], "p"),
    ("t", [(170, 430), (230, 405), (300, 355), (370, 295), (440, 250), (500, 240)], "y"),
    ("m", [(400, 430), (460, 405), (530, 345), (600, 265), (670, 175), (740, 130)], "g"),
]:
    i_, e_ = line(pref, pts, k)
    sc_items += i_
    sc_edges += e_
a_i, a_e = line("tr", [(0, 440), (740, 120)], "n", dashed=True)
sc_items += a_i
sc_edges += a_e
sc_items += [
    T("Плотность записи (масштаб логарифмический)", -10, 40, 18, GRAY),
    T("Время: 1975 ... 1995", 280, 470, 18, GRAY),
    T("Ферритовые головки,\nоксидные диски", 0, 215, 18, "#1971c2"),
    T("Тонкоплёночные\nголовки и диски", 330, 345, 18, "#f08c00"),
    T("Магниторезистивные\nголовки", 600, 60, 18, "#2f9e44"),
    T("Пунктир: прежний темп улучшения.\nКаждая новая кривая держит его.", 800, 230, 18, GRAY),
]
D["ch01-s-curves"] = dict(items=sc_items, edges=sc_edges)

# ---------- Fig 1.7: trajectories (scheme, log scale) ----------
tr_items, tr_edges = [], []
for pref, pts, k in [
    ("md", [(0, 380), (900, 233)], "r"),       # mainframe demand, 15% per year
    ("s14", [(0, 330), (900, 121)], "r"),      # 14-inch supply, 22% per year
    ("nd", [(180, 470), (900, 283)], "y"),     # minicomputer demand, 25% per year
    ("s8", [(180, 490), (900, 178)], "y"),     # 8-inch supply, 40-45% per year
]:
    i_, e_ = line(pref, pts, k)
    tr_items += i_
    tr_edges += e_
ax_i, ax_e = line("ax", [(-20, 540), (-20, 60)], "n")
ay_i, ay_e = line("ay", [(-20, 540), (940, 540)], "n")
tr_items += ax_i + ay_i
tr_edges += ax_e + ay_e
tr_items += [
    T("Ёмкость диска\n(лог. шкала)", -30, 10, 18, GRAY),
    T("1975", -20, 555, 18, GRAY), T("1990", 880, 555, 18, GRAY),
    T("14 дюймов: предложение, +22% в год", 20, 195, 18, "#e03131"),
    T("Mainframe: потребность, +15% в год", 0, 385, 18, "#e03131"),
    T("Мини-компьютеры: потребность, +25% в год", 580, 430, 18, "#f08c00"),
    T("8 дюймов: предложение, +40% в год и больше", 230, 15, 18, "#f08c00"),
    T("1978-80: 8 дюймов слабее,\nно мини-ПК нужна компактность", 240, 485, 18, GRAY),
    T("Середина 1980-х: 8 дюймов\nдогоняют потребность mainframe", 540, 55, 18, GRAY),
]
D["ch01-trajectories"] = dict(items=tr_items, edges=tr_edges)

# ---------- Seagate and the 3.5-inch drive ----------
D["ch01-seagate-timeline"] = dict(items=[
    N("a", "1984\nRodime (Шотландия)\nвыпускает первый\n3,5-дюймовый диск", 0, 0, "p", 280, 120),
    N("b", "Начало 1985\nинженеры Seagate\nпоказывают клиентам\nпрототипы", 380, 0, "p", 280, 120),
    N("c", "Клиенты хотят 40-60 МБ,\nа у 3,5 дюйма 20 МБ.\nМаркетинг и руководство\nзакрывают программу", 760, 0, "r", 320, 120),
    N("d", "1987\nConner начинает продажи\nдля ноутбуков, первый год\n113 млн $, почти всё Compaq", 760, 220, "y", 320, 120),
    N("e", "Начало 1988\nSeagate выпускает 3,5 дюйма:\nтраектория уже пересекла\nспрос настольных ПК", 380, 220, "g", 280, 120),
    T("К 1991 году почти ни один 3,5-дюймовый диск Seagate не ушёл производителям ноутбуков.", 0, 380, 18),
], edges=[E("a", "b"), E("b", "c"), E("c", "d"), E("d", "e")])

if __name__ == "__main__":
    run_all(D)
