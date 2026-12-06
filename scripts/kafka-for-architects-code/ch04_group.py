"""Глава 4: consumer group, rebalance, offset commit, lag и auto.offset.reset.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch04_group.py"""
import time
from confluent_kafka import Producer, Consumer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
TOPIC = "ch04-profiles"
GROUPS = ["ch04-cust360", "ch04-lag", "ch04-new-earliest", "ch04-new-latest"]

admin = AdminClient({"bootstrap.servers": BOOT})
if TOPIC in admin.list_topics(timeout=10).topics:
    admin.delete_topics([TOPIC])[TOPIC].result()
    time.sleep(2)
for g in GROUPS:  # старые группы удаляем, чтобы offset не остались с прошлого запуска
    try:
        admin.delete_consumer_groups([g])[g].result()
    except Exception:
        pass
for f in admin.create_topics([NewTopic(TOPIC, num_partitions=4, replication_factor=1)]).values():
    f.result()

producer = Producer({"bootstrap.servers": BOOT, "partitioner": "murmur2_random", "acks": "all"})
for version in range(1, 4):
    for n in range(1, 9):
        producer.produce(TOPIC, key=f"cust-{n}", value=f"profile v{version}")
producer.flush(10)
parts = [TopicPartition(TOPIC, p) for p in range(4)]


def make(group, client, reset="earliest"):
    return Consumer({"bootstrap.servers": BOOT, "group.id": group, "client.id": client,
                     "enable.auto.commit": False, "auto.offset.reset": reset})


def settle(consumers):
    """Ждём, пока 4 партиции разойдутся по всем consumer поровну (Range). Сообщения не читаем."""
    n = len(consumers)
    expected = sorted([4 // n + 1] * (4 % n) + [4 // n] * (n - 4 % n))
    stable = 0
    for _ in range(200):
        for c in consumers:
            c.poll(0.3)
        sizes = sorted(len(c.assignment()) for c in consumers)
        stable = stable + 1 if sizes == expected else 0
        if stable >= 3:
            break
    return sizes


print("== 1. Consumer group: кто сколько партиций получил ==")
group = []
for k, label in [(2, "2 consumer"), (3, "3 consumer"), (5, "5 consumer")]:
    while len(group) < k:
        c = make("ch04-cust360", f"cust360-{len(group) + 1}")
        c.subscribe([TOPIC])
        group.append(c)
    print(f"{label}: партиций у каждого {settle(group)}")
group.pop().close()
group.pop().close()
print(f"после ухода двух: партиций у каждого {settle(group)}")
for c in group:
    c.close()

print("\n== 2. Commit и lag ==")
probe = Consumer({"bootstrap.servers": BOOT, "group.id": "ch04-probe"})
end = {p: probe.get_watermark_offsets(TopicPartition(TOPIC, p), timeout=10)[1] for p in range(4)}
probe.close()
target = {p: min(3, end[p]) for p in end}  # "обработали" по 3 сообщения на партицию
c = make("ch04-lag", "lag-1")
c.subscribe([TOPIC])
seen = dict.fromkeys(end, 0)
while any(seen[p] < target[p] for p in seen):
    m = c.poll(1.0)
    if m is None or m.error():
        continue
    if seen[m.partition()] < target[m.partition()]:
        seen[m.partition()] += 1
c.commit(offsets=[TopicPartition(TOPIC, p, target[p]) for p in target], asynchronous=False)
committed = {tp.partition: tp.offset for tp in c.committed(parts, timeout=10)}
print("партиция  конец  committed  lag")
for p in range(4):
    print(f"{p:8} {end[p]:6} {committed[p]:10} {end[p] - committed[p]:4}")
print("общий lag:", sum(end[p] - committed[p] for p in range(4)))
c.close()

print("\n== 3. Перезапуск: читаем с committed offset ==")
expected = sum(end.values()) - sum(target.values())
c = make("ch04-lag", "lag-2")
c.subscribe([TOPIC])
first, n, deadline = {}, 0, time.time() + 40
while n < expected and time.time() < deadline:
    m = c.poll(1.0)
    if m is None or m.error():
        continue
    n += 1
    first.setdefault(m.partition(), m.offset())
print("прочитано сообщений:", n, "из", sum(end.values()))
print("первый offset по партициям:", dict(sorted(first.items())))
c.close()

print("\n== 4. auto.offset.reset для новой группы ==")
c = make("ch04-new-earliest", "new-1", "earliest")
c.subscribe([TOPIC])
n, deadline = 0, time.time() + 40
while n < sum(end.values()) and time.time() < deadline:
    m = c.poll(1.0)
    if m is not None and not m.error():
        n += 1
print("earliest: прочитано", n)
c.close()

c = make("ch04-new-latest", "new-2", "latest")
c.subscribe([TOPIC])
deadline = time.time() + 40
while not c.assignment() and time.time() < deadline:
    c.poll(0.5)
before = 0
for _ in range(6):
    m = c.poll(0.5)
    before += m is not None and not m.error()
print("latest: прочитано до нового сообщения", before)
producer.produce(TOPIC, key="cust-1", value="profile v4")
producer.flush(10)
after, deadline = [], time.time() + 20
while not after and time.time() < deadline:
    m = c.poll(1.0)
    if m is not None and not m.error():
        after.append(m.value().decode())
print("latest: после нового сообщения", after)
c.close()
