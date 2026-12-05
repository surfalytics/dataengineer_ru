"""Глава 11, задание 2: запрос с параметром через Python-клиент trino."""
import trino

conn = trino.dbapi.connect(host="localhost", port=8086, user="demo")
cur = conn.cursor()
cur.execute(
    "SELECT orders_count FROM memory.ch11.orders_summary WHERE orderpriority = ?",
    ("1-URGENT",),
)
print(cur.fetchone()[0])
