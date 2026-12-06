"""Глава 3: ключ сообщения решает, в какую партицию оно попадёт.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch03_keys.py"""
from confluent_kafka import Producer, Consumer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
TOPIC = "ch03-profiles"

admin = AdminClient({"bootstrap.servers": BOOT})
if TOPIC in admin.list_topics(timeout=10).topics:
    admin.delete_topics([TOPIC])[TOPIC].result()
    import time
    time.sleep(2)
for f in admin.create_topics([NewTopic(TOPIC, num_partitions=3, replication_factor=1)]).values():
    f.result()

# murmur2_random: тот же хеш ключа, что в Java-клиенте
producer = Producer({
    "bootstrap.servers": BOOT,
    "client.id": "profile.srv-1",
    "partitioner": "murmur2_random",
    "acks": "all",
})

delivered = []  # (ключ, партиция, offset, номер обновления)


def on_delivery(err, msg):
    if err:
        raise RuntimeError(err)
    delivered.append((msg.key().decode(), msg.partition(), msg.offset(), msg.value().decode()))


customers = ["cust-1", "cust-2", "cust-3", "cust-4", "cust-5", "cust-6"]
for version in range(1, 4):
    for c in customers:
        producer.produce(TOPIC, key=c, value=f"profile v{version}", on_delivery=on_delivery,
                         headers=[("producer", b"profile.srv")])
        producer.poll(0)
producer.flush(10)

by_key = {}
for key, part, off, value in sorted(delivered, key=lambda r: (r[0], r[2])):
    by_key.setdefault(key, []).append((part, off, value))
print("ключ     партиция  offset по версиям")
for key, rows in by_key.items():
    parts = {p for p, _, _ in rows}
    offs = [o for _, o, _ in rows]
    print(f"{key:8} {sorted(parts)}      {offs}")
