# Ограничения: база не даёт записать плохие данные, а таблица Excel даёт
import sqlite3


def make_db(foreign_keys):
    con = sqlite3.connect(":memory:")
    if foreign_keys:
        con.execute("PRAGMA foreign_keys = ON")  # в SQLite по умолчанию выключено
    con.execute("""
        CREATE TABLE shows (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            year NUMERIC
        )""")
    con.execute("""
        CREATE TABLE ratings (
            show_id INTEGER NOT NULL,
            rating REAL NOT NULL,
            FOREIGN KEY (show_id) REFERENCES shows (id)
        )""")
    con.execute("INSERT INTO shows VALUES (386676, 'The Office', 2005)")
    return con


def try_sql(con, sql):
    try:
        con.execute(sql)
        print("ok      :", sql)
    except sqlite3.IntegrityError as error:
        print("ОШИБКА  :", sql)
        print("          ", error)


con = make_db(foreign_keys=True)
try_sql(con, "INSERT INTO shows VALUES (1, NULL, 2020)")
try_sql(con, "INSERT INTO shows VALUES (386676, 'Другое шоу', 2020)")
try_sql(con, "INSERT INTO ratings VALUES (999, 8.0)")

print("--- то же без PRAGMA foreign_keys")
con = make_db(foreign_keys=False)
try_sql(con, "INSERT INTO ratings VALUES (999, 8.0)")
