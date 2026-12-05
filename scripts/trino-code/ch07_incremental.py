"""Глава 7: инкрементальная загрузка с водяной меткой (watermark), как с offset в Kafka."""
import trino

conn = trino.dbapi.connect(host="localhost", port=8086, user="demo")
cur = conn.cursor()


def run(sql):
    cur.execute(sql)
    return cur.fetchall()


run("CREATE SCHEMA IF NOT EXISTS memory.ch07")
run("DROP TABLE IF EXISTS memory.ch07.orders_inc")
run("""CREATE TABLE memory.ch07.orders_inc AS
       SELECT orderkey, orderdate, totalprice FROM tpch.tiny.orders WHERE false""")


def load_new(source_cutoff):
    """Грузит только строки новее водяной метки. source_cutoff имитирует, сколько данных уже пришло."""
    mark = run("SELECT coalesce(max(orderdate), DATE '1900-01-01') FROM memory.ch07.orders_inc")[0][0]
    run(f"""INSERT INTO memory.ch07.orders_inc
            SELECT orderkey, orderdate, totalprice FROM tpch.tiny.orders
            WHERE orderdate > DATE '{mark}' AND orderdate < DATE '{source_cutoff}'""")
    total = run("SELECT count(*) FROM memory.ch07.orders_inc")[0][0]
    return mark, total


for cutoff in ["1995-01-01", "1997-01-01", "1997-01-01"]:
    mark, total = load_new(cutoff)
    print(f"источник до {cutoff}: метка была {mark}, строк в таблице {total}")
