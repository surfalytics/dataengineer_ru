#!/usr/bin/env python3
"""Lecture 5 diagrams (CS50 SQL, Индексы и план запроса). Usage: lec05_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main map of the lecture: faster queries, less space, many queries at once
D["lec05-map"] = dict(items=[
    T("Оптимизация: быстрее, меньше, одновременно", 0, -70, 22, "#1971c2"),
    N("slow", "Медленный запрос:\nполный просмотр\nтаблицы", 0, 160, "r", 260, 110),
    N("index", "Индекс\n(B-tree)", 400, 0, "g", 260, 90),
    N("cover", "covering index:\nвсе столбцы в индексе", 400, 150, "g", 260, 90),
    N("partial", "partial index:\nтолько нужные строки", 400, 300, "g", 260, 90),
    N("plan", "План запроса:\nEXPLAIN", 800, 150, "y", 260, 90),
    N("cost", "Цена: место на диске\nи медленная вставка", 800, 300, "n", 260, 90),
    N("vac", "VACUUM:\nвернуть место файлу", 1200, 300, "p", 260, 90),
    N("tx", "Транзакция\n(ACID)", 400, 520, "q", 260, 90),
    N("race", "Состояние гонки:\nдва запроса сразу", 800, 520, "r", 260, 90),
    N("lock", "Блокировки:\nshared и exclusive", 1200, 520, "q", 260, 90),
], edges=[E("slow", "index"), E("slow", "cover"), E("slow", "partial"),
          E("index", "plan"), E("cover", "plan"),
          E("partial", "cost"), E("cost", "vac"),
          E("tx", "race"), E("race", "lock")])

# own: B-tree of nine movie titles from the lecture and the link to table rows
D["lec05-btree"] = dict(items=[
    T("B-tree: корень указывает, в какой лист идти", 0, -70, 22, "#1971c2"),
    N("root", "Корень\nFrozen | Soul", 420, 0, "y", 300, 100),
    N("l1", "Лист 1\nCars | Cars 3 | Frozen", 0, 260, "g", 300, 100),
    N("l2", "Лист 2\nLuca | Ratatouille | Soul", 420, 260, "g", 300, 100),
    N("l3", "Лист 3\nToy Story | Turning Red\n| WALL-E", 840, 260, "g", 300, 110),
    N("tbl", "Таблица movies: строки в исходном порядке\n(лист хранит номер строки)", 280, 520, "p", 580, 100),
], edges=[E("root", "l1", "до Frozen"), E("root", "l2", "до Soul"), E("root", "l3", "после Soul"),
          E("l1", "tbl", "№ строки", dashed=True), E("l2", "tbl", "", dashed=True),
          E("l3", "tbl", "", dashed=True)])

# own: plan of the Tom Hanks query: three table reads, before and after indexes
D["lec05-hanks-plan"] = dict(items=[
    T("Запрос про Tom Hanks: три чтения таблиц", 0, -70, 22, "#1971c2"),
    Z("Без индексов", -20, 0, 1240, 190),
    N("a1", "people\nname = 'Tom Hanks'\nполный просмотр", 0, 50, "r", 300, 110),
    N("a2", "stars\nperson_id = id\nполный просмотр", 440, 50, "r", 300, 110),
    N("a3", "movies\nid IN (...)\nполный просмотр", 900, 50, "r", 300, 110),
    Z("С индексами", -20, 260, 1240, 190),
    N("b1", "people\nname_index\nпоиск по индексу", 0, 310, "g", 300, 110),
    N("b2", "stars\nperson_index\nпоиск по индексу", 440, 310, "g", 300, 110),
    N("b3", "movies\nпервичный ключ\n(в DuckDB: hash join)", 900, 310, "y", 300, 110),
], edges=[E("a1", "a2", "id"), E("a2", "a3", "movie_id"),
          E("b1", "b2", "id"), E("b2", "b3", "movie_id")])

# own: race condition: two transfers at once vs one after another
D["lec05-race"] = dict(items=[
    T("Два перевода Charlie: одновременно и по очереди", 0, -70, 22, "#1971c2"),
    Z("Без транзакций: оба видят баланс 30", -20, 0, 1240, 190),
    N("r1", "Перевод 1\nпроверка: 30 ≥ 30", 0, 50, "n", 260, 100),
    N("r2", "Перевод 2\nпроверка: 30 ≥ 30", 330, 50, "n", 260, 100),
    N("r3", "Оба добавляют\nпо 30 Alice", 660, 50, "r", 240, 100),
    N("r4", "Alice: 60\nденьги из воздуха", 970, 50, "r", 210, 100),
    Z("В транзакциях: изоляция", -20, 260, 1240, 190),
    N("s1", "Перевод 1\nCOMMIT", 0, 310, "g", 260, 100),
    N("s2", "Перевод 2\nвидит конфликт", 330, 310, "y", 260, 100),
    N("s3", "ROLLBACK", 660, 310, "n", 240, 100),
    N("s4", "Alice: 30\nденьги не созданы", 970, 310, "g", 210, 100),
], edges=[E("r1", "r2"), E("r2", "r3"), E("r3", "r4"),
          E("s1", "s2"), E("s2", "s3"), E("s3", "s4")])

if __name__ == "__main__":
    run_all(D)
