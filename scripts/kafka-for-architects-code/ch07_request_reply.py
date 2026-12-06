"""Глава 7: request-reply поверх Kafka.
Каждый экземпляр сервиса имеет свой reply topic. Ответ ищут по correlation ID.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch07_request_reply.py"""
import time
from confluent_kafka import Producer, Consumer
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
REQ = "ch07-requests"
REPLY = {"A": "ch07-replies-a", "B": "ch07-replies-b"}  # свой reply topic у каждого экземпляра

admin = AdminClient({"bootstrap.servers": BOOT})
old = [t for t in [REQ, *REPLY.values()] if t in admin.list_topics(timeout=10).topics]
if old:
    for f in admin.delete_topics(old).values():
        f.result()
    time.sleep(2)
for f in admin.create_topics([NewTopic(t, num_partitions=2, replication_factor=1)
                              for t in [REQ, *REPLY.values()]]).values():
    f.result()

producer = Producer({"bootstrap.servers": BOOT, "acks": "all"})

# Экземпляры A и B шлют запросы. Запрос A-3 содержит "crash": responder на нём падает.
sent = {"A": ["A-1", "A-2", "A-3"], "B": ["B-1", "B-2"]}
for instance, ids in sent.items():
    for corr_id in ids:
        producer.produce(REQ, value=b"crash" if corr_id == "A-3" else b"ping",
                         headers=[("correlation_id", corr_id.encode()),
                                  ("reply_topic", REPLY[instance].encode())])
producer.flush(10)

# Responder: читает запрос и отвечает в тот reply topic, который указан в заголовке.
responder = Consumer({"bootstrap.servers": BOOT, "group.id": "ch07-responder",
                      "auto.offset.reset": "earliest"})
responder.subscribe([REQ])
seen, deadline = 0, time.time() + 30
while seen < 5 and time.time() < deadline:
    msg = responder.poll(1.0)
    if msg is None or msg.error():
        continue
    seen += 1
    headers = dict(msg.headers())
    if msg.value() == b"crash":  # ответа не будет
        continue
    producer.produce(headers["reply_topic"].decode(), value=b"pong",
                     headers=[("correlation_id", headers["correlation_id"])])
responder.close()
producer.flush(10)


def wait_replies(instance, timeout=5.0):
    """Экземпляр читает только свой reply topic и ждёт ответы по своим correlation ID."""
    consumer = Consumer({"bootstrap.servers": BOOT, "group.id": f"ch07-instance-{instance}",
                         "auto.offset.reset": "earliest"})
    consumer.subscribe([REPLY[instance]])
    pending, got = set(sent[instance]), []
    deadline = time.time() + timeout
    while pending and time.time() < deadline:
        msg = consumer.poll(0.5)
        if msg is None or msg.error():
            continue
        corr_id = dict(msg.headers())["correlation_id"].decode()
        if corr_id in pending:
            pending.discard(corr_id)
            got.append(corr_id)
    consumer.close()
    return sorted(got), sorted(pending)


for instance in sent:
    got, pending = wait_replies(instance)
    print(f"экземпляр {instance}: ответы получены {got}, без ответа по таймауту {pending}")
