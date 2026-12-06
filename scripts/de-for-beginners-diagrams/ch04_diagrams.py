#!/usr/bin/env python3
"""Chapter 4 (SQL Fundamentals) diagrams. Usage: ch04_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: logical order of query processing (main diagram of the chapter)
D["ch04-query-order"] = dict(items=[
    T("Порядок обработки запроса: сначала строки, потом группы, потом результат", 0, -50, 22, "#1971c2"),
    N("from", "1. FROM / JOIN\nберём таблицы\nи соединяем их", 0, 0, "db", 240, 110),
    N("where", "2. WHERE\nотбрасываем\nстроки", 300, 0, "y", 240, 110),
    N("group", "3. GROUP BY\nсобираем строки\nв группы", 600, 0, "pu", 240, 110),
    N("having", "4. HAVING\nотбрасываем\nгруппы по агрегату", 900, 0, "y", 240, 110),
    N("select", "5. SELECT\nсчитаем столбцы,\nагрегаты, псевдонимы", 900, 220, "g", 240, 110),
    N("order", "6. ORDER BY\nсортируем\nрезультат", 600, 220, "p", 240, 110),
    N("limit", "7. LIMIT\nоставляем первые\nN строк", 300, 220, "p", 240, 110),
    T("WHERE работает со строками до группировки, HAVING — с группами после неё", 0, 390, 20, "#495057"),
], edges=[E("from", "where"), E("where", "group"), E("group", "having"),
          E("having", "select"), E("select", "order"), E("order", "limit")])

# Fig 4-1..4-4: four JOIN types, redrawn with our tables
D["ch04-joins"] = dict(items=[
    N("cust", "customers\n1 Ada Herbert\n2 Grace Turing\n3 Alan Hopper\n4 Margaret Bill", 0, 0, "db", 300, 150),
    N("ord", "orders (customer_id)\n101 → клиент 1\n102 → клиент 1\n103 → клиент 2\n104 → клиент 5", 700, 0, "db", 300, 150),
    T("Результат каждого JOIN по customer_id", 0, 215, 22, "#1971c2"),
    N("inner", "INNER JOIN\nтолько пары с совпадением\n101, 102, 103: 3 строки", 0, 270, "g", 480, 120),
    N("left", "LEFT JOIN\nвсе клиенты, заказы если есть\n3 пары + Alan и Margaret с NULL: 5 строк", 520, 270, "p", 480, 120),
    N("right", "RIGHT JOIN\nвсе заказы, клиенты если есть\n3 пары + заказ 104 с NULL: 4 строки", 0, 430, "pu", 480, 120),
    N("full", "FULL OUTER JOIN\nвсё из обеих таблиц\n3 пары + 2 клиента + заказ 104: 6 строк", 520, 430, "y", 480, 120),
], edges=[E("cust", "ord", "customer_id", head=False)])

# own: GROUP BY collapses rows, window functions keep them
D["ch04-group-vs-window"] = dict(items=[
    N("src", "staff_sales\n8 строк\nemployee, region, sales", 0, 150, "db", 280, 130),
    N("grp", "GROUP BY region\n2 строки: West 3200, East 2000\nстроки сжаты", 560, 0, "p", 460, 130),
    N("win", "SUM(sales) OVER (PARTITION BY region)\n8 строк, у каждой итог региона\nстроки сохранены", 560, 300, "g", 460, 130),
], edges=[E("src", "grp"), E("src", "win")])

# own: ROW_NUMBER vs RANK vs DENSE_RANK on ties (region West)
_rows = [("David 900", 1, 1, 1), ("Eve 800", 2, 2, 2), ("Frank 800", 3, 2, 2), ("Grace 700", 4, 4, 3)]
_items = [
    N("h0", "Сотрудник\nи продажи", 0, 0, "n", 220, 70),
    N("h1", "ROW_NUMBER", 250, 0, "n", 220, 70),
    N("h2", "RANK", 500, 0, "n", 220, 70),
    N("h3", "DENSE_RANK", 750, 0, "n", 220, 70),
]
for i, (name, a, b, c) in enumerate(_rows):
    y = 100 + i * 90
    tie = name.startswith(("Eve", "Frank"))
    _items.append(N(f"r{i}n", name, 0, y, "db", 220, 70))
    _items.append(N(f"r{i}a", str(a), 250, y, "p", 220, 70))
    _items.append(N(f"r{i}b", str(b), 500, y, "y" if tie else ("r" if name.startswith("Grace") else "p"), 220, 70))
    _items.append(N(f"r{i}c", str(c), 750, y, "y" if tie else "g", 220, 70))
_items.append(T("Ничья у Eve и Frank: RANK пропускает место 3, DENSE_RANK идёт без пропусков", 0, 470, 20, "#495057"))
D["ch04-rank-ties"] = dict(items=_items, edges=[])

if __name__ == "__main__":
    run_all(D)
