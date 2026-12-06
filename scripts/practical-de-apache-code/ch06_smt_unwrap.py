"""Глава 6, часть 2: SMT делает плоское сообщение, а имитация sink применяет события к индексу по ключу."""
import json
import time
import uuid
from collections import Counter

import psycopg
import requests
from confluent_kafka import Consumer
from confluent_kafka.admin import AdminClient

PG = dict(host="localhost", port=5442, user="postgres", password="postgres")
CONNECT = "http://localhost:8283"
KAFKA = "localhost:9292"
FIELDS = ("id", "name", "category", "price", "inventory")


def pg(dbname):
    return psycopg.connect(dbname=dbname, autocommit=True, **PG)


def cleanup():
    """Удаляем наши коннекторы, ждём, пока слоты освободятся, и удаляем слоты."""
    for name in requests.get(f"{CONNECT}/connectors").json():
        if name.startswith("ch06-"):
            requests.delete(f"{CONNECT}/connectors/{name}")
    con = pg("postgres")
    for _ in range(60):
        busy = con.execute("select count(*) from pg_replication_slots "
                           "where slot_name like 'ch06%' and active").fetchone()[0]
        if busy == 0:
            break
        time.sleep(1)
    for (slot,) in con.execute("select slot_name from pg_replication_slots "
                               "where slot_name like 'ch06%'").fetchall():
        con.execute("select pg_drop_replication_slot(%s)", (slot,))
    con.close()


def setup_items():
    """База ch06 и таблица items: 1000 товаров, одинаковые при каждом запуске."""
    root = pg("postgres")
    if not root.execute("select 1 from pg_database where datname = 'ch06'").fetchone():
        root.execute("create database ch06")
    root.close()
    con = pg("ch06")
    for (pub,) in con.execute("select pubname from pg_publication where pubname like 'ch06%'").fetchall():
        con.execute(f"drop publication {pub}")
    con.execute("drop table if exists items")
    con.execute("""create table items (
        id serial primary key, name varchar(100), category varchar(100), price numeric(7,2),
        inventory int, inventory_updated_at timestamp, created_at timestamp, updated_at timestamp)""")
    con.execute("""insert into items
        select i, 'item-' || i, (array['gadgets','widgets','doodads','clearance'])[1 + i % 4],
               round((10 + (i * 37) % 490) + 0.99, 2), 100 + (i * 53) % 900,
               timestamp '2025-06-04 06:26:00', timestamp '2025-06-04 06:26:00', timestamp '2025-06-04 06:26:00'
        from generate_series(1, 1000) i""")
    return con


def reset_topic(topic):
    admin = AdminClient({"bootstrap.servers": KAFKA})
    if topic in admin.list_topics(timeout=10).topics:
        admin.delete_topics([topic])[topic].result(30)
        while topic in admin.list_topics(timeout=10).topics:
            time.sleep(0.5)


def start_connector(tag, extra=None):
    """Регистрируем Debezium-коннектор. Имя новое при каждом запуске: Connect помнит offset по имени."""
    reset_topic(f"ch06{tag}.public.items")
    name = f"ch06-{tag}-{uuid.uuid4().hex[:6]}"
    config = {
        "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
        "database.hostname": "postgres", "database.port": "5432",
        "database.user": "postgres", "database.password": "postgres", "database.dbname": "ch06",
        "topic.prefix": f"ch06{tag}", "table.include.list": "public.items",
        "plugin.name": "pgoutput", "slot.name": f"ch06_{tag}_slot",
        "publication.name": f"ch06_{tag}_pub", "publication.autocreate.mode": "filtered",
        "decimal.handling.mode": "double",
        "key.converter": "org.apache.kafka.connect.json.JsonConverter",
        "key.converter.schemas.enable": "false",
        "value.converter": "org.apache.kafka.connect.json.JsonConverter",
        "value.converter.schemas.enable": "false",
        **(extra or {}),
    }
    requests.put(f"{CONNECT}/connectors/{name}/config", json=config).raise_for_status()
    for _ in range(60):
        status = requests.get(f"{CONNECT}/connectors/{name}/status")
        if status.ok and status.json()["tasks"] and status.json()["tasks"][0]["state"] == "RUNNING":
            return name
        time.sleep(1)
    raise RuntimeError("коннектор не запустился")


def open_consumer(topic):
    admin = AdminClient({"bootstrap.servers": KAFKA})
    for _ in range(60):
        if topic in admin.list_topics(timeout=10).topics:
            break
        time.sleep(1)
    consumer = Consumer({"bootstrap.servers": KAFKA, "group.id": "ch06-" + uuid.uuid4().hex[:8],
                         "auto.offset.reset": "earliest", "enable.auto.commit": False})
    consumer.subscribe([topic])
    return consumer


def read(consumer, n, timeout=90):
    """Читаем ровно n сообщений: список (ключ, значение). Значение None — это tombstone."""
    out, end = [], time.time() + timeout
    while len(out) < n and time.time() < end:
        msg = consumer.poll(1.0)
        if msg is None or msg.error():
            continue
        value = json.loads(msg.value()) if msg.value() is not None else None
        out.append((json.loads(msg.key()), value))
    if len(out) < n:
        raise RuntimeError(f"прочитано {len(out)} из {n}")
    return out


def pick(row):
    return None if row is None else {k: row[k] for k in FIELDS}


# --- 1. Два коннектора на одной таблице: настройки SMT по умолчанию и с tombstone ---
cleanup()
con = setup_items()
SMT = {"transforms": "unwrap,extractKey",
       "transforms.unwrap.type": "io.debezium.transforms.ExtractNewRecordState",
       "transforms.extractKey.type": "org.apache.kafka.connect.transforms.ExtractField$Key",
       "transforms.extractKey.field": "id",
       "include.schema.changes": "false"}
start_connector("smta", SMT)
start_connector("smtb", {**SMT, "transforms.unwrap.delete.tombstone.handling.mode": "tombstone"})
sinks = {}
for tag in ("smta", "smtb"):
    consumer = open_consumer(f"ch06{tag}.public.items")
    sinks[tag] = (consumer, dict(read(consumer, 1000)))  # snapshot: ключ -> плоская строка

# --- 2. Изменения в Postgres ---
con.execute("update items set inventory = inventory - 1 where id = 100")
con.execute("insert into items values (1001, 'item-1001', 'gadgets', 99.99, 500, "
            "timestamp '2025-06-04 06:26:00', timestamp '2025-06-04 06:26:00', timestamp '2025-06-04 06:26:00')")
con.execute("delete from items where id = 1000")
truth = {i: inv for i, inv in con.execute("select id, inventory from items")}

# --- 3. «Sink»: ключ -> документ, tombstone удаляет документ (так ведёт себя OpenSearch sink) ---
for tag, expected in (("smta", 2), ("smtb", 3)):
    consumer, index = sinks[tag]
    for key, value in read(consumer, expected):
        if value is None:
            index.pop(key, None)
        else:
            index[key] = value
    docs = {k: v["inventory"] for k, v in index.items()}
    stale = sorted(set(docs) - set(truth))
    wrong = sorted(k for k in docs if k in truth and docs[k] != truth[k])
    print(f"{tag}: документов {len(docs)}, в Postgres {len(truth)}, лишние id {stale}, разные inventory {wrong}")
    consumer.close()
print("документ 100:", pick(sinks["smtb"][1][100]))
print("ключ — число, значение — плоская строка без before/after")
cleanup()
