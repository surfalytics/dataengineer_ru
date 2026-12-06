"""Глава 6: формат сообщения (magic byte + schema ID) и три стратегии имени subject.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch06_subjects.py"""
import json
import struct
from confluent_kafka import Producer, Consumer
from confluent_kafka.admin import AdminClient, NewTopic
from confluent_kafka.schema_registry import (
    SchemaRegistryClient, record_subject_name_strategy, topic_record_subject_name_strategy,
    topic_subject_name_strategy)
from confluent_kafka.schema_registry.avro import AvroSerializer
from confluent_kafka.serialization import MessageField, SerializationContext
import time

BOOT = "localhost:9192"
registry = SchemaRegistryClient({"url": "http://localhost:8182"})
admin = AdminClient({"bootstrap.servers": BOOT})

TOPICS = {"topic": "ch06-clients", "record": "ch06-clients-by-record", "topic_record": "ch06-clients-by-both"}
existing = admin.list_topics(timeout=10).topics
old = [t for t in TOPICS.values() if t in existing]
if old:
    for f in admin.delete_topics(old).values():
        f.result()
    time.sleep(2)
for f in admin.create_topics([NewTopic(t, 1, 1) for t in TOPICS.values()]).values():
    f.result()
for s in registry.get_subjects():
    if s.startswith("ch06-clients") or s.startswith("ch06.example"):
        registry.delete_subject(s)
        registry.delete_subject(s, permanent=True)

SCHEMA = json.dumps({"type": "record", "name": "ClientEvent", "namespace": "ch06.example", "fields": [
    {"name": "clientId", "type": "string"}, {"name": "clientName", "type": "string"}]})
STRATEGIES = {"topic": topic_subject_name_strategy, "record": record_subject_name_strategy,
              "topic_record": topic_record_subject_name_strategy}

producer = Producer({"bootstrap.servers": BOOT})
for kind, topic in TOPICS.items():
    serializer = AvroSerializer(registry, SCHEMA, conf={"subject.name.strategy": STRATEGIES[kind]})
    value = serializer({"clientId": "clx731", "clientName": "John Smith"},
                       SerializationContext(topic, MessageField.VALUE))
    producer.produce(topic, value=value)
producer.flush(10)

print("Subject после первой записи при каждой стратегии:")
for name in sorted(s for s in registry.get_subjects() if s.startswith("ch06-clients") or s == "ch06.example.ClientEvent"):
    print("  ", name)

consumer = Consumer({"bootstrap.servers": BOOT, "group.id": "ch06-wire", "auto.offset.reset": "earliest"})
consumer.subscribe([TOPICS["topic"]])
msg = None
while msg is None:
    msg = consumer.poll(5)
consumer.close()
raw = msg.value()
magic, schema_id = struct.unpack(">bI", raw[:5])
latest = registry.get_latest_version("ch06-clients-value")
print(f"\nСообщение: {len(raw)} байт = 1 байт magic + 4 байта schema ID + {len(raw) - 5} байт данных")
print("magic byte:", magic)
print("schema ID совпадает с реестром:", schema_id == latest.schema_id)
print("поля в данных (имена полей не хранятся):", raw[5:])
