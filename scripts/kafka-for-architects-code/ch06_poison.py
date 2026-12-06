"""Глава 6: broker не проверяет данные. Что делает consumer с «ядовитым» сообщением.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch06_poison.py"""
import json
import time
from confluent_kafka import Producer, Consumer
from confluent_kafka.admin import AdminClient, NewTopic
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.avro import AvroSerializer, AvroDeserializer
from confluent_kafka.serialization import MessageField, SerializationContext

BOOT, TOPIC, DLQ, GROUP = "localhost:9192", "ch06-orders", "ch06-orders-dlq", "ch06-shipping"
admin = AdminClient({"bootstrap.servers": BOOT})
existing = admin.list_topics(timeout=10).topics
old = [t for t in (TOPIC, DLQ) if t in existing]
if old:
    for f in admin.delete_topics(old).values():
        f.result()
    time.sleep(2)
try:
    admin.delete_consumer_groups([GROUP])[GROUP].result()
except Exception:
    pass
for f in admin.create_topics([NewTopic(t, 1, 1) for t in (TOPIC, DLQ)]).values():
    f.result()

registry = SchemaRegistryClient({"url": "http://localhost:8182"})
SCHEMA = json.dumps({"type": "record", "name": "Order", "namespace": "ch06.example", "fields": [
    {"name": "orderId", "type": "string"}, {"name": "amount", "type": "int"}]})
serializer = AvroSerializer(registry, SCHEMA)
deserializer = AvroDeserializer(registry, SCHEMA)
ctx = SerializationContext(TOPIC, MessageField.VALUE)
producer = Producer({"bootstrap.servers": BOOT})

# 1. Producer проверяет данные по схеме: неверный объект не уходит в Kafka
try:
    serializer({"orderId": "o-0"}, ctx)  # нет поля amount
except Exception as e:
    print("1. Producer отклонил сообщение без поля amount:", type(e).__name__)

# 2. Broker принимает любые байты, даже если producer настроен неверно
for body in (serializer({"orderId": "o-1", "amount": 10}, ctx), serializer({"orderId": "o-2", "amount": 20}, ctx),
             b"this is not avro", serializer({"orderId": "o-3", "amount": 30}, ctx)):
    producer.produce(TOPIC, value=body)
producer.flush(10)
print("2. Broker принял 4 сообщения, среди них одно мусорное (offset 2)")


def consume(label, use_dlq):
    consumer = Consumer({"bootstrap.servers": BOOT, "group.id": GROUP, "auto.offset.reset": "earliest",
                         "enable.auto.commit": False})
    consumer.subscribe([TOPIC])
    timeout = 10
    while True:
        msg = consumer.poll(timeout)
        timeout = 3
        if msg is None:
            print(f"   {label}: сообщений больше нет")
            break
        try:
            order = deserializer(msg.value(), ctx)
            print(f"   {label}: offset {msg.offset()} обработан, {order['orderId']}")
        except Exception as e:
            if not use_dlq:
                print(f"   {label}: offset {msg.offset()} не читается ({type(e).__name__}), offset не записан, consumer падает")
                break
            producer.produce(DLQ, value=msg.value(), key=str(msg.offset()).encode())
            producer.flush(10)
            print(f"   {label}: offset {msg.offset()} отправлен в {DLQ}")
        consumer.commit(message=msg, asynchronous=False)
    consumer.close()


print("3. Consumer без защиты: после перезапуска он снова читает то же сообщение")
consume("запуск 1", use_dlq=False)
consume("запуск 2", use_dlq=False)
print("4. Consumer с dead letter queue идёт дальше")
consume("запуск 3", use_dlq=True)
