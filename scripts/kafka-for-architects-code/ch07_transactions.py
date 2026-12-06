"""Глава 7: транзакции Kafka в цикле read-process-write.
OrderService читает заказ, пишет события в три topic и фиксирует offset входа в одной транзакции.
На заказе 2 первая попытка падает: транзакция отменяется, заказ обрабатывается заново.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch07_transactions.py"""
import time
from confluent_kafka import Producer, Consumer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
ORDERS = "ch07-orders"
OUT = ["ch07-shipments", "ch07-billing", "ch07-inventory"]

admin = AdminClient({"bootstrap.servers": BOOT})
topics = [ORDERS, *OUT]
old = [t for t in topics if t in admin.list_topics(timeout=10).topics]
if old:
    for f in admin.delete_topics(old).values():
        f.result()
    time.sleep(2)
for f in admin.create_topics([NewTopic(t, num_partitions=1, replication_factor=1) for t in topics]).values():
    f.result()

plain = Producer({"bootstrap.servers": BOOT})
for n in (1, 2, 3):
    plain.produce(ORDERS, key=f"order-{n}", value=f"order-{n}")
plain.flush(10)

consumer = Consumer({"bootstrap.servers": BOOT, "group.id": "ch07-order-service",
                     "auto.offset.reset": "earliest", "enable.auto.commit": False,
                     "isolation.level": "read_committed"})
consumer.subscribe([ORDERS])
tx = Producer({"bootstrap.servers": BOOT, "transactional.id": "ch07-order-service-1"})
tx.init_transactions()

failed_once, done = False, 0
while done < 3:
    msg = consumer.poll(1.0)
    if msg is None or msg.error():
        continue
    order = msg.value().decode()
    tx.begin_transaction()
    for topic in OUT:
        tx.produce(topic, key=order, value=f"{topic.split('-')[1]} for {order}")
    if order == "order-2" and not failed_once:
        failed_once = True
        tx.flush(10)  # события дошли до брокера, но транзакция не будет зафиксирована
        tx.abort_transaction()
        consumer.seek(TopicPartition(ORDERS, 0, msg.offset()))  # читаем заказ заново
        print("order-2: сбой, транзакция отменена")
        continue
    # offset входа фиксируется в той же транзакции, что и запись трёх событий
    tx.send_offsets_to_transaction([TopicPartition(ORDERS, 0, msg.offset() + 1)],
                                   consumer.consumer_group_metadata())
    tx.commit_transaction()
    done += 1


def read_all(topic, isolation):
    c = Consumer({"bootstrap.servers": BOOT, "group.id": f"ch07-check-{topic}-{isolation}",
                  "auto.offset.reset": "earliest", "isolation.level": isolation})
    c.assign([TopicPartition(topic, 0, 0)])
    values, idle = [], 0
    while idle < 3:
        m = c.poll(1.0)
        if m is None or m.error():
            idle += 1
            continue
        idle = 0
        values.append(m.value().decode())
    c.close()
    return values


for iso in ("read_committed", "read_uncommitted"):
    counts = {t: len(read_all(t, iso)) for t in OUT}
    print(f"{iso:17} {counts}")
