"""Глава 7: Postgres -> Debezium -> Kafka -> ClickHouse (движок Kafka + MergeTree + materialized view).
В конце запускаем два запроса дашборда так же, как app.py в книге (clickhouse_connect + pandas)."""
import time
import uuid

import clickhouse_connect
import psycopg
import requests
from confluent_kafka.admin import AdminClient, NewTopic

PG = dict(host="localhost", port=5442, user="postgres", password="postgres")
CONNECT = "http://localhost:8283"
KAFKA = "localhost:9292"
TOPIC = "ch07.public.purchases"


def pg(dbname):
    return psycopg.connect(dbname=dbname, autocommit=True, **PG)


def cleanup():
    """Удаляем старые коннекторы ch07, ждём, пока слот освободится, потом удаляем слот и publication."""
    for name in requests.get(f"{CONNECT}/connectors").json():
        if name.startswith("ch07-"):
            requests.delete(f"{CONNECT}/connectors/{name}")
    con = pg("postgres")
    for _ in range(60):
        busy = con.execute("select count(*) from pg_replication_slots "
                           "where slot_name like 'ch07%' and active").fetchone()[0]
        if busy == 0:
            break
        time.sleep(1)
    for (slot,) in con.execute("select slot_name from pg_replication_slots where slot_name like 'ch07%'").fetchall():
        con.execute("select pg_drop_replication_slot(%s)", (slot,))
    if not con.execute("select 1 from pg_database where datname = 'ch07'").fetchone():
        con.execute("create database ch07")
    con.close()


def setup_source():
    """Таблица purchases с полем campaign_id. Публикации старых запусков удаляем."""
    con = pg("ch07")
    for (pub,) in con.execute("select pubname from pg_publication where pubname like 'ch07%'").fetchall():
        con.execute(f"drop publication {pub}")
    con.execute("drop table if exists purchases")
    con.execute("""create table purchases (
        id serial primary key, user_id bigint, item_id bigint, campaign_id text,
        status smallint default 1, quantity int default 1, purchase_price decimal(12,2),
        deleted boolean default false,
        created_at timestamp default current_timestamp, updated_at timestamp default current_timestamp)""")
    return con


def reset_topic():
    admin = AdminClient({"bootstrap.servers": KAFKA})
    if TOPIC in admin.list_topics(timeout=10).topics:
        admin.delete_topics([TOPIC])[TOPIC].result(30)
        while TOPIC in admin.list_topics(timeout=10).topics:
            time.sleep(0.5)
    admin.create_topics([NewTopic(TOPIC, num_partitions=1, replication_factor=1)])[TOPIC].result(30)


def start_connector():
    """Новое имя при каждом запуске: Kafka Connect помнит offset по имени коннектора."""
    name = f"ch07-purchases-{uuid.uuid4().hex[:6]}"
    config = {
        "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
        "database.hostname": "postgres", "database.port": "5432",
        "database.user": "postgres", "database.password": "postgres", "database.dbname": "ch07",
        "topic.prefix": "ch07", "table.include.list": "public.purchases",
        "plugin.name": "pgoutput", "slot.name": "ch07_slot",
        "publication.name": "ch07_pub", "publication.autocreate.mode": "filtered",
        "decimal.handling.mode": "double", "include.schema.changes": "false",
        "transforms": "unwrap",
        "transforms.unwrap.type": "io.debezium.transforms.ExtractNewRecordState",
        "key.converter": "org.apache.kafka.connect.json.JsonConverter",
        "key.converter.schemas.enable": "false",
        "value.converter": "org.apache.kafka.connect.json.JsonConverter",
        "value.converter.schemas.enable": "false",
    }
    requests.put(f"{CONNECT}/connectors/{name}/config", json=config).raise_for_status()
    for _ in range(60):
        status = requests.get(f"{CONNECT}/connectors/{name}/status")
        if status.ok and status.json()["tasks"] and status.json()["tasks"][0]["state"] == "RUNNING":
            return name
        time.sleep(1)
    raise RuntimeError("коннектор не запустился")


def wait_count(ch, table, expected, timeout=90):
    end = time.time() + timeout
    while time.time() < end:
        n = ch.query(f"select count() from {table}").result_rows[0][0]
        if n >= expected:
            return n
        time.sleep(1)
    raise RuntimeError(f"{table}: {n} строк из {expected}")


# --- 1. Источник, topic и коннектор (только purchases, как в книге) ---
cleanup()
src = setup_source()
reset_topic()
name = start_connector()
state = requests.get(f"{CONNECT}/connectors/{name}/status").json()
print("коннектор:", state["connector"]["state"], "| task:", state["tasks"][0]["state"], "| topic:", TOPIC)

# --- 2. ClickHouse: Kafka-таблица, MergeTree и materialized view ---
ch = clickhouse_connect.get_client(host="localhost", port=8223, username="default", password="clickhouse")
ch.command("create database if not exists ch07")
for obj in ("kf_mv_purchases", "kf_mv_latest", "kf_purchases_raw", "kf_purchases", "kf_purchases_latest"):
    ch.command(f"drop table if exists ch07.{obj}")
COLS = """id Int32, user_id Int64, item_id Int64, campaign_id String, status Int16, quantity Int32,
    purchase_price Decimal(12, 2), deleted Bool, created_at DateTime64(6), updated_at DateTime64(6)"""
RAW = COLS.replace("created_at DateTime64(6), updated_at DateTime64(6)", "created_at Int64, updated_at Int64")
# Debezium шлёт время числом микросекунд. DateTime64 из такого числа не читается, поэтому в raw берём Int64
CONVERT = """id, user_id, item_id, campaign_id, status, quantity, purchase_price, deleted,
    fromUnixTimestamp64Micro(created_at) as created_at, fromUnixTimestamp64Micro(updated_at) as updated_at"""
group = "ch07-ch-" + uuid.uuid4().hex[:8]  # новая группа при каждом запуске, иначе ClickHouse ждёт старого участника
ch.command(f"""create table ch07.kf_purchases_raw ({RAW}) engine = Kafka
    settings kafka_broker_list = 'kafka:9092', kafka_topic_list = '{TOPIC}',
             kafka_group_name = '{group}', kafka_format = 'JSONEachRow', kafka_num_consumers = 1""")
ch.command(f"create table ch07.kf_purchases ({COLS}) engine = MergeTree order by id")
ch.command(f"create materialized view ch07.kf_mv_purchases to ch07.kf_purchases as select {CONVERT} from ch07.kf_purchases_raw")
# своё дополнение: вторая таблица хранит только последнюю версию строки
ch.command(f"create table ch07.kf_purchases_latest ({COLS}) engine = ReplacingMergeTree(updated_at) order by id")
ch.command(f"create materialized view ch07.kf_mv_latest to ch07.kf_purchases_latest as select {CONVERT} from ch07.kf_purchases_raw")
print("ClickHouse: таблицы kf_purchases_raw (Kafka), kf_purchases (MergeTree) и две materialized view созданы")

# --- 3. Нагрузка: 200 покупок, 12 товаров, время от 0 до 29 часов назад. Каждая 17-я помечена deleted ---
src.execute("""insert into purchases (user_id, item_id, campaign_id, quantity, purchase_price, deleted, created_at, updated_at)
    select 100 + i % 50, 300 + (i * 5) % 12, 'FLASH2025', 1 + i % 3,
           round(9.99 + ((i * 5) % 12) * 5, 2), i % 17 = 0,
           (now() at time zone 'utc') - (i % 30) * interval '1 hour',
           (now() at time zone 'utc') - (i % 30) * interval '1 hour'
    from generate_series(1, 200) i""")
print("строк в ClickHouse после нагрузки:", wait_count(ch, "ch07.kf_purchases", 200))

# --- 4. Два запроса дашборда, как в app.py ---
hourly = ch.query_df("""
    select toStartOfHour(created_at) as hour, sum(quantity) as total_sales
    from ch07.kf_purchases
    where deleted = 0 and created_at >= now() - interval 24 hour
    group by hour order by hour asc""")
print("почасовой запрос: часов =", len(hourly), "| продано штук =", int(hourly["total_sales"].sum()))
by_age = ch.query_df("""
    select dateDiff('hour', toStartOfHour(created_at), toStartOfHour(now())) as hours_ago, sum(quantity) as total_sales
    from ch07.kf_purchases
    where deleted = 0 and created_at >= now() - interval 24 hour
    group by hours_ago order by hours_ago asc limit 5""")
print("последние часы (hours_ago, штук):", list(zip(by_age["hours_ago"], by_age["total_sales"])))
top = ch.query_df("""
    select item_id, sum(quantity) as total_quantity, sum(quantity * purchase_price) as total_revenue
    from ch07.kf_purchases group by item_id order by total_revenue desc limit 10""")
print("топ-10 товаров по выручке:")
print(top.to_string(index=False))

# --- 5. Обновление строки: MergeTree хранит обе версии, ReplacingMergeTree с FINAL даёт последнюю ---
src.execute("update purchases set status = 2, updated_at = now() at time zone 'utc' where id = 1")
print("строк в kf_purchases после update:", wait_count(ch, "ch07.kf_purchases", 201))
wait_count(ch, "ch07.kf_purchases_latest", 201)
latest = ch.query("select count(), countIf(status = 2) from ch07.kf_purchases_latest final").result_rows[0]
print("kf_purchases_latest FINAL: строк =", latest[0], "| со status = 2 :", latest[1])

# --- 6. Убираем за собой: коннектор и слот ---
requests.delete(f"{CONNECT}/connectors/{name}")
