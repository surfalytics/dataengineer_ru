#!/usr/bin/env python3
"""Lecture 1 diagrams (CS50 SQL, Relating). Usage: lec01_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: ER diagram of our small library database (main diagram)
D["lec01-er-diagram"] = dict(items=[
    T("Наша база: таблицы и связи «один ко многим» (стрелка идёт от «одного» к «многим»)", 0, -70, 22, "#1971c2"),
    N("pub", "publishers\nid, publisher", 720, 0, "p", 250, 100),
    N("aut", "authors\nid, name", 0, 240, "p", 250, 100),
    N("aed", "authored\nauthor_id, book_id", 360, 240, "y", 250, 100),
    N("bok", "books\nid, title,\npublisher_id", 720, 240, "p", 250, 110),
    N("rat", "ratings\nbook_id, rating", 1080, 240, "g", 250, 100),
    N("trn", "translators\nid, name", 360, 480, "p", 250, 100),
    N("trd", "translated\ntranslator_id, book_id", 720, 480, "y", 250, 100),
    T("Жёлтые таблицы — связующие: они делают из двух связей «один ко многим» одну связь «многие ко многим»", 0, 620, 18),
], edges=[
    E("pub", "bok", "1:N"), E("aut", "aed", "1:N"), E("bok", "aed", "1:N"),
    E("bok", "rat", "1:N"), E("trn", "trd", "1:N"), E("bok", "trd", "1:N"),
])

# own: how a nested subquery walks across three tables
D["lec01-subquery-chain"] = dict(items=[
    T("Кто написал «Salt Roads»: SQL читают снаружи внутрь, а база выполняет изнутри наружу", 0, -70, 22, "#1971c2"),
    Z("Шаг 1 (внутренний подзапрос)", -20, 0, 320, 190),
    Z("Шаг 2", 450, 0, 320, 190),
    Z("Шаг 3 (внешний запрос)", 920, 0, 320, 190),
    N("s1", "books\ntitle = 'Salt Roads'\nдаёт id = 4", 0, 50, "p", 280, 110),
    N("s2", "authored\nbook_id = 4\nдаёт author_id = 13", 470, 50, "y", 280, 110),
    N("s3", "authors\nid = 13\nдаёт name = Olga Reiter", 940, 50, "g", 280, 110),
], edges=[E("s1", "s2", "id"), E("s2", "s3", "author_id")])

# own: which rows survive in each kind of JOIN
_keep = ("g", "остаётся")
_null = ("y", "остаётся,\nа справа NULL")
_nulr = ("y", "остаётся,\nа слева NULL")
_drop = ("n", "отбрасывается")
_rows = [
    ("JOIN\n(он же INNER JOIN)", [_drop, _keep, _drop]),
    ("LEFT JOIN", [_null, _keep, _drop]),
    ("RIGHT JOIN", [_drop, _keep, _nulr]),
    ("FULL JOIN", [_null, _keep, _nulr]),
]
_items = [
    T("Какие строки остаются после соединения sea_lions и migrations", 0, -70, 22, "#1971c2"),
    N("h1", "Только в sea_lions\n(106 Jolee)", 290, 0, "y", 300, 100),
    N("h2", "В обеих таблицах\n(101–105)", 620, 0, "g", 300, 100),
    N("h3", "Только в migrations\n(201 и 202)", 950, 0, "q", 300, 100),
]
for i, (label, cells) in enumerate(_rows):
    y = 140 + i * 120
    _items.append(N(f"r{i}", label, 0, y, "p", 250, 90))
    for j, (k, text) in enumerate(cells):
        _items.append(N(f"c{i}{j}", text, 290 + j * 330, y, k, 300, 90))
D["lec01-join-kinds"] = dict(items=_items, edges=[])

# own: set operations as a table of sets
_k = ("g", "входит")
_d = ("n", "не входит")
_srows = [
    ("UNION", [_k, _k, _k]),
    ("INTERSECT", [_d, _k, _d]),
    ("authors EXCEPT\ntranslators", [_k, _d, _d]),
    ("translators EXCEPT\nauthors", [_d, _d, _k]),
]
_sitems = [
    T("Кто попадает в результат: авторы и переводчики нашей базы", 0, -70, 22, "#1971c2"),
    N("h1", "Только авторы\n(5 имён)", 290, 0, "p", 300, 100),
    N("h2", "И автор, и переводчик\n(Ngozi Ade)", 620, 0, "y", 300, 100),
    N("h3", "Только переводчики\n(Sophie Hale,\nMargaret Cole)", 950, 0, "q", 300, 110),
]
for i, (label, cells) in enumerate(_srows):
    y = 150 + i * 120
    _sitems.append(N(f"r{i}", label, 0, y, "pu", 250, 90))
    for j, (k, text) in enumerate(cells):
        _sitems.append(N(f"c{i}{j}", text, 290 + j * 330, y, k, 300, 90))
D["lec01-set-operations"] = dict(items=_sitems, edges=[])

if __name__ == "__main__":
    run_all(D)
