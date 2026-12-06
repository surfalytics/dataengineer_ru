"""Глава 12: compacted topic как простой feature store.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch12_feature_store.py"""
import json
import time
from confluent_kafka import Producer, Consumer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
TOPIC = "ch12-features"

admin = AdminClient({"bootstrap.servers": BOOT})
if TOPIC in admin.list_topics(timeout=10).topics:
    admin.delete_topics([TOPIC])[TOPIC].result()
    time.sleep(2)
# cleanup.policy=compact: для каждого ключа Kafka хранит последнее значение
new = NewTopic(TOPIC, num_partitions=1, replication_factor=1, config={"cleanup.policy": "compact"})
for f in admin.create_topics([new]).values():
    f.result()

producer = Producer({"bootstrap.servers": BOOT, "acks": "all"})
# Потоковое приложение считает признаки по окну и публикует их с ключом user-id.
updates = [
    ("user-1", {"clicks_10m": 3, "avg_order": 40.0}),
    ("user-2", {"clicks_10m": 1, "avg_order": 15.5}),
    ("user-1", {"clicks_10m": 7, "avg_order": 42.5}),
    ("user-3", {"clicks_10m": 0, "avg_order": 0.0}),
    ("user-2", {"clicks_10m": 4, "avg_order": 18.0}),
    ("user-1", {"clicks_10m": 9, "avg_order": 44.0}),
]
for user, features in updates:
    producer.produce(TOPIC, key=user, value=json.dumps(features, sort_keys=True))
producer.flush(10)
print(f"записано обновлений: {len(updates)}")

# Сервис инференса читает topic с начала и держит у себя последнее значение по ключу.
consumer = Consumer({"bootstrap.servers": BOOT, "group.id": "ch12-inference",
                     "enable.auto.commit": False, "auto.offset.reset": "earliest"})
consumer.assign([TopicPartition(TOPIC, 0, 0)])
latest = {}
idle = 0
while idle < 3:
    msg = consumer.poll(1.0)
    if msg is None:
        idle += 1
        continue
    if msg.error():
        continue
    idle = 0
    latest[msg.key().decode()] = json.loads(msg.value())
consumer.close()

print("последние признаки по ключу:")
for user in sorted(latest):
    print(f"  {user}: {latest[user]}")
