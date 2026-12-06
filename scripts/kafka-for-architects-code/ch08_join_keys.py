"""Глава 8: ключ для join, copartitioning и разница stream-table и table-table join.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch08_join_keys.py"""
import time
from confluent_kafka import Producer
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
ORDERS, PAYMENTS, REKEYED = "ch08-orders-by-id", "ch08-payments-by-id", "ch08-payments-by-order"
admin = AdminClient({"bootstrap.servers": BOOT})
old = [t for t in (ORDERS, PAYMENTS, REKEYED) if t in admin.list_topics(timeout=10).topics]
if old:
    for f in admin.delete_topics(old).values():
        f.result()
    time.sleep(2)
for f in admin.create_topics([NewTopic(t, 3, 1) for t in (ORDERS, PAYMENTS, REKEYED)]).values():
    f.result()

producer = Producer({"bootstrap.servers": BOOT, "partitioner": "murmur2_random"})
placed = {}  # (topic, ключ) -> партиция


def send(topic, key, value):
    producer.produce(topic, key=key, value=value,
                     on_delivery=lambda err, msg: placed.__setitem__((topic, key), msg.partition()))


pairs = [("o1", "p1"), ("o2", "p2"), ("o3", "p3"), ("o4", "p4"), ("o5", "p5"), ("o6", "p6")]
for order_id, payment_id in pairs:
    send(ORDERS, order_id, "заказ")                # ключ заказа: orderId
    send(PAYMENTS, payment_id, order_id)           # ключ платежа: paymentId, orderId лежит в значении
    send(REKEYED, order_id, payment_id)            # после selectKey: ключ платежа стал orderId
producer.flush(10)

same_before = sum(placed[(ORDERS, o)] == placed[(PAYMENTS, p)] for o, p in pairs)
same_after = sum(placed[(ORDERS, o)] == placed[(REKEYED, o)] for o, p in pairs)
print(f"пара заказ + платёж в одной партиции: до selectKey {same_before} из 6, после {same_after} из 6")

# stream-table join против table-table join: что происходит при обновлении профиля
events = [("profile", "Berlin"), ("order", "o1"), ("profile", "Paris"), ("order", "o2")]
city, last_order, st, tt = None, None, [], []
for kind, value in events:
    if kind == "profile":
        city = value
        if last_order:
            tt.append((last_order, city))          # table-table: обновление профиля даёт результат
    else:
        last_order = value
        st.append((value, city))                   # stream-table: результат даёт только заказ
        tt.append((value, city))
print("stream-table join:", st)
print("table-table join: ", tt)
