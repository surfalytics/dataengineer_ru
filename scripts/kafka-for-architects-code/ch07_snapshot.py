"""Глава 7: event sourcing со snapshot.
Состояние (баланс по клиентам) считаем из 1000 событий. Потом то же самое: берём snapshot
на offset 800 и читаем из Kafka только 200 новых событий.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch07_snapshot.py"""
import json
import time
from confluent_kafka import Producer, Consumer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
TOPIC = "ch07-balance-events"

admin = AdminClient({"bootstrap.servers": BOOT})
if TOPIC in admin.list_topics(timeout=10).topics:
    admin.delete_topics([TOPIC])[TOPIC].result()
    time.sleep(2)
admin.create_topics([NewTopic(TOPIC, num_partitions=1, replication_factor=1)])[TOPIC].result()

producer = Producer({"bootstrap.servers": BOOT})
for i in range(1000):
    producer.produce(TOPIC, key=f"cust-{i % 10}", value=str(i % 7 + 1))  # событие: +N к балансу клиента
producer.flush(10)


def replay(start_offset, state):
    """Читает партицию с start_offset до конца и применяет события к состоянию."""
    consumer = Consumer({"bootstrap.servers": BOOT, "group.id": "ch07-snapshot-reader",
                         "enable.auto.commit": False})
    end = consumer.get_watermark_offsets(TopicPartition(TOPIC, 0), timeout=10)[1]
    consumer.assign([TopicPartition(TOPIC, 0, start_offset)])
    read, offset = 0, start_offset
    while offset < end:
        msg = consumer.poll(1.0)
        if msg is None or msg.error():
            continue
        state[msg.key().decode()] = state.get(msg.key().decode(), 0) + int(msg.value())
        offset = msg.offset() + 1
        read += 1
    consumer.close()
    return read


# 1. Полное восстановление: читаем всё с offset 0
full = {}
read_full = replay(0, full)

# 2. Snapshot, снятый на offset 800 (в жизни это MongoDB или другая база: состояние + позиция в Kafka)
at_800 = {}
replay_to_800 = {}
c = Consumer({"bootstrap.servers": BOOT, "group.id": "ch07-snapshot-builder", "enable.auto.commit": False})
c.assign([TopicPartition(TOPIC, 0, 0)])
n = 0
while n < 800:
    m = c.poll(1.0)
    if m is None or m.error():
        continue
    at_800[m.key().decode()] = at_800.get(m.key().decode(), 0) + int(m.value())
    n += 1
c.close()
snapshot = json.dumps({"topic": TOPIC, "partition": 0, "offset": 800, "state": at_800})

# 3. Восстановление из snapshot: состояние из базы + только новые события
loaded = json.loads(snapshot)
restored = dict(loaded["state"])
read_tail = replay(loaded["offset"], restored)

print(f"полный replay: прочитано {read_full} событий")
print(f"snapshot на offset 800 + replay: прочитано {read_tail} событий")
print("состояния совпали:", restored == full)
print("баланс cust-0:", full["cust-0"])
