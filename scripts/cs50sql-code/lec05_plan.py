# План запроса: какие таблицы читает база и как (полный просмотр или индекс).
# Данные строим сами: 400 000 фильмов, 100 000 людей, 1 400 000 строк stars.
import re

import duckdb

con = duckdb.connect()
con.sql("""
    CREATE TABLE movies AS
    SELECT i AS id,
           CASE WHEN i = 317219 THEN 'Cars' ELSE 'Movie ' || i END AS title,
           1950 + i % 74 AS year
    FROM range(1, 400001) AS t(i)
""")
con.sql("""
    CREATE TABLE people AS
    SELECT i AS id,
           CASE WHEN i = 158 THEN 'Tom Hanks' ELSE 'Person ' || i END AS name
    FROM range(1, 100001) AS t(i)
""")
con.sql("""
    CREATE TABLE stars AS
    SELECT i % 100000 + 1 AS person_id, hash(i) % 400000 + 1 AS movie_id
    FROM range(1, 1400001) AS t(i)
""")


def scans(sql):
    """Список (таблица, тип чтения) из плана EXPLAIN ANALYZE."""
    text = con.sql("EXPLAIN ANALYZE " + sql).fetchone()[1]
    tables = re.findall(r"Table: (\w+)", text)
    types = re.findall(r"Type: (\w+ Scan)", text)
    return sorted(zip(tables, types))


cars = "SELECT * FROM movies WHERE title = 'Cars'"
hanks = """
    SELECT title FROM movies
    WHERE id IN (SELECT movie_id FROM stars
                 WHERE person_id = (SELECT id FROM people WHERE name = 'Tom Hanks'))
"""

print("Без индексов")
print(" cars :", scans(cars))
print(" hanks:", scans(hanks))

con.sql("CREATE INDEX title_index ON movies (title)")
con.sql("CREATE INDEX name_index ON people (name)")
con.sql("CREATE INDEX person_index ON stars (person_id)")

print("С индексами")
print(" cars :", scans(cars))
print(" hanks:", scans(hanks))
print(" строк в ответе:", len(con.sql(hanks).fetchall()))
