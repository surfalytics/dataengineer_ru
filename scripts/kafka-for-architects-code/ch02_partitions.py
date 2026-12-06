"""Глава 2: ключ -> партиция, порядок внутри партиции, offset, перекос по ключу.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch02_partitions.py"""
import time
from confluent_kafka import Producer, Consumer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
admin = AdminClient({"bootstrap.servers": BOOT})


def recreate(topic, partitions):
    if topic in admin.list_topics(timeout=10).topics:
        admin.delete_topics([topic])[topic].result()
        time.sleep(2)
    for f in admin.create_topics([NewTopic(topic, num_partitions=partitions, replication_factor=1)]).values():
        f.result()


def make_producer():
    # murmur2_random: тот же хеш ключа, что в Java-клиенте
    return Producer({"bootstrap.servers": BOOT, "partitioner": "murmur2_random",
                     "enable.idempotence": True})


def send(topic, records):
    """Отправляет (ключ, значение) по порядку. Возвращает список (ключ, значение, партиция, offset)."""
    out = []

    def cb(err, msg):
        if err:
            raise RuntimeError(err)
        out.append((msg.key().decode(), msg.value().decode(), msg.partition(), msg.offset()))

    p = make_producer()
    for key, value in records:
        p.produce(topic, key=key, value=value, on_delivery=cb)
        p.poll(0)
    p.flush(10)
    return out


# --- 1. Баланс счетов: один счёт -> одна партиция, порядок обновлений сохраняется
recreate("ch02-balances", 3)
updates = [("ACC-1234", "2400"), ("ACC-1467", "9678"), ("ACC-9012", "1132"),
           ("ACC-1234", "2348"), ("ACC-1467", "9301"), ("ACC-5354", "1381")]
sent = send("ch02-balances", updates)

c = Consumer({"bootstrap.servers": BOOT, "group.id": "ch02-reader", "enable.auto.commit": False})
for part in (0, 1, 2):
    lo, hi = c.get_watermark_offsets(TopicPartition("ch02-balances", part), timeout=10)
    c.assign([TopicPartition("ch02-balances", part, lo)])
    print(f"партиция {part}:")
    for _ in range(hi - lo):
        m = c.poll(10)
        print(f"  offset {m.offset()}  {m.key().decode()}  {m.value().decode()}")
c.close()

keys_by_part = {}
for key, _, part, _ in sent:
    keys_by_part.setdefault(key, set()).add(part)
print("партиций на ключ:", {k: len(v) for k, v in sorted(keys_by_part.items())})

# --- 2. Перекос: ключ region, 80% заказов из East
recreate("ch02-orders-by-region", 3)
regions = ["East"] * 80 + ["Central"] * 10 + ["West"] * 10
sent = send("ch02-orders-by-region", [(r, f"order-{i}") for i, r in enumerate(regions)])
counts = {}
for _, _, part, _ in sent:
    counts[part] = counts.get(part, 0) + 1
print("ключ region, сообщений по партициям:", dict(sorted(counts.items())))

recreate("ch02-orders-by-id", 3)
sent = send("ch02-orders-by-id", [(f"order-{i}", r) for i, r in enumerate(regions)])
counts = {}
for _, _, part, _ in sent:
    counts[part] = counts.get(part, 0) + 1
print("ключ order id, сообщений по партициям:", dict(sorted(counts.items())))
