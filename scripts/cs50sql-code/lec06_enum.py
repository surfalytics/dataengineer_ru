# ENUM в DuckDB: значение вне списка не пройдёт. VARCHAR(n) длину не ограничивает
import duckdb

con = duckdb.connect()
con.execute("CREATE TYPE line_name AS ENUM ('blue', 'green', 'orange', 'red')")
con.execute("CREATE TABLE stations (name VARCHAR(8), line line_name)")
con.execute("INSERT INTO stations VALUES ('Harvard', 'red')")
try:
    con.execute("INSERT INTO stations VALUES ('Kendall/MIT', 'purple')")
except duckdb.Error as e:
    print("Ошибка:", str(e).splitlines()[0])

con.execute("INSERT INTO stations VALUES ('очень-длинное-название-станции', 'blue')")
print("VARCHAR(8) принял строку длиной", con.sql("SELECT max(length(name)) FROM stations").fetchone()[0])
