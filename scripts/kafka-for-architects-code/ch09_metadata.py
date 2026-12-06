"""Глава 9: где Kafka хранит метаданные. Что видит клиент и чего не видит.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch09_metadata.py"""
import time
from confluent_kafka import Producer, Consumer
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
TOPIC = "ch09-orders"
GROUP = "ch09-readers"

admin = AdminClient({"bootstrap.servers": BOOT})
if TOPIC in admin.list_topics(timeout=10).topics:
    admin.delete_topics([TOPIC])[TOPIC].result()
    time.sleep(2)
for f in admin.create_topics([NewTopic(TOPIC, num_partitions=3, replication_factor=1)]).values():
    f.result()

# 1. Метаданные топика: именно их держит Raft-лог контроллеров.
md = admin.list_topics(topic=TOPIC, timeout=10)
print("Метаданные topic из ответа broker:")
for pid, p in sorted(md.topics[TOPIC].partitions.items()):
    print(f"  партиция {pid}: leader=broker {p.leader}, реплики={sorted(p.replicas)}, ISR={sorted(p.isrs)}")

# 2. Кластер: клиент знает brokers, но не ходит к контроллерам напрямую.
cluster = admin.describe_cluster().result()
print("brokers в кластере:", sorted(n.id for n in cluster.nodes))

# 3. Offset commit уходит в обычный внутренний topic, а не в Raft-лог.
producer = Producer({"bootstrap.servers": BOOT})
for i in range(5):
    producer.produce(TOPIC, key=f"order-{i}", value="created")
producer.flush(10)
consumer = Consumer({"bootstrap.servers": BOOT, "group.id": GROUP,
                     "auto.offset.reset": "earliest", "enable.auto.commit": False})
consumer.subscribe([TOPIC])
got = 0
deadline = time.time() + 30
while got < 5 and time.time() < deadline:
    m = consumer.poll(1.0)
    if m is not None and not m.error():
        got += 1
consumer.commit(asynchronous=False)
consumer.close()

names = sorted(admin.list_topics(timeout=10).topics)
print("прочитано сообщений:", got)
print("__consumer_offsets виден как topic:", "__consumer_offsets" in names)
print("__cluster_metadata виден как topic:", "__cluster_metadata" in names)
n_off = len(admin.list_topics(topic="__consumer_offsets", timeout=10).topics["__consumer_offsets"].partitions)
print("партиций в __consumer_offsets:", n_off)
