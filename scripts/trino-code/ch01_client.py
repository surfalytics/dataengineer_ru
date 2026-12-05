"""Глава 1: federated query через Python-клиент trino (tpch + memory в одном запросе)."""
import trino

conn = trino.dbapi.connect(host="localhost", port=8086, user="demo")
cur = conn.cursor()
cur.execute("""
    SELECT m.manager, count(*) AS customers
    FROM tpch.tiny.customer AS c
    JOIN tpch.tiny.nation AS n ON c.nationkey = n.nationkey
    JOIN tpch.tiny.region AS r ON n.regionkey = r.regionkey
    JOIN memory.ch01.region_manager AS m ON r.name = m.region
    GROUP BY m.manager
    ORDER BY customers DESC, m.manager
""")
for manager, customers in cur.fetchall():
    print(manager, customers)
