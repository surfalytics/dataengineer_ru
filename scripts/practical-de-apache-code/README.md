# Код конспекта Practical Data Engineering with Apache Projects

## Что запускается

| Часть | Где | Адрес с хоста |
|---|---|---|
| Postgres 17 + pgvector 0.8.7 | контейнер `pde-postgres` | `localhost:5442`, пользователь и пароль `postgres` |
| Kafka 4 (cp-kafka 8.4.1, KRaft) | контейнер `pde-kafka` | `localhost:9292` |
| Debezium Connect 3.7.1 | контейнер `pde-connect` | `http://localhost:8283` |
| ClickHouse 26.8 | контейнер `pde-clickhouse` | `http://localhost:8223`, пользователь `default`, пароль `clickhouse` |
| Spark 4.1.4 + Iceberg 1.12.0 + JDBC-драйвер Postgres | образ `practical-de-spark:4.1.4` | — |
| Python 3.12: psycopg, pgvector, confluent-kafka, clickhouse-connect, sentence-transformers, Airflow 3.4.0 | `.venv` этой папки | — |

Внутри сети Docker сервисы видны как `postgres:5432`, `kafka:9092`, `connect:8083` и `clickhouse:8123`. Так к ним обращаются Spark, Debezium и ClickHouse.

## Установка

Команды — из корня репозитория.

```sh
docker build -t practical-de-spark:4.1.4 scripts/practical-de-apache-code
uv venv --python 3.12 scripts/practical-de-apache-code/.venv
uv pip install --python scripts/practical-de-apache-code/.venv/bin/python -r scripts/practical-de-apache-code/requirements.txt
```

## Запуск

```sh
scripts/practical-de-apache-code/practical-python -I scripts/practical-de-apache-code/chNN_<имя>.py
scripts/practical-de-apache-code/practical-sql < query.sql
docker compose -f scripts/practical-de-apache-code/docker-compose.yml down -v   # остановить и удалить данные
```

- `practical-python` сначала запускает `services-up`: он поднимает контейнеры и ждёт, пока они ответят. Скрипт с `import pyspark` идёт в образ Spark, остальные — в `.venv`.
- `practical-sql` выполняет один SQL-блок. Первая строка `-- Postgres, база ch06` отправляет его в psql (база ch06), `-- ClickHouse, база ch07` — в clickhouse-client. Остальные блоки идут в DuckDB.
- Главы работают на одних и тех же сервисах, поэтому все имена начинаются с номера главы: базы `chNN`, topic, consumer group, коннекторы Debezium. Каждый скрипт удаляет и заново создаёт свои объекты, поэтому вывод одинаковый при каждом запуске.

## Чем наш код отличается от книги

- В книге lakehouse собран из MinIO, REST-каталога Iceberg и Jupyter. У нас таблицы Iceberg лежат в каталоге Hadoop во временной папке, а Spark читает исходные таблицы из Postgres по JDBC.
- DAG Airflow проверяет отдельный скрипт: он запускает `dag.test()` во временном `AIRFLOW_HOME`, без сервера. Задачи на Trino заменены задачами на Postgres или DuckDB.
- Superset, Trino, OpenSearch, Streamlit и Flink не запускаются: их код показан с пометкой «не запускается».

## Статус примеров

| Глава | Пример | Файл | Статус |
|---|---|---|---|
| 1 | DuckDB: ETL и ELT дают одну и ту же таблицу продаж, задания | страница, блоки `sql` | ok |
| 1 | Docker Compose и репозиторий книги (требования к стенду) | страница | не запускается: это описание окружения, не код |
| 2 | Iceberg в Spark: таблица с `truncate(1, last_name)`, 10 строк, фильтр `M%`, `snapshot`, `time travel`, `ADD COLUMN` | ch02_lakehouse.py | ok. Образ Spark, каталог Hadoop во временной папке |
| 2 | Модель слоя метаданных в DuckDB (задания на странице) | блоки `sql` на странице | ok |
| 2 | Docker Compose книги (Spark, MinIO, REST catalog, mc), Dockerfile, `spark-defaults.conf` | — | не запускается: нет MinIO, REST-каталога и Jupyter, замена: ch02_lakehouse.py |
| 2 | Spark SQL `CREATE TABLE ... PARTITIONED BY (truncate(...))` | страница | не запускается как блок страницы: выполняется в ch02_lakehouse.py |
| 2 | PyIceberg `load_catalog`, `scan`, CLI `list` / `describe` | страница | не запускается: PyIceberg в стенде нет, замена: `.files` и `.snapshots` в Spark SQL |
| 3 | Postgres (JDBC) + JSON -> bronze -> silver в Iceberg, проверка прав и идемпотентности | ch03_batch_etl.py | ok (same x6). Образ Spark. Исходные данные: SQL generate_series и random.Random(3) |
| 3 | Минимальная версия silver в DuckDB (задания на странице) | блоки `sql` на странице | ok |
| 3 | Скрипты `postgres_loader.py`, `minio_loader.py`, bronze_to_silver_transformer.py из книги | — | не запускается как в книге: нет MinIO, REST-каталога и Jupyter, код переписан в ch03_batch_etl.py |
| 3 | pyiceberg list / describe | — | не запускается: PyIceberg в стенде нет, замена: `.partitions` и `.snapshots` в Spark SQL |
| 4 | Схемы silver и gold в DuckDB: четыре gold-таблицы из книги, пятая метрика, ловушка join в конверсии, текстовая диаграмма | блоки `sql` на странице 04-superset.md | ok (check_code.py) |
| 4 | CTAS в Trino для sales_performance_24h (CURRENT_TIMESTAMP, INTERVAL '24' HOUR) | блок `sql` на странице | не запускается: Trino и каталог Iceberg в стенде нет, замена: тот же запрос в DuckDB |
| 4 | Superset: подключение trino://admin@trino:8080/iceberg, SQL Lab, charts, дашборд | — | не запускается: Superset в стенде нет |
| 4 | docker-compose, lakehouse-preparer.sh, iceberg.properties из книги | — | не запускается: нет MinIO, REST-каталога и Jupyter |
| 5 | DAG сегментов: `segment_users` >> `export_to_csv` >> `upload_to_bucket` >> `notify_success` на DuckDB, папках и файле-письме. Airflow 3.4.0 | ch05_segments_dag.py | ok |
| 5 | Запуск DAG без сервера через `dag.test()` для двух дат и повтор первой | ch05_check.py | ok |
| 5 | DuckDB: запрос сегментов как функция даты, полная пересборка, сравнение двух дат | страница, блоки `sql` | ok |
| 5 | Docker Compose Airflow, TLS и пароли Trino, TrinoOperator, MinIO, EmailOperator с MailHog | страница | не запускается: в нашем стенде нет Trino, MinIO и MailHog |
| 6 | Debezium: snapshot, конверт события, `u` `c` `d`, tombstone, `REPLICA IDENTITY FULL` | ch06_raw_events.py | ok |
| 6 | SMT unwrap + extractKey, имитация OpenSearch sink (ключ -> документ), delete и tombstone | ch06_smt_unwrap.py | ok |
| 6 | Postgres: таблица `items`, `wal_level`, `replica identity`, `logical decoding` через `test_decoding` | страница, блоки `-- Postgres, база ch06` | ok |
| 6 | DuckDB: проигрываем журнал изменений в текущее состояние | страница, блоки `sql` | ok |
| 6 | Docker Compose книги (ZooKeeper, OpenSearch, Redpanda Console, loadgen) | страница | не запускается: нет OpenSearch и ZooKeeper, наш стенд на Kafka 4 (KRaft) |
| 6 | Конфигурация OpenSearch sink connector | страница | не запускается: в нашем стенде нет OpenSearch |
| 7 | Postgres `purchases` -> Debezium -> Kafka -> ClickHouse (Kafka-таблица, `MergeTree`, `materialized view`), запросы дашборда через clickhouse_connect, update и `ReplacingMergeTree` с `FINAL` | ch07_clickhouse_cdc.py | ok |
| 7 | ClickHouse: `Null`-таблица вместо Kafka, `materialized view`, два запроса дашборда | страница, блок `-- ClickHouse, база ch07` | ok |
| 7 | DuckDB: те же запросы, дубли после update и `QUALIFY` | страница, блоки `sql` | ok |
| 7 | DDL с движком `Kafka` для ClickHouse | страница | не запускается: нужны Kafka и topic, то же самое делает ch07_clickhouse_cdc.py |
| 7 | Приложение Streamlit (`app.py`) | страница | не запускается: в нашем стенде нет Streamlit |
| 7 | Docker Compose книги (ZooKeeper, Redpanda Console, loadgen, Streamlit) | страница | не запускается: наш стенд на Kafka 4 (KRaft) |
| 8 | Мини-версия на Python: Kafka `ch08-login-events` -> обогащение -> состояние (пользователь, страна) -> аномалии в `ch08-login-anomalies` | ch08_login_stream.py | ok |
| 8 | DuckDB: обогащение через `LIKE`-join с `ip_geo` и аномалии «новая страна за 7 дней» | страница, блоки `sql` | ok |
| 8 | Flink SQL: 4 таблицы, 2 запроса `INSERT INTO ... SELECT` | страница | не запускается: в нашем стенде нет Flink |
| 8 | Docker Compose книги (ZooKeeper, Kafka 3.6, Flink 1.16) и команды `kafka-topics.sh` | страница | не запускается: наш стенд на Kafka 4 (KRaft), без Flink |
| 8 | Симулятор `generate_load.py` (kafka-python) | страница | не запускается: бесконечный цикл со случайными данными |
| 9 | Признаки в Iceberg gold, ALS, запись в Postgres, проверка PK | ch09_als.py | ok (образ practical-de-spark:4.1.4, same x6) |
| 9 | Запрос Flask-endpoint без Flask | ch09_serve.py | ok (после ch09_als.py) |
| 9 | Код Flask app.py | — | не запускается: нужны Flask и контейнер |
| 9 | Практика в DuckDB | страница | ok |
| 10 | Postgres + pgvector: таблица `reviews` `vector(384)`, embeddings `all-MiniLM-L6-v2`, поиск `<=>`, `ILIKE`, ошибка размерности, индекс `HNSW` | ch10_search.py | ok (база `ch10_py`) |
| 10 | Операторы `<=>`, `<->`, `<#>` на векторах из трёх чисел | страница, `ch10_sql/ch10_toy.sql` (`-- Postgres, база ch10`) | ok |
| 10 | Индекс `HNSW` на таблице `toy` | страница, `ch10_sql/ch10_index.sql` | ok |
| 10 | DuckDB: `list_cosine_similarity`, поиск по слову и по смыслу, нормирование | страница, `ch10_sql/ch10_duck_*.sql` | ok |
| 10 | Docker Compose книги (`postgres`, `streamlit`) и `reviews.sql` | страница | не запускается: в нашем стенде Postgres 17 и Python вместо Streamlit |
| 10 | Streamlit `app.py`, `embedding_generator.py` (psycopg2) | страница | не запускается: нет Streamlit, логику повторяет `ch10_search.py` |
