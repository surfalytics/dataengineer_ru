"""Глава 11: две главные метрики Kafka по партициям: consumer lag и under-replicated partitions.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch11_lag.py"""
import time
from confluent_kafka import Producer, Consumer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
TOPIC = "ch11-orders"
GROUP = "ch11-billing"
LAG_ALERT = 20  # порог для алерта: больше 20 сообщений позади

admin = AdminClient({"bootstrap.servers": BOOT})
if TOPIC in admin.list_topics(timeout=10).topics:
    admin.delete_topics([TOPIC])[TOPIC].result()
    time.sleep(2)
for f in admin.create_topics([NewTopic(TOPIC, num_partitions=3, replication_factor=1)]).values():
    f.result()

# 90 сообщений с ключами; партицию выбирает хеш ключа
producer = Producer({"bootstrap.servers": BOOT, "partitioner": "murmur2_random", "acks": "all"})
for i in range(90):
    producer.produce(TOPIC, key=f"order-{i}", value=f"сумма {i}")
producer.flush()

consumer = Consumer({"bootstrap.servers": BOOT, "group.id": GROUP, "enable.auto.commit": False})
ends = {p: consumer.get_watermark_offsets(TopicPartition(TOPIC, p), timeout=10)[1] for p in range(3)}

# Группа «отстаёт»: в партиции 0 прочитано всё, в партиции 1 половина, в партиции 2 ничего
done = {0: ends[0], 1: ends[1] // 2, 2: 0}
consumer.commit(offsets=[TopicPartition(TOPIC, p, done[p]) for p in range(3)], asynchronous=False)

print(f"{'партиция':<9}{'end offset':>11}{'committed':>11}{'lag':>6}")
total = 0
committed = consumer.committed([TopicPartition(TOPIC, p) for p in range(3)], timeout=10)
for tp in committed:
    lag = ends[tp.partition] - tp.offset
    total += lag
    print(f"{tp.partition:<9}{ends[tp.partition]:>11}{tp.offset:>11}{lag:>6}")
print(f"суммарный lag группы {GROUP}: {total}")
print("АЛЕРТ: lag выше порога" if total > LAG_ALERT else "lag в норме")

# Под-реплицированные партиции: ISR меньше, чем реплик
parts = admin.list_topics(TOPIC, timeout=10).topics[TOPIC].partitions
under = [p for p, m in parts.items() if len(m.isrs) < len(m.replicas)]
print(f"under-replicated партиций: {len(under)} из {len(parts)}")
consumer.close()
