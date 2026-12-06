# Код конспекта Kafka for Architects

## Запуск

Python 3.12 и confluent-kafka 2.16.2 (с Schema Registry и Avro). Kafka 4 (KRaft, один брокер) и Schema Registry работают в Docker: образы confluentinc/cp-kafka:8.4.1 и cp-schema-registry:8.4.1. Порты на хосте: Kafka — 9192, Schema Registry — 8182. Команды — из корня репозитория.

```sh
uv venv --python 3.12 scripts/kafka-for-architects-code/.venv
uv pip install --python scripts/kafka-for-architects-code/.venv/bin/python -r scripts/kafka-for-architects-code/requirements.txt
scripts/kafka-for-architects-code/kafka-python -I scripts/kafka-for-architects-code/chNN_<имя>.py
```

Обёртка kafka-python сначала запускает kafka-up: он поднимает контейнеры и ждёт, пока они ответят. Остановить контейнеры: docker compose -f scripts/kafka-for-architects-code/docker-compose.yml down. Каждый скрипт удаляет и заново создаёт свои topic, поэтому вывод одинаковый при каждом запуске.

## Статус примеров

| Глава | Пример | Файл | Статус |
|---|---|---|---|
| 1 | Commit log: независимые подписчики, продолжение с сохранённого offset, replay и исправление ошибки новым сообщением (Python, confluent-kafka) | ch01_commit_log.py | ok |
| 2 | Ключ, партиция, offset, перекос по ключу (Python, confluent-kafka) | ch02_partitions.py | ok |
| 2 | Replication factor, leader и ISR (Python) | ch02_replication.py | ok |
| 2 | Compacted topic, tombstone, offset после compaction (Python) | ch02_compaction.py | ok |
| 2 | AsyncAPI-описание topic Customer 360 (YAML) | ch02_asyncapi.yaml | не запускается: файл описания, показан на странице как текст |
| 3 | Ключ сообщения и партиция, порядок offset по ключу (Python, confluent-kafka) | ch03_keys.py | ok |
| 3 | Что видит producer при acks=0, 1, all (Python) | ch03_acks.py | ok |
| 3 | Конфигурация listeners, bootstrap.servers, serializers (Java properties, AsyncAPI YAML) | — | не запускается: файлы конфигурации, показаны на странице как текст |
| 4 | Consumer group, rebalance, commit, lag, auto.offset.reset (Python, confluent-kafka) | ch04_group.py | ok |
| 4 | Чтение с заданного offset и по времени (Python) | ch04_seek.py | ok |
| 4 | Потерянное обновление и optimistic locking (Python, SQLite) | ch04_optimistic_lock.py | ok |
| 4 | Конфигурация consumer, AsyncAPI YAML (properties, YAML) | — | не запускается: файлы конфигурации, показаны на странице как текст |
| 5 | Compacted topic: из 11 сообщений остаются последние значения ключей и tombstone (Python, confluent-kafka) | ch05_compacted.py | ok |
| 5 | Большое сообщение: отказ клиента и broker, ссылочное сообщение (Python) | ch05_large.py | ok |
| 5 | Порядок только внутри партиции: topic с 3 партициями и с одной (Python) | ch05_order.py | ok |
| 5 | Настройки больших сообщений (message.max.bytes, replica.fetch.max.bytes, max.partition.fetch.bytes, fetch.max.bytes, buffer.memory) | — | не запускается: имена свойств в таблице на странице, отдельного кода нет |
| 6 | Какие изменения схемы разрешают BACKWARD, FORWARD, FULL (Python, Schema Registry) | ch06_compat.py | ok |
| 6 | Формат сообщения (magic byte, schema ID) и три стратегии имени subject (Python, Avro) | ch06_subjects.py | ok |
| 6 | Ядовитое сообщение: проверка у producer, повтор у consumer, dead letter queue (Python) | ch06_poison.py | ok |
| 6 | Схемы Avro, Protobuf, JSON Schema, AsyncAPI, конфигурация serializer (Java properties, YAML, curl) | — | не запускается: файлы схем и конфигурации, показаны на странице как текст |
| 7 | Request-reply: correlation ID и reply topic на экземпляр (Python, confluent-kafka) | ch07_request_reply.py | ok |
| 7 | Транзакция read-process-write, `read_committed` и `read_uncommitted` (Python) | ch07_transactions.py | ok |
| 7 | Transactional outbox и дубли на relay (Python, sqlite3 вместо боевой СУБД) | ch07_outbox.py | ok |
| 7 | Event sourcing: snapshot на offset 800 против полного replay (Python) | ch07_snapshot.py | ok |
| 7 | Конфигурация JDBC source connector (JSON) | — | не запускается: нужен сервер Kafka Connect и база |
| 8 | Filter, count по региону, state store и восстановление из changelog topic (Python, confluent-kafka; вместо Java Kafka Streams) | ch08_state_changelog.py | ok |
| 8 | Окна tumbling, hopping, session и grace period (чистый Python) | ch08_windows.py | ok |
| 8 | Ключ для join, copartitioning, stream-table и table-table join (Python, confluent-kafka) | ch08_join_keys.py | ok |
| 8 | Listing 8.1: OrderApp на Kafka Streams (Java) | — | не запускается: нужны Java и Kafka Streams, на странице показан как текст |
| 8 | Listings 8.2-8.6: запросы KSQL | — | не запускается: нужен сервер ksqlDB, на странице показаны как текст |
| 9 | Метаданные топика, `__consumer_offsets` и `__cluster_metadata` (Python, confluent-kafka) | ch09_metadata.py | ok |
| 9 | Правило 2N+1 и потеря дата-центра (Python, без Kafka) | ch09_quorum.py | ok |
| 9 | Конфигурации KRaft, TLS, SASL, ACL (properties, shell) | — | не запускается: нужны сертификаты и защищённый кластер; показаны на странице как текст |
| 10 | GitOps в миниатюре: желаемое состояние, план, применение, дрейф (Python, Admin API) | ch10_gitops.py | ok |
| 10 | Unit-тест с mock и integration-тест на живой Kafka (Python, confluent-kafka) | ch10_testing.py | ok |
| 11 | `consumer lag` по партициям и `under-replicated partitions` (Python, confluent-kafka) | ch11_lag.py | ok |
| 11 | Команды `kafka-reassign-partitions.sh`, Prometheus, Ansible | — | не запускается: в главе нет кода, это описание инструментов |
| 12 | `compacted topic` как простой `feature store`: последнее значение по ключу (Python, confluent-kafka) | ch12_feature_store.py | ok |
| 12 | Lambda, WASM, KIP-1150, модель на потоке (схемы и текст, кода в главе нет) | — | не запускается: в книге нет кода |
