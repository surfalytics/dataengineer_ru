"""Глава 1: commit log. Два независимых подписчика, продолжение с места остановки и replay.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch01_commit_log.py"""
import time
from confluent_kafka import Producer, Consumer
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
TOPIC = "ch01-addresses"
GROUPS = ["ch01-billing", "ch01-orders", "ch01-replay"]

admin = AdminClient({"bootstrap.servers": BOOT})
if TOPIC in admin.list_topics(timeout=10).topics:
    admin.delete_topics([TOPIC])[TOPIC].result()
    time.sleep(2)
for f in admin.create_topics([NewTopic(TOPIC, num_partitions=3, replication_factor=1)]).values():
    f.result()
for g, f in admin.delete_consumer_groups(GROUPS).items():  # чистим старые offset групп
    try:
        f.result()
    except Exception:
        pass

producer = Producer({"bootstrap.servers": BOOT, "acks": "all"})


def publish(events):
    for key, value in events:
        producer.produce(TOPIC, key=key, value=value)
    producer.flush(10)


def read(group, expected):
    """Читает expected сообщений группой group, фиксирует offset commit и возвращает [(ключ, значение)]."""
    consumer = Consumer({"bootstrap.servers": BOOT, "group.id": group,
                         "auto.offset.reset": "earliest", "enable.auto.commit": False})
    consumer.subscribe([TOPIC])
    got, deadline = [], time.time() + 60
    while len(got) < expected and time.time() < deadline:
        msg = consumer.poll(1.0)
        if msg is not None and not msg.error():
            got.append((msg.key().decode(), msg.value().decode()))
    consumer.commit(asynchronous=False)
    consumer.close()
    return got


def state(messages):
    """Текущее состояние: последнее значение по каждому ключу (внутри ключа порядок сохраняется)."""
    result = {}
    for key, value in messages:
        result[key] = value
    return dict(sorted(result.items()))


first = [("cust-1", "Maple St 123"), ("cust-2", "Oak Ave 5"), ("cust-1", "Pine Rd 70"),
         ("cust-3", "Elm St 1"), ("cust-2", "Oak Ave 9"), ("cust-1", "Pine Rd 7")]  # Pine Rd 70 — ошибка
publish(first)
print(f"в логе {len(first)} сообщений; ошибочное 'Pine Rd 70' удалить нельзя, поэтому послали исправление")

billing = read("ch01-billing", len(first))
orders = read("ch01-orders", len(first))
print(f"ch01-billing прочитала {len(billing)}, ch01-orders прочитала {len(orders)}: каждая группа видит все сообщения")
print("состояние у billing:", state(billing))

publish([("cust-3", "Elm St 2"), ("cust-4", "Birch Ln 4")])
new_only = read("ch01-billing", 2)
print(f"ch01-billing после новых событий прочитала {len(new_only)}: продолжила с сохранённого offset")

replay = read("ch01-replay", len(first) + 2)
print(f"ch01-replay (новая группа) прочитала {len(replay)} с начала")
print("состояние после replay:", state(replay))
