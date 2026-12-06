"""Глава 8. Мини-версия потоковой задачи книги на Python и Kafka (вместо Flink SQL).

Читает события входа из `ch08-login-events`, обогащает их (тип устройства, страна по префиксу IP),
пишет в `ch08-login-enriched`, хранит состояние «последний вход пользователя из страны» и пишет
аномалии в `ch08-login-anomalies`. Окно 7 дней считаем по времени события, не по часам машины.
"""
import json
import time
import uuid
from datetime import datetime, timedelta

from confluent_kafka import Consumer, Producer
from confluent_kafka.admin import AdminClient, NewTopic

BOOTSTRAP = "localhost:9292"
T_IN, T_ENR, T_ANO = "ch08-login-events", "ch08-login-enriched", "ch08-login-anomalies"
WINDOW = timedelta(days=7)

IP_GEO = [("192.168.1.", "UK", "London"), ("203.0.113.", "US", "New York"), ("10.0.0.", "DE", "Berlin")]

# (user, время, ip, device, platform)
EVENTS = [
    ("user_1", "2025-06-01T09:00:00", "192.168.1.10", "iPhone 15", "ios"),
    ("user_2", "2025-06-01T09:05:00", "203.0.113.22", "MacBook Pro", "web"),
    ("user_1", "2025-06-02T10:00:00", "192.168.1.11", "Samsung Galaxy", "android"),
    ("user_1", "2025-06-03T11:00:00", "10.0.0.99", "Windows Laptop", "web"),
    ("user_2", "2025-06-04T08:00:00", "203.0.113.22", "MacBook Pro", "web"),
    ("user_1", "2025-06-05T12:00:00", "192.168.1.10", "iPhone 15", "ios"),
    ("user_2", "2025-06-09T08:00:00", "203.0.113.22", "MacBook Pro", "web"),
    ("user_1", "2025-06-12T12:00:00", "10.0.0.99", "Windows Laptop", "web"),
    ("user_2", "2025-06-12T13:00:00", "192.168.1.50", "iPhone 15", "ios"),
    ("user_3", "2025-06-12T14:00:00", "203.0.113.22", "Samsung Galaxy", "android"),
]


def reset_topics(admin):
    old = [t for t in (T_IN, T_ENR, T_ANO) if t in admin.list_topics(timeout=10).topics]
    if old:
        for f in admin.delete_topics(old, operation_timeout=30).values():
            f.result()
    for _ in range(30):  # после удаления имя может быть занято ещё пару секунд
        res = admin.create_topics([NewTopic(t, 1, 1) for t in (T_IN, T_ENR, T_ANO)])
        errs = [f.exception() for f in res.values() if f.exception()]
        if not errs:
            return
        time.sleep(1)
    raise RuntimeError(errs)


def read_all(topic, n):
    c = Consumer({"bootstrap.servers": BOOTSTRAP, "group.id": f"ch08-{uuid.uuid4().hex}",
                  "auto.offset.reset": "earliest"})
    c.subscribe([topic])
    out, end = [], time.time() + 30
    while len(out) < n and time.time() < end:
        m = c.poll(1.0)
        if m is not None and not m.error():
            out.append(json.loads(m.value()))
    c.close()
    return out


def enrich(e):
    geo = next(((c, city) for p, c, city in IP_GEO if e["ip"].startswith(p)), (None, None))
    kind = "mobile" if any(w in e["device"].lower() for w in ("iphone", "android", "galaxy")) else "desktop"
    return {**e, "device_type": kind, "country": geo[0], "city": geo[1]}


admin = AdminClient({"bootstrap.servers": BOOTSTRAP})
reset_topics(admin)
prod = Producer({"bootstrap.servers": BOOTSTRAP})

# 1. Источник: события входа в topic
for u, ts, ip, dev, pl in EVENTS:
    prod.produce(T_IN, key=u, value=json.dumps(
        {"user_id": u, "timestamp": ts, "ip": ip, "device": dev, "platform": pl}))
prod.flush()

# 2. Задача A: обогащение. Без состояния: каждое событие обрабатывается отдельно
enriched = [enrich(e) for e in read_all(T_IN, len(EVENTS))]
for e in enriched:
    prod.produce(T_ENR, key=e["user_id"], value=json.dumps(e))
prod.flush()

# 3. Задача B: аномалии. С состоянием: (пользователь, страна) -> время последнего входа
state, anomalies = {}, []
for e in read_all(T_ENR, len(EVENTS)):
    ts = datetime.fromisoformat(e["timestamp"])
    key = (e["user_id"], e["country"])
    last = state.get(key)
    if last is None or ts - last > WINDOW:
        anomalies.append({"user_id": e["user_id"], "timestamp": e["timestamp"],
                          "reason": "Login from new country", "country": e["country"]})
    state[key] = ts
for a in anomalies:
    prod.produce(T_ANO, key=a["user_id"], value=json.dumps(a))
prod.flush()

print(f"событий на входе: {len(EVENTS)}, обогащено: {len(enriched)}")
print(f"записей в состоянии (пользователь, страна): {len(state)}")
for a in read_all(T_ANO, len(anomalies)):
    print(a["timestamp"], a["user_id"], a["country"], "-", a["reason"])
