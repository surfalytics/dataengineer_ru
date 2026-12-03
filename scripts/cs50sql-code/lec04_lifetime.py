# Сколько живут представление, временное представление и CTE.
# Нужен файл базы: так можно закрыть соединение и открыть его заново.
import os
import tempfile

import duckdb

path = os.path.join(tempfile.mkdtemp(), "demo.duckdb")


def try_query(con, sql):
    """Возвращает результат или первую строку ошибки."""
    try:
        return con.sql(sql).fetchall()
    except duckdb.Error as e:
        return str(e).splitlines()[0]


con = duckdb.connect(path)
con.sql("CREATE TABLE ratings (book_id INTEGER, rating INTEGER)")
con.sql("INSERT INTO ratings VALUES (1, 4), (1, 3), (2, 2)")
avg_sql = "SELECT book_id, AVG(rating) AS rating FROM ratings GROUP BY book_id"
con.sql("CREATE VIEW avg_saved AS " + avg_sql)
con.sql("CREATE TEMPORARY VIEW avg_temp AS " + avg_sql)

print("CTE в своём запросе:", con.sql("WITH a AS (SELECT 1 AS x) SELECT x FROM a").fetchall())
print("CTE в следующем запросе:", try_query(con, "SELECT x FROM a"))
print("Соединение 1, обычное представление:", try_query(con, "SELECT COUNT(*) FROM avg_saved"))
print("Соединение 1, временное представление:", try_query(con, "SELECT COUNT(*) FROM avg_temp"))
con.close()

con = duckdb.connect(path)  # новое соединение с тем же файлом
print("Соединение 2, обычное представление:", try_query(con, "SELECT COUNT(*) FROM avg_saved"))
print("Соединение 2, временное представление:", try_query(con, "SELECT COUNT(*) FROM avg_temp"))
