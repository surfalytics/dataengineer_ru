#!/usr/bin/env python3
"""Глава 8 (Trino): диаграммы. Usage: python3 scripts/trino-diagrams/ch08_diagrams.py [name ...]"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- Полное имя таблицы и источник метаданных ----------
D["ch08-name-hierarchy"] = dict(items=[
    T("datalake.web.page_views", 120, -70, 26, "#1971c2"),
    N("cat", "catalog\ndatalake", 0, 0, "p", 240, 100),
    N("sch", "schema\nweb", 360, 0, "g", 240, 100),
    N("tbl", "table\npage_views", 720, 0, "y", 240, 100),
    N("con", "connector\n(Hive, PostgreSQL, Kafka)", 0, 240, "q", 240, 110),
    N("src", "Источник метаданных\nmetastore, база, настройка", 360, 240, "db", 300, 110),
    T("Trino сам ничего не хранит: схемы и таблицы ему отдаёт connector.", 0, 420, 20, GRAY),
], edges=[E("cat", "sch"), E("sch", "tbl"), E("con", "cat"), E("con", "src")])

# ---------- Как работает представление ----------
D["ch08-view-flow"] = dict(items=[
    N("q", "Запрос пользователя\nSELECT * FROM view", 0, 130, "y", 280, 100),
    N("t", "Trino", 420, 130, "g", 200, 100),
    N("ms", "Metastore\nхранит текст запроса view", 420, 340, "db", 300, 100),
    N("a", "catalog A\nтаблицы", 820, 20, "db", 240, 90),
    N("b", "catalog B\nтаблицы", 820, 250, "db", 240, 90),
    T("Trino берёт определение из metastore и выполняет его, как будто запрос написали вручную.", 0, 500, 20, GRAY),
], edges=[E("q", "t"), E("t", "ms"), E("t", "a"), E("t", "b")])

# ---------- Порядок фильтров ----------
D["ch08-clause-order"] = dict(items=[
    N("f", "FROM и JOIN\nисходные строки", 0, 0, "p", 240, 100),
    N("w", "WHERE\nфильтр строк", 340, 0, "y", 240, 100),
    N("g", "GROUP BY\nсклеивает в группы", 680, 0, "g", 260, 100),
    N("h", "HAVING\nфильтр групп", 1040, 0, "y", 240, 100),
    N("o", "ORDER BY и LIMIT\nпорядок и срез", 1380, 0, "q", 280, 100),
    T("WHERE работает до группировки, по отдельным строкам. HAVING работает после, по готовым группам.", 0, 170, 20, GRAY),
], edges=[E("f", "w"), E("w", "g"), E("g", "h"), E("h", "o")])

if __name__ == "__main__":
    run_all(D)
