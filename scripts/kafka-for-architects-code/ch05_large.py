"""Глава 5: большое сообщение и ссылочное сообщение (referenced message).
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch05_large.py"""
import time
from confluent_kafka import Producer, Consumer, KafkaException
from confluent_kafka.admin import AdminClient, NewTopic

BOOT, TOPIC = "localhost:9192", "ch05-documents"
admin = AdminClient({"bootstrap.servers": BOOT})
if TOPIC in admin.list_topics(timeout=10).topics:
    admin.delete_topics([TOPIC])[TOPIC].result()
    time.sleep(2)
admin.create_topics([NewTopic(TOPIC, 1, 1)])[TOPIC].result()

document = b"x" * 2_000_000  # файл 2 МБ
results = []


def on_delivery(err, msg):
    results.append("доставлено" if err is None else f"отказ broker: {err.name()}")


# 1. Файл целиком. Клиент по умолчанию сам не пропускает сообщение больше ~1 МБ.
producer = Producer({"bootstrap.servers": BOOT, "acks": "all"})
try:
    producer.produce(TOPIC, key="doc-1", value=document)
except KafkaException as e:
    print("клиент по умолчанию:", e.args[0].name())

# 2. Клиент разрешили до 3 МБ, но лимит broker (message.max.bytes) остался ~1 МБ.
producer = Producer({"bootstrap.servers": BOOT, "acks": "all", "message.max.bytes": 3_000_000})
producer.produce(TOPIC, key="doc-1", value=document, on_delivery=on_delivery)
producer.flush(10)
print("лимит клиента 3 МБ:", results[0])

# 3. Ссылочное сообщение: файл лежит во внешнем хранилище, в Kafka идёт только ссылка.
store = {"file1": document}  # вместо S3
producer.produce(TOPIC, key="doc-1", value=b"ref:file1")
producer.flush(10)
consumer = Consumer({"bootstrap.servers": BOOT, "group.id": "ch05-docs-reader",
                     "auto.offset.reset": "earliest"})
consumer.subscribe([TOPIC])
msg = None
while msg is None or msg.error():
    msg = consumer.poll(1.0)
consumer.close()
ref = msg.value().decode().removeprefix("ref:")
print(f"в Kafka {len(msg.value())} байт, из хранилища получено {len(store[ref])} байт")
