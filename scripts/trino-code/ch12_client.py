"""Глава 12: источник запроса, ID запроса и ошибка по лимиту памяти (Python-клиент trino)."""
import re

import trino
from trino.exceptions import TrinoQueryError


def connect(**kwargs):
    return trino.dbapi.connect(host="localhost", port=8086, user="demo", **kwargs)


# 1. Запрос с понятным источником (source) и тегом клиента (client_tags).
conn = connect(source="ch12-demo", client_tags=["adhoc-queries"])
cur = conn.cursor()
cur.execute("SELECT count(*) FROM tpch.tiny.orders")
print("строк в orders:", cur.fetchall()[0][0])

# ID запроса: YYYYMMDD_HHMMSS_счётчик_идентификатор-coordinator
query_id = cur.query_id
print("формат ID верный:", bool(re.fullmatch(r"\d{8}_\d{6}_\d{5}_\w{5}", query_id)))

# Тот же запрос в системной таблице: именно её показывает Web UI.
cur2 = connect().cursor()
cur2.execute(
    "SELECT \"user\", source, state, resource_group_id FROM system.runtime.queries WHERE query_id = ?",
    (query_id,),
)
print(cur2.fetchall())

# 2. Лимит памяти на узел: запрос завершается ошибкой, а не занимает всю память.
conn = connect(session_properties={"query_max_memory_per_node": "1MB"})
cur = conn.cursor()
try:
    cur.execute(
        "SELECT orderkey, count(*) AS lines FROM tpch.sf1.lineitem "
        "GROUP BY orderkey ORDER BY lines DESC, orderkey LIMIT 3"
    )
    cur.fetchall()
except TrinoQueryError as e:
    print("ошибка:", e.error_name)
