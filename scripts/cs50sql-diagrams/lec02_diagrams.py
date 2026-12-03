#!/usr/bin/env python3
"""CS50 SQL lecture 2 (Designing) diagrams. Usage: lec02_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main diagram, steps of schema design
D["lec02-map"] = dict(items=[
    T("Как строится схема: шаги проектирования", 0, -60, 22, "#1971c2"),
    N("s1", "1. Нормализация\nрежем данные\nпо сущностям", 0, 0, "p", 240, 120),
    N("s2", "2. CREATE TABLE\nтаблицы и столбцы", 320, 0, "p", 240, 120),
    N("s3", "3. Типы данных\nINTEGER, VARCHAR,\nDECIMAL...", 640, 0, "y", 240, 120),
    N("s4", "4. Ключи\nPRIMARY KEY,\nFOREIGN KEY", 960, 0, "g", 240, 120),
    N("s5", "5. Ограничения\nстолбцов: NOT NULL,\nUNIQUE, CHECK, DEFAULT", 1280, 0, "g", 280, 120),
    N("s6", "6. ALTER TABLE\nи DROP TABLE:\nисправляем схему", 1640, 0, "q", 240, 120),
    T("Схему удобно хранить в файле schema.sql и пересоздавать целиком", 0, 190, 18),
], edges=[E("s1", "s2"), E("s2", "s3"), E("s3", "s4"), E("s4", "s5"), E("s5", "s6")])

# own: normalization of the flat table
D["lec02-normalize"] = dict(items=[
    T("Нормализация: одна плоская таблица становится тремя", 0, -110, 22, "#1971c2"),
    N("flat", "trips_flat\nid, name, station,\naction, fare, balance\n(имя и станция повторяются)", 0, 150, "r", 320, 160),
    N("riders", "riders\nid, name\n(человек)", 560, -40, "p", 300, 110),
    N("visits", "visits\nrider_id, station_id,\naction, fare, balance\n(событие)", 560, 190, "y", 300, 140),
    N("stations", "stations\nid, name, line\n(станция)", 560, 460, "p", 300, 110),
], edges=[E("flat", "riders"), E("flat", "visits"), E("flat", "stations"),
          E("visits", "riders", "rider_id → id", dashed=True),
          E("visits", "stations", "station_id → id", dashed=True)])

# own: SQLite affinity versus DuckDB strict types
D["lec02-types"] = dict(items=[
    T("Столбец INTEGER и два значения: '25' и 'abc'", 0, -60, 22, "#1971c2"),
    Z("SQLite: родство типов (type affinity)", -20, -10, 620, 420),
    Z("DuckDB: строгий тип", 660, -10, 620, 420),
    N("a1", "INSERT '25'\nв столбец INTEGER", 20, 60, "n", 240, 90),
    N("a2", "хранится число 25", 340, 60, "g", 240, 90),
    N("a3", "INSERT 'abc'\nв столбец INTEGER", 20, 260, "n", 240, 90),
    N("a4", "хранится текст 'abc'\n(без ошибки)", 340, 260, "y", 240, 90),
    N("b1", "INSERT '25'\nв столбец INTEGER", 700, 60, "n", 240, 90),
    N("b2", "хранится число 25", 1020, 60, "g", 240, 90),
    N("b3", "INSERT 'abc'\nв столбец INTEGER", 700, 260, "n", 240, 90),
    N("b4", "Conversion Error:\nзапись отклонена", 1020, 260, "r", 240, 90),
], edges=[E("a1", "a2"), E("a3", "a4"), E("b1", "b2"), E("b3", "b4")])

# own: where each constraint lives in the swipes table
D["lec02-constraints"] = dict(items=[
    T("Таблица swipes: какое правило стоит у каждого столбца", 0, -60, 22, "#1971c2"),
    N("c1", "id", 0, 0, "p", 220, 70),
    N("c2", "card_id", 0, 100, "p", 220, 70),
    N("c3", "station_id", 0, 200, "p", 220, 70),
    N("c4", "type", 0, 300, "p", 220, 70),
    N("c5", "datetime", 0, 400, "p", 220, 70),
    N("c6", "amount", 0, 500, "p", 220, 70),
    N("r1", "PRIMARY KEY: уникален и не NULL", 380, 0, "g", 520, 70),
    N("r2", "FOREIGN KEY: значение есть в cards(id)", 380, 100, "g", 520, 70),
    N("r3", "FOREIGN KEY: значение есть в stations(id)", 380, 200, "g", 520, 70),
    N("r4", "NOT NULL и CHECK: enter, exit или deposit", 380, 300, "y", 520, 70),
    N("r5", "NOT NULL и DEFAULT: текущее время", 380, 400, "y", 520, 70),
    N("r6", "NOT NULL и CHECK: amount не равен 0", 380, 500, "y", 520, 70),
    T("зелёные: ограничения таблицы", 960, 20, 18, "#2f9e44"),
    T("жёлтые: ограничения столбца", 960, 420, 18, "#f08c00"),
], edges=[E("c1", "r1"), E("c2", "r2"), E("c3", "r3"), E("c4", "r4"), E("c5", "r5"), E("c6", "r6")])

if __name__ == "__main__":
    run_all(D)
