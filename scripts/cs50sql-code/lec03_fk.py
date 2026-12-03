# Внешний ключ не даёт удалить родителя, на которого есть ссылки.
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE artists (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
con.execute("CREATE TABLE works (id INTEGER PRIMARY KEY, title TEXT NOT NULL)")
con.execute("""
    CREATE TABLE created (
        artist_id INTEGER REFERENCES artists (id),
        work_id INTEGER REFERENCES works (id)
    )
""")
con.execute("INSERT INTO artists VALUES (1, 'Li Yin'), (3, 'Unidentified artist')")
con.execute("INSERT INTO works VALUES (1, 'Farmers working at dawn')")
con.execute("INSERT INTO created VALUES (3, 1)")


def try_sql(label, sql):
    try:
        con.execute(sql)
        print(f"{label}: ok")
    except duckdb.Error as e:
        print(f"{label}: {type(e).__name__}: {str(e).splitlines()[0]}")


# 1. Ссылка на художника, которого нет
try_sql("вставка со ссылкой в пустоту", "INSERT INTO created VALUES (99, 1)")
# 2. Удаляем художника, на которого ссылается created
try_sql("удаление родителя", "DELETE FROM artists WHERE id = 3")
# 3. Каскад в DuckDB не поддержан
try_sql("ON DELETE CASCADE", """
    CREATE TABLE created2 (
        artist_id INTEGER REFERENCES artists (id) ON DELETE CASCADE
    )
""")
