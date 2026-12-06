"""Глава 8: счётчик заказов по регионам с состоянием и changelog topic.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch08_state_changelog.py"""
import time
from confluent_kafka import Producer, Consumer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
IN, LOG = "ch08-orders", "ch08-count-changelog"

admin = AdminClient({"bootstrap.servers": BOOT})
old = [t for t in (IN, LOG) if t in admin.list_topics(timeout=10).topics]
if old:
    for f in admin.delete_topics(old).values():
        f.result()
    time.sleep(2)
new = [NewTopic(IN, 3, 1), NewTopic(LOG, 3, 1, config={"cleanup.policy": "compact"})]
for f in admin.create_topics(new).values():
    f.result()

producer = Producer({"bootstrap.servers": BOOT, "partitioner": "murmur2_random"})
orders = [("US-CA", 120), ("CA-ON", 30), ("DE-BE", 75), ("US-CA", 60), ("CA-BC", 90),
          ("DE-BE", 20), ("CA-ON", 55), ("US-CA", 80), ("DE-BE", 50), ("CA-BC", 45)]
for region, amount in orders:  # ключ = регион, значение = сумма заказа
    producer.produce(IN, key=region, value=str(amount))
producer.flush(10)


def read_all(topic, partition):
    """Читает партицию с начала до конца: [(ключ, значение), ...]."""
    c = Consumer({"bootstrap.servers": BOOT, "group.id": "ch08-reader", "enable.auto.commit": False})
    low, high = c.get_watermark_offsets(TopicPartition(topic, partition), timeout=10)
    c.assign([TopicPartition(topic, partition, low)])
    rows = []
    while len(rows) < high - low:
        msg = c.poll(5)
        if msg is not None and not msg.error():
            rows.append((msg.key().decode(), msg.value().decode()))
    c.close()
    return rows


def run_task(partition):
    """Task одной партиции: filter (>= 50), потом count по региону. Каждое изменение пишем в changelog."""
    state = {}
    for region, amount in read_all(IN, partition):
        if int(amount) < 50:          # stateless: filter
            continue
        state[region] = state.get(region, 0) + 1  # stateful: счётчик
        producer.produce(LOG, key=region, value=str(state[region]), partition=partition)
    producer.flush(10)
    return state


instances = {"instance-1": [0], "instance-2": [1, 2]}
states = {}
for name, parts in instances.items():
    for p in parts:
        states[p] = run_task(p)
        print(f"{name} task {p}: {states[p]}")

lost = max(states, key=lambda p: sum(states[p].values()))  # task с самым большим state: его instance падает
log = read_all(LOG, lost)
restored = {}
for key, value in log:                            # последнее значение ключа побеждает
    restored[key] = int(value)
print(f"changelog партиции {lost}: {len(log)} записей, ключей {len(restored)}")
print(f"восстановлено {restored}, совпадает: {restored == states[lost]}")
