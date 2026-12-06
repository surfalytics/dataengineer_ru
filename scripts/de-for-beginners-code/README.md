# Код конспекта Data Engineering for Beginners

## Запуск

Python 3.12, DuckDB 1.4.3 (как CLI duckdb), pandas 3.1.2 и Apache Airflow 3.4.0. Команды — из корня репозитория.

```sh
uv venv --python 3.12 scripts/de-for-beginners-code/.venv
uv pip install --python scripts/de-for-beginners-code/.venv/bin/python -r scripts/de-for-beginners-code/requirements.txt
scripts/de-for-beginners-code/.venv/bin/python -I scripts/de-for-beginners-code/chNN_<имя>.py
```

Книга использует SQL Server, у нас все запросы переписаны для DuckDB.

## Статус примеров

| Глава | Пример | Файл | Статус |
|---|---|---|---|
| 1 | Три вида данных в DuckDB: таблица, JSON, чистка записей | ch01_practice.sql (запуск: ch01_practice.py) | ok |
| 2 | Мини-цикл данных на DuckDB: staging, очистка, `view`, метаданные, уровни доступа | ch02_practice.sql | ok |
| 2 | Пять стадий цикла на событиях JSON Lines (seed 42) | ch02_lifecycle.py | ok (same x6) |
| 3 | Таблицы, ключи, CHECK, транзакции, JSON-документы, задания (SQL для DuckDB) | ch03_practice.sql, запуск через ch03_run_sql.py | ok |
| 3 | Отказ при нарушении PK, FK и CHECK | ch03_constraints.py | ok |
| 3 | GRANT/REVOKE, SAVEPOINT, SET TRANSACTION ISOLATION LEVEL | на странице | не запускается: нет в DuckDB |
| 4 | Все запросы главы (SELECT, WHERE, JOIN, CTE, окна) на DuckDB | ch04_sql_examples.sql | ok |
| 4 | Запуск всех запросов из Python (`duckdb`), 6 одинаковых запусков | ch04_sql_examples.py | ok |
| 4 | TOP 2 из SQL Server | — | заменено на `LIMIT 2` (DuckDB) |
| 5 | Нормализация, ограничения, индекс, view, задания (DuckDB) | ch05_practice.sql | ok |
| 5 | Выбор shard по user_id, чётность и хеш | ch05_sharding.py | ok (same x6) |
| 5 | CREATE TABLE ... PARTITION BY RANGE, CREATE MATERIALIZED VIEW (книга) | — | не запускается: нет в DuckDB, показаны как справка |
| 6 | OLTP-таблицы, ETL в star schema, SCD 1 и 2, incremental load (DuckDB) | ch06_practice.sql | ok |
| 6 | Зоны data lake и schema-on-read (Python + DuckDB) | ch06_lake_zones.py | ok |
| 7 | Batch ETL по клиентам пекарни: pandas и DuckDB | ch07_batch_etl.py | ok |
| 7 | Pub/sub, DLQ, offset и checkpoint в миниатюре | ch07_pubsub.py | ok |
| 7 | Окна, watermark на DuckDB SQL | ch07_windows.sql | ok |
| 7 | DAG customer_etl для Airflow 3.4 | ch07_customer_dag.py | ok |
| 7 | Запуск DAG через dag.test() и проверка цикла | ch07_airflow_check.py | ok |
| 8 | Проверки полноты, согласованности, уникальности, валидности (DuckDB) | ch08_practice.sql | ok |
| 8 | Ограничения `CHECK` и `UNIQUE` отклоняют плохие строки | ch08_check_constraint.py | ok |
| 8 | `CHECK`, `IS NULL` и `UNIQUE` на SQL Server | — | не запускается: только SQL Server, у нас версия для DuckDB |
| 9 | Контрольная сумма SHA-256, проверка файла, маска секрета | ch09_checksum.py | ok |
| 9 | Маскирование, RBAC, ACL, аудит прав (DuckDB) | ch09_security.sql | ok |
| 9 | Запрос к API по HTTPS и пароль из переменной окружения | — | не запускается: нужен внешний API |
| 10 | Каталог метаданных, уровни, роли, retention 30 дней, lineage (рекурсивный CTE) в DuckDB | ch10_governance.sql, ch10_governance.py | ok |
| 11 | MapReduce: word count с тремя reducer на чистом Python | ch11_mapreduce.py | ok (same x6) |
| 11 | Блоки HDFS и репликация: что теряется при падении узлов | ch11_hdfs_replication.py | ok (same x6) |
| 11 | CSV и Parquet, статистика колонок, word count в SQL (DuckDB) | ch11_file_formats.sql | ok |
| 12 | Правила жизненного цикла и модели оплаты в DuckDB (в книге кода нет, пример наш) | ch12_cloud_costs.sql | ok |
| 13 | Отток по логам, CTE и задания (DuckDB) | ch13_churn.sql | ok |
| 13 | Coding interview: группировка по IP, Counter, retry с backoff | ch13_interview.py | ok |
