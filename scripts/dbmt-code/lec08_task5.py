# Ассоциация класса с самим собой: у главного кампуса не больше 2 филиалов
import duckdb
from lec08_task4 import violations

con = duckdb.connect()
con.sql("CREATE TABLE campus (name VARCHAR, home_campus VARCHAR)")
con.sql("""INSERT INTO campus VALUES
    ('UC Berkeley', NULL), ('Berkeley-A', 'UC Berkeley'), ('Berkeley-B', 'UC Berkeley'),
    ('Berkeley-C', 'UC Berkeley'), ('Texas A&M', NULL), ('A&M Galveston', 'Texas A&M')""")
# филиалы: у каждого ровно один главный кампус, он записан в той же строке
con.sql("CREATE VIEW satellite AS SELECT name, home_campus FROM campus WHERE home_campus IS NOT NULL")

print("Филиалов у главных кампусов:")
print(con.sql("""SELECT home_campus, count(*) AS n FROM satellite
                 GROUP BY home_campus ORDER BY 1""").fetchall())
print("Вне 0..2:", violations(con, "campus", "name", "satellite", "home_campus", 0, 2))
