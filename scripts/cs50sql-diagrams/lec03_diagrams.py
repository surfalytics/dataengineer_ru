#!/usr/bin/env python3
"""Lecture 3 diagrams (CS50 SQL, Writing). Usage: lec03_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: map of the lecture, three write commands, guards, SELECT reads
D["lec03-write-map"] = dict(items=[
    T("Запись данных: три команды, защита и реакция", 0, -200, 22, "#1971c2"),
    N("ins", "INSERT\nдобавить строки", 0, 0, "g", 250, 100),
    N("upd", "UPDATE\nизменить значения", 0, 170, "y", 250, 100),
    N("del", "DELETE\nудалить строки", 0, 340, "r", 250, 100),
    N("tbl", "Таблица\ncollections", 420, 170, "p", 250, 100),
    N("sel", "SELECT\nчитает, не меняет", 840, 170, "n", 250, 100),
    N("con", "Ограничения:\nNOT NULL, UNIQUE,\nFOREIGN KEY", 420, 400, "q", 250, 120),
    N("trg", "Триггер (SQLite)\nреагирует на запись", 420, -130, "pu", 250, 100),
], edges=[E("ins", "tbl"), E("upd", "tbl"), E("del", "tbl"),
          E("tbl", "sel", "читает"),
          E("con", "tbl", "проверяют"),
          E("trg", "tbl", "после записи", dashed=True)])

# own: CSV import through a staging table
D["lec03-csv-staging"] = dict(items=[
    T("Импорт через промежуточную таблицу", 0, -60, 22, "#1971c2"),
    N("csv", "Файл new_items.csv\nстолбцы: title,\naccession_number, acquired\n(без id)", 0, 0, "n", 280, 130),
    N("stg", "Промежуточная таблица\nstaging\n(те же три столбца)", 580, 0, "y", 280, 130),
    N("col", "Таблица collections\nid выдаёт\nпоследовательность", 1160, 0, "g", 280, 130),
    N("drp", "DROP TABLE staging\nпосле копирования", 580, 260, "r", 280, 100),
], edges=[E("csv", "stg", "read_csv"),
          E("stg", "col", "INSERT ... SELECT"),
          E("stg", "drp")])

# own: deleting a parent row, two steps versus cascade
D["lec03-fk-delete"] = dict(items=[
    T("Удаление художника, на которого есть ссылки", 0, -60, 22, "#1971c2"),
    N("art", "artists\nid, name\n3 — Unidentified artist", 0, 0, "p", 280, 130),
    N("cre", "created\nartist_id, collection_id", 480, 0, "y", 280, 130),
    N("col", "collections\nid, title, ...", 1000, 0, "p", 280, 130),
    N("s1", "Шаг 1\nDELETE FROM created\nубрать ссылки", 0, 300, "g", 280, 120),
    N("s2", "Шаг 2\nDELETE FROM artists\nтеперь можно", 480, 300, "g", 280, 120),
    N("cas", "ON DELETE CASCADE\nодин шаг, ссылки удалит база\n(в DuckDB нет)", 1000, 300, "n", 280, 120),
], edges=[E("cre", "art", "artist_id"), E("cre", "col", "collection_id"),
          E("s1", "s2", "потом")])

if __name__ == "__main__":
    run_all(D)
