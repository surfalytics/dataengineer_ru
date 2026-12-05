"""Глава 11: шаг пайплайна, как его запускает Airflow: CTAS через Python-клиент trino."""
import trino

conn = trino.dbapi.connect(host="localhost", port=8086, user="demo")
cur = conn.cursor()


def run(sql):
    cur.execute(sql)
    return cur.fetchall()


run("CREATE SCHEMA IF NOT EXISTS memory.ch11")
run("DROP TABLE IF EXISTS memory.ch11.segment_stats")
run("""
    CREATE TABLE memory.ch11.segment_stats AS
    SELECT mktsegment, count(*) AS customers, round(avg(acctbal), 2) AS avg_balance
    FROM tpch.tiny.customer
    GROUP BY mktsegment
""")
for row in run("SELECT * FROM memory.ch11.segment_stats ORDER BY mktsegment"):
    print(row)
