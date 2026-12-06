"""Глава 3: что видит producer при acks=0, 1 и all. Один broker, replication factor = 1.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch03_acks.py"""
import time
from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
admin = AdminClient({"bootstrap.servers": BOOT})


def fresh_topic(name, config=None):
    if name in admin.list_topics(timeout=10).topics:
        admin.delete_topics([name])[name].result()
        time.sleep(2)
    for f in admin.create_topics([NewTopic(name, num_partitions=1, replication_factor=1, config=config or {})]).values():
        f.result()


def send_one(topic, **conf):
    """Отправляет одно сообщение и возвращает итог из delivery-callback."""
    result = {}

    def cb(err, msg):
        result["err"] = err.name() if err else None
        result["offset"] = msg.offset()

    p = Producer({"bootstrap.servers": BOOT, **conf})
    p.produce(topic, key="cust-1", value="profile v1", on_delivery=cb)
    p.flush(15)
    return result


fresh_topic("ch03-acks-default")
for acks in ("0", "1", "all"):
    r = send_one("ch03-acks-default", **{"acks": acks, "message.timeout.ms": 5000})
    offset = r["offset"] if r["offset"] is not None else "неизвестен"
    print(f"acks={acks:3} -> ошибка: {r['err']}, offset: {offset}")
