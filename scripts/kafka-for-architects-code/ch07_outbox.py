"""Глава 7: transactional outbox.
Профиль и событие пишутся в базу одной транзакцией. Отдельный relay отправляет события в Kafka.
Если relay падает между отправкой и пометкой, события уходят второй раз. Consumer отсекает дубли по event_id.
База здесь sqlite3 из стандартной библиотеки: это замена боевой СУБД.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch07_outbox.py"""
import sqlite3
import time
from confluent_kafka import Producer, Consumer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
TOPIC = "ch07-profile-events"

admin = AdminClient({"bootstrap.servers": BOOT})
if TOPIC in admin.list_topics(timeout=10).topics:
    admin.delete_topics([TOPIC])[TOPIC].result()
    time.sleep(2)
admin.create_topics([NewTopic(TOPIC, num_partitions=1, replication_factor=1)])[TOPIC].result()

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE profiles (id TEXT PRIMARY KEY, name TEXT)")
db.execute("CREATE TABLE outbox (event_id INTEGER PRIMARY KEY AUTOINCREMENT, profile_id TEXT, "
           "payload TEXT, sent INTEGER DEFAULT 0)")


def update_profile(profile_id, name, fail=False):
    """Изменение профиля и запись события в outbox: одна транзакция базы."""
    with db:  # commit при успехе, rollback при исключении
        db.execute("INSERT INTO profiles VALUES (?, ?) ON CONFLICT(id) DO UPDATE SET name = excluded.name",
                   (profile_id, name))
        if fail:
            raise RuntimeError("сбой до записи события")
        db.execute("INSERT INTO outbox (profile_id, payload) VALUES (?, ?)", (profile_id, name))


update_profile("cust-1", "Анна")
update_profile("cust-2", "Борис")
try:
    update_profile("cust-3", "Вера", fail=True)
except RuntimeError:
    pass
print("профилей в базе:", db.execute("SELECT COUNT(*) FROM profiles").fetchone()[0],
      "| событий в outbox:", db.execute("SELECT COUNT(*) FROM outbox").fetchone()[0])

producer = Producer({"bootstrap.servers": BOOT, "enable.idempotence": True})


def relay(crash_before_mark=False):
    """Читает новые строки outbox, шлёт их в Kafka, потом помечает как отправленные."""
    rows = db.execute("SELECT event_id, profile_id, payload FROM outbox WHERE sent = 0 ORDER BY event_id").fetchall()
    for event_id, profile_id, payload in rows:
        producer.produce(TOPIC, key=profile_id, value=payload, headers=[("event_id", str(event_id).encode())])
    producer.flush(10)
    if crash_before_mark:
        print(f"relay: отправил {len(rows)}, упал до пометки")
        return
    with db:
        db.execute("UPDATE outbox SET sent = 1 WHERE sent = 0")
    print(f"relay: отправил {len(rows)}, пометил")


relay(crash_before_mark=True)  # первый запуск: события в Kafka, но не помечены
relay()                        # второй запуск отправляет те же события ещё раз

consumer = Consumer({"bootstrap.servers": BOOT, "group.id": "ch07-outbox-reader",
                     "auto.offset.reset": "earliest"})
consumer.assign([TopicPartition(TOPIC, 0, 0)])
total, processed, idle = 0, [], 0
while idle < 3:
    msg = consumer.poll(1.0)
    if msg is None or msg.error():
        idle += 1
        continue
    idle = 0
    total += 1
    event_id = dict(msg.headers())["event_id"].decode()
    if event_id not in processed:  # идемпотентная обработка: уже видели этот event_id
        processed.append(event_id)
consumer.close()
print(f"сообщений в topic: {total}, обработано без дублей: {len(processed)}")
