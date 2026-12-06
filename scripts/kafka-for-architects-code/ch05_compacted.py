"""Глава 5: compacted topic хранит только последнее значение каждого ключа.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch05_compacted.py"""
import time
from confluent_kafka import Producer, Consumer, TopicPartition, OFFSET_BEGINNING
from confluent_kafka.admin import AdminClient, NewTopic

BOOT, TOPIC = "localhost:9192", "ch05-profiles"
admin = AdminClient({"bootstrap.servers": BOOT})
if TOPIC in admin.list_topics(timeout=10).topics:
    admin.delete_topics([TOPIC])[TOPIC].result()
    time.sleep(2)
admin.create_topics([NewTopic(TOPIC, 1, 1, config={
    "cleanup.policy": "compact", "segment.ms": "500",
    "min.cleanable.dirty.ratio": "0.01", "min.compaction.lag.ms": "0"})])[TOPIC].result()

producer = Producer({"bootstrap.servers": BOOT, "acks": "all"})
sent = 0
for version in (1, 2, 3):
    for key in ("cust-1", "cust-2", "cust-3"):
        producer.produce(TOPIC, key=key, value=f"profile v{version}")
        sent += 1
producer.produce(TOPIC, key="cust-3", value=None)  # tombstone: ключ удалён
producer.flush(10)
time.sleep(1.5)  # старый сегмент закрывается, только закрытые сегменты сжимаются
producer.produce(TOPIC, key="cust-9", value="profile v1")  # эта запись открывает новый сегмент
producer.flush(10)
sent += 2


def read_all():
    consumer = Consumer({"bootstrap.servers": BOOT, "group.id": "ch05-reader",
                         "enable.auto.commit": False})
    consumer.assign([TopicPartition(TOPIC, 0, OFFSET_BEGINNING)])
    rows, idle = [], 0
    while idle < 3:
        msg = consumer.poll(1.0)
        if msg is None:
            idle += 1
            continue
        idle = 0
        value = msg.value().decode() if msg.value() is not None else None
        rows.append((msg.key().decode(), value))
    consumer.close()
    return rows


deadline = time.time() + 120
rows = read_all()
while len(rows) > 4 and time.time() < deadline:  # ждём фоновую очистку лога
    time.sleep(3)
    rows = read_all()
print(f"записано сообщений: {sent}")
print(f"после log compaction осталось: {len(rows)}")
for key, value in rows:
    print(f"  {key}: {value if value is not None else 'tombstone (пустое значение)'}")
