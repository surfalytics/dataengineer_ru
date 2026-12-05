"""Глава 3: клиентская библиотека trino (Python). Подключаемся, задаём source и смотрим свой запрос в system.runtime.queries."""
import trino

conn = trino.dbapi.connect(
    host="localhost", port=8086, user="demo",
    catalog="tpch", schema="tiny",
    source="ch03-demo",  # так запрос виден в Web UI, как applicationNamePrefix в JDBC
)
cur = conn.cursor()

cur.execute("SELECT regionkey, name FROM region ORDER BY regionkey")
for row in cur.fetchall():
    print(row)

cur.execute("SELECT DISTINCT \"user\", source FROM system.runtime.queries WHERE source = 'ch03-demo'")
print(cur.fetchall())
