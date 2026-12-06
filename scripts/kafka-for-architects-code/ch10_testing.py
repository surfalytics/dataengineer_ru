"""Глава 10: тесты Kafka-приложения. Unit-тест с mock не трогает Kafka.
Integration-тест работает с настоящей Kafka на localhost:9192.
Запуск: scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/ch10_testing.py"""
import json
import time
import unittest
from unittest.mock import Mock

from confluent_kafka import Consumer, Producer
from confluent_kafka.admin import AdminClient, NewTopic

BOOT = "localhost:9192"
TOPIC = "ch10-profile-events"


class ProfileService:
    """Обновляет профиль и сообщает об этом в Kafka."""

    def __init__(self, producer):
        self.producer = producer

    def update_name(self, customer_id, name):
        event = {"customerId": customer_id, "name": name}
        self.producer.produce(TOPIC, key=customer_id, value=json.dumps(event),
                              headers=[("producer", b"profile.srv")])
        self.producer.flush(10)
        return event


class Customer360Service:
    """Собирает агрегат клиента из сообщений."""

    def __init__(self):
        self.customers = {}

    def handle(self, key, value):
        self.customers[key] = json.loads(value)


class UnitTests(unittest.TestCase):
    def test_producer_gets_right_arguments(self):
        producer = Mock()  # вместо настоящего producer: сети нет
        ProfileService(producer).update_name("cust-1", "Anna")
        args, kwargs = producer.produce.call_args
        self.assertEqual(args[0], TOPIC)
        self.assertEqual(kwargs["key"], "cust-1")
        self.assertEqual(json.loads(kwargs["value"])["name"], "Anna")

    def test_consumer_handler_builds_state(self):
        svc = Customer360Service()
        svc.handle("cust-1", '{"customerId": "cust-1", "name": "Anna"}')  # как будто пришло из Kafka
        self.assertEqual(svc.customers["cust-1"]["name"], "Anna")


def recreate_topic():
    admin = AdminClient({"bootstrap.servers": BOOT})
    if TOPIC in admin.list_topics(timeout=10).topics:
        admin.delete_topics([TOPIC])[TOPIC].result()
        for _ in range(30):
            if TOPIC not in admin.list_topics(timeout=10).topics:
                break
            time.sleep(1)
    for f in admin.create_topics([NewTopic(TOPIC, num_partitions=3, replication_factor=1)]).values():
        f.result()


def new_consumer(group):
    c = Consumer({"bootstrap.servers": BOOT, "group.id": group, "auto.offset.reset": "earliest"})
    c.subscribe([TOPIC])
    return c


def poll_one(consumer):
    for _ in range(60):
        msg = consumer.poll(1.0)
        if msg is not None and not msg.error():
            return msg
    raise TimeoutError("сообщение не пришло")


def integration_producer_test():
    """ProfileService пишет в настоящую Kafka. Тестовый consumer читает и проверяет."""
    consumer = new_consumer("ch10-test-reader")
    ProfileService(Producer({"bootstrap.servers": BOOT, "acks": "all"})).update_name("cust-7", "Boris")
    msg = poll_one(consumer)
    consumer.close()
    assert msg.key() == b"cust-7"
    assert json.loads(msg.value())["name"] == "Boris"
    assert dict(msg.headers())["producer"] == b"profile.srv"
    print("integration producer: ключ, значение и заголовок на месте, partition =", msg.partition(),
          "offset =", msg.offset())


def integration_consumer_test():
    """Тестовый producer шлёт событие. Настоящий consumer вызывает Customer360Service."""
    svc = Customer360Service()
    producer = Producer({"bootstrap.servers": BOOT})
    producer.produce(TOPIC, key="cust-8", value='{"customerId": "cust-8", "name": "Vera"}')
    producer.flush(10)
    consumer = new_consumer("ch10-test-consumer")
    # у topic после первого теста уже есть сообщение cust-7: читаем, пока не увидим cust-8
    while True:
        msg = poll_one(consumer)
        svc.handle(msg.key().decode(), msg.value())
        if msg.key() == b"cust-8":
            break
    consumer.close()
    assert svc.customers["cust-8"]["name"] == "Vera"
    print("integration consumer: агрегат cust-8 собран, имя =", svc.customers["cust-8"]["name"])


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=0, stream=open("/dev/null", "w")).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(UnitTests))
    print("unit-тесты (mock, без Kafka): запущено", result.testsRun, "ошибок", len(result.failures) + len(result.errors))
    recreate_topic()
    integration_producer_test()
    integration_consumer_test()
