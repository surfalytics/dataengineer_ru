"""Глава 4: чтение с заданного offset и по времени, без подписки на группу.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch04_seek.py"""
import time
from confluent_kafka import Producer, Consumer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
TOPIC = "ch04-events"
BASE = 1_700_000_000_000  # фиксированное время в мс, чтобы вывод не менялся

admin = AdminClient({"bootstrap.servers": BOOT})
if TOPIC in admin.list_topics(timeout=10).topics:
    admin.delete_topics([TOPIC])[TOPIC].result()
    time.sleep(2)
for f in admin.create_topics([NewTopic(TOPIC, num_partitions=1, replication_factor=1)]).values():
    f.result()

producer = Producer({"bootstrap.servers": BOOT})
for i in range(10):  # по одному событию в минуту
    producer.produce(TOPIC, key="cust-1", value=f"event {i}", timestamp=BASE + i * 60_000)
producer.flush(10)

c = Consumer({"bootstrap.servers": BOOT, "group.id": "ch04-seek", "enable.auto.commit": False})


def read(tp, count):
    c.assign([tp])  # ручное назначение: группа и rebalance не участвуют
    out = []
    while len(out) < count:
        m = c.poll(1.0)
        if m is not None and not m.error():
            out.append((m.offset(), m.value().decode()))
    return out


print("с offset 7:", read(TopicPartition(TOPIC, 0, 7), 3))

# первый offset, у которого время не меньше заданного (через 3 минуты и 1 мс)
found = c.offsets_for_times([TopicPartition(TOPIC, 0, BASE + 3 * 60_000 + 1)], timeout=10)[0]
print("по времени 'начало + 3 мин + 1 мс': offset", found.offset)
print("читаем оттуда:", read(TopicPartition(TOPIC, 0, found.offset), 2))
c.close()
