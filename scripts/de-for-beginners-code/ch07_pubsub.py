"""Глава 7: pub/sub в миниатюре: topics, подписчики, dead letter queue, offset и checkpoint."""
KNOWN_TOPICS = ("order/placed", "order/shipped")
REQUIRED_FIELDS = ("order_id", "customer_name")  # схема события версии 1


class Broker:
    def __init__(self):
        self.topics = {name: [] for name in KNOWN_TOPICS}  # журнал сообщений: только добавляем
        self.subscribers = {name: [] for name in KNOWN_TOPICS}
        self.dead_letters = []

    def subscribe(self, topic, who):
        self.subscribers[topic].append(who)

    def publish(self, topic, event):
        if topic not in self.topics:
            self.dead_letters.append({"topic": topic, "event": event, "reason": "неизвестный topic"})
        elif any(field not in event for field in REQUIRED_FIELDS):
            self.dead_letters.append({"topic": topic, "event": event, "reason": "нет обязательного поля"})
        else:
            self.topics[topic].append(event)

    def read(self, topic, offset):
        return self.topics[topic][offset:]


broker = Broker()
broker.subscribe("order/placed", "customer_app")
broker.subscribe("order/placed", "warehouse")
broker.subscribe("order/shipped", "delivery")
for i in (101, 102, 103, 104):
    broker.publish("order/placed", {"order_id": i, "customer_name": "Jane"})
broker.publish("order/shipped", {"order_id": 101, "customer_name": "Jane"})
broker.publish("order/cancelled", {"order_id": 105, "customer_name": "Jane"})  # такого topic нет
broker.publish("order/placed", {"order_id": 106})  # нет customer_name

print("сообщений в order/placed:", len(broker.topics["order/placed"]))
print("подписчики order/placed:", broker.subscribers["order/placed"])
print("dead letter queue:", [(d["topic"], d["reason"]) for d in broker.dead_letters])

# consumer читает порциями по 2 сообщения и сохраняет offset (checkpoint) после порции
processed = []
checkpoint = 0


def consume(crash_after=None):
    global checkpoint
    offset = checkpoint
    seen = 0
    while offset < len(broker.topics["order/placed"]):
        batch = broker.read("order/placed", offset)[:2]
        for event in batch:
            processed.append(event["order_id"])
            seen += 1
            if crash_after == seen:
                return "сбой"
        offset += len(batch)
        checkpoint = offset  # порция обработана, сохраняем позицию
    return "готово"


print("запуск 1:", consume(crash_after=3), "| checkpoint =", checkpoint)
print("запуск 2:", consume(), "| checkpoint =", checkpoint)
print("обработано (at-least-once):", processed)
print("после дедупликации:", list(dict.fromkeys(processed)))
