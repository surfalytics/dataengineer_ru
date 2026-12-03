#!/usr/bin/env python3
"""Lecture 4 diagrams (CS50 SQL, Представления и CTE). Usage: lec04_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main map: three tables -> query -> view, four uses of a view
D["lec04-view-idea"] = dict(items=[
    T("Представление: запрос, сохранённый под именем", 0, -70, 22, "#1971c2"),
    N("authors", "authors\nid, name", 0, 0, "p", 250, 90),
    N("authored", "authored\nauthor_id, book_id", 0, 140, "p", 250, 90),
    N("books", "books\nid, title, year", 0, 280, "p", 250, 90),
    N("query", "Запрос\nSELECT name, title\nFROM ... JOIN ... JOIN ...", 400, 130, "y", 300, 110),
    N("view", "Представление longlist\nname, title\n(виртуальная таблица:\nсвоих строк нет)", 920, 120, "g", 300, 130),
    N("u1", "Упростить", 100, 520, "n", 220, 80),
    N("u2", "Агрегировать", 400, 520, "n", 220, 80),
    N("u3", "Разбить на части", 700, 520, "n", 220, 80),
    N("u4", "Защитить", 1000, 520, "n", 220, 80),
], edges=[E("authors", "query"), E("authored", "query"), E("books", "query"),
          E("query", "view", "CREATE VIEW"),
          E("view", "u1"), E("view", "u2"), E("view", "u3"), E("view", "u4")])

# own: lifetimes of view, temporary view and CTE
D["lec04-lifetimes"] = dict(items=[
    T("Сколько живёт запрос с именем", 0, -70, 22, "#1971c2"),
    N("v", "VIEW\nпредставление", 0, 0, "g", 300, 100),
    N("t", "TEMPORARY VIEW\nвременное представление", 400, 0, "y", 300, 100),
    N("c", "CTE\nWITH имя AS (...)", 800, 0, "q", 300, 100),
    T("живёт в схеме базы,\nпока его не удалят", 0, 130, 18),
    T("живёт до закрытия\nсоединения с базой", 400, 130, 18),
    T("живёт ровно\nодин запрос", 800, 130, 18),
], edges=[E("v", "t"), E("t", "c")])

# own: soft delete through a view and an INSTEAD OF trigger
D["lec04-soft-delete"] = dict(items=[
    T("Удаление через представление", 0, -70, 22, "#1971c2"),
    N("del", "DELETE FROM\ncurrent_collections", 0, 0, "r", 300, 100),
    N("trg", "Триггер INSTEAD OF\n(SQLite, PostgreSQL;\nв DuckDB нет)", 420, 0, "y", 300, 110),
    N("upd", "UPDATE collections\nSET deleted = 1\nWHERE id = OLD.id", 840, 0, "g", 300, 110),
    N("err", "Без триггера: ошибка\n«представление\nнельзя менять»", 0, 230, "n", 300, 110),
    N("view", "Представление\ncurrent_collections\nWHERE deleted = 0", 420, 230, "p", 300, 110),
    N("tbl", "Таблица collections\nстрока осталась,\ndeleted = 1", 880, 230, "p", 300, 110),
], edges=[E("del", "trg"), E("trg", "upd"), E("del", "err", dashed=True),
          E("upd", "tbl"), E("tbl", "view", "фильтр")])

if __name__ == "__main__":
    run_all(D)
