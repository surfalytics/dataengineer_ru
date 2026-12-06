"""Глава 2: compacted topic, tombstone, offset не меняются.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch02_compaction.py"""
import time
from confluent_kafka import Producer, Consumer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
TOPIC = "ch02-balances-compacted"
admin = AdminClient({"bootstrap.servers": BOOT})
if TOPIC in admin.list_topics(timeout=10).topics:
    admin.delete_topics([TOPIC])[TOPIC].result()
    time.sleep(2)
# учебные значения: сегмент закрывается за 1 секунду, cleaner смотрит на любую долю "грязного" лога
cfg = {"cleanup.policy": "compact", "segment.ms": "1000", "min.cleanable.dirty.ratio": "0.01",
       "min.compaction.lag.ms": "0", "delete.retention.ms": "86400000"}
admin.create_topics([NewTopic(TOPIC, num_partitions=1, replication_factor=1, config=cfg)])[TOPIC].result()
time.sleep(2)

p = Producer({"bootstrap.servers": BOOT, "enable.idempotence": True})
history = [("ACC-1234", "2400"), ("ACC-9012", "1132"), ("ACC-1234", "2348"), ("ACC-8345", "11234"),
           ("ACC-1447", "2200"), ("ACC-7654", "2566"), ("ACC-9012", "1130"), ("ACC-1234", "2312"),
           ("ACC-1447", None)]  # None в value = tombstone: счёт закрыт
for key, value in history:
    p.produce(TOPIC, key=key, value=value)
p.flush(10)
time.sleep(2)
# compaction трогает только закрытые сегменты: пишем ещё одно сообщение, чтобы старый сегмент закрылся
p.produce(TOPIC, key="ACC-0001", value="500")
p.flush(10)


def read_all():
    c = Consumer({"bootstrap.servers": BOOT, "group.id": "ch02-compaction-reader",
                  "enable.auto.commit": False, "auto.offset.reset": "earliest"})
    c.assign([TopicPartition(TOPIC, 0, 0)])
    lo, hi = c.get_watermark_offsets(TopicPartition(TOPIC, 0), timeout=10)
    rows, empty = [], 0
    while empty < 3:
        m = c.poll(1)
        if m is None:
            empty += 1
            continue
        rows.append((m.offset(), m.key().decode(), None if m.value() is None else m.value().decode()))
    c.close()
    return rows


print("до compaction:", len(read_all()), "сообщений")
deadline = time.time() + 120
rows = read_all()
while len(rows) > 6 and time.time() < deadline:  # cleaner просыпается раз в несколько секунд
    time.sleep(5)
    rows = read_all()
print("после compaction:", len(rows), "сообщений")
for off, key, value in rows:
    print(f"  offset {off}  {key}  {value}")
