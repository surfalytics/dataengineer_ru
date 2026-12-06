"""Глава 6: какие изменения схемы разрешает каждый режим совместимости в Schema Registry.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch06_compat.py"""
import json
from confluent_kafka.schema_registry import SchemaRegistryClient, Schema

registry = SchemaRegistryClient({"url": "http://localhost:8182"})
for s in registry.get_subjects():
    if s.startswith("ch06-compat-"):
        registry.delete_subject(s)
        registry.delete_subject(s, permanent=True)


def client_schema(fields):
    return json.dumps({"type": "record", "name": "Client", "namespace": "ch06.example", "fields": fields})


ID = {"name": "clientId", "type": "string"}
NAME = {"name": "clientName", "type": "string"}
AGE = {"name": "age", "type": "int"}                                  # обязательное поле
EMAIL = {"name": "email", "type": ["null", "string"], "default": None}  # необязательное поле
V1 = [ID, NAME, AGE, EMAIL]

changes = {
    "добавить поле с default": V1 + [{"name": "score", "type": "int", "default": 10}],
    "добавить поле без default": V1 + [{"name": "address", "type": "string"}],
    "удалить обязательное поле": [ID, NAME, EMAIL],
    "удалить необязательное поле": [ID, NAME, AGE],
    "переименовать поле": [ID, {"name": "name", "type": "string"}, AGE, EMAIL],
    "сменить тип поля": [ID, NAME, {"name": "age", "type": "string"}, EMAIL],
}
modes = ["BACKWARD", "FORWARD", "FULL"]

result = {name: {} for name in changes}
for mode in modes:
    subject = f"ch06-compat-{mode.lower()}-value"
    registry.register_schema(subject, Schema(client_schema(V1), "AVRO"))
    registry.set_compatibility(subject, mode)
    for name, fields in changes.items():
        result[name][mode] = registry.test_compatibility(subject, Schema(client_schema(fields), "AVRO"))

print(f"{'изменение':32}" + "".join(f"{m:10}" for m in modes))
for name, row in result.items():
    print(f"{name:32}" + "".join(f"{'да' if row[m] else 'нет':10}" for m in modes))
