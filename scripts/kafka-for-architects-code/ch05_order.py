"""Глава 5: порядок есть только внутри партиции, глобального порядка нет.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch05_order.py"""
import time
from confluent_kafka import Producer, Consumer, TopicPartition, OFFSET_BEGINNING
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
admin = AdminClient({"bootstrap.servers": BOOT})


def fresh_topic(name, partitions):
    if name in admin.list_topics(timeout=10).topics:
        admin.delete_topics([name])[name].result()
        time.sleep(2)
    admin.create_topics([NewTopic(name, partitions, 1)])[name].result()


def run(name, partitions):
    fresh_topic(name, partitions)
    producer = Producer({"bootstrap.servers": BOOT, "acks": "all", "partitioner": "murmur2_random"})
    for seq in range(1, 10):  # заказы приходят по порядку: 1, 2, ..., 9
        producer.produce(name, key=f"order-{seq}", value=str(seq))
    producer.flush(10)
    consumer = Consumer({"bootstrap.servers": BOOT, "group.id": "ch05-order-reader",
                         "enable.auto.commit": False})
    merged = []
    for p in range(partitions):  # читаем партиции одну за другой
        consumer.assign([TopicPartition(name, p, OFFSET_BEGINNING)])
        seqs, idle = [], 0
        while idle < 2:
            msg = consumer.poll(1.0)
            if msg is None:
                idle += 1
                continue
            idle = 0
            seqs.append(int(msg.value()))
        print(f"  партиция {p}: {seqs}")
        merged += seqs
    consumer.close()
    print(f"  общий порядок чтения: {merged}")


print("topic с 3 партициями:")
run("ch05-orders-3", 3)
print("topic с 1 партицией:")
run("ch05-orders-1", 1)
