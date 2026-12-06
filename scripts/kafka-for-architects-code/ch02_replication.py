"""Глава 2: replication factor, leader и ISR.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch02_replication.py"""
import time
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
admin = AdminClient({"bootstrap.servers": BOOT})


def drop(topic):
    if topic in admin.list_topics(timeout=10).topics:
        admin.delete_topics([topic])[topic].result()
        time.sleep(2)


brokers = admin.list_topics(timeout=10).brokers
print("brokers в кластере:", len(brokers))

# replication factor не может быть больше числа broker
drop("ch02-rf3")
fut = admin.create_topics([NewTopic("ch02-rf3", num_partitions=3, replication_factor=3)])["ch02-rf3"]
try:
    fut.result()
    print("rf=3: topic создан")
except Exception as e:
    print("rf=3: отказ,", e.args[0].name())

# топик с rf=1: смотрим leader, replicas и ISR каждой партиции
drop("ch02-rf1")
admin.create_topics([NewTopic("ch02-rf1", num_partitions=3, replication_factor=1)])["ch02-rf1"].result()
time.sleep(2)
for pid, p in sorted(admin.list_topics("ch02-rf1", timeout=10).topics["ch02-rf1"].partitions.items()):
    print(f"партиция {pid}: leader={p.leader} replicas={p.replicas} isr={p.isrs}")
