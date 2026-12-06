# Код конспекта Architecting an Apache Iceberg Lakehouse

## Запуск

Python 3.12, PyIceberg 0.12.0 (каталог SqlCatalog на SQLite), pyarrow 26.0.1, DuckDB 1.4.3 и pandas 3.1.2. Команды — из корня репозитория.

```sh
uv venv --python 3.12 scripts/iceberg-lakehouse-code/.venv
uv pip install --python scripts/iceberg-lakehouse-code/.venv/bin/python -r scripts/iceberg-lakehouse-code/requirements.txt
scripts/iceberg-lakehouse-code/.venv/bin/python -I scripts/iceberg-lakehouse-code/chNN_<имя>.py
```

В книге практика идёт на Spark, Dremio, Nessie и MinIO в Docker. Наши скрипты делают то же на PyIceberg и читают таблицы через DuckDB. Каждый запуск пишет таблицы в новую временную папку.

## Статус примеров

| Глава | Пример | Файл | Статус |
|---|---|---|---|
| 1 | В главе нет кода | — | ok (кода нет) |
| 2 | Hidden partitioning, статистика манифестов, отсечение, time travel (в книге кода нет, пример наш) | ch02_metadata_pruning.py | ok (same x6). Нужен `pyiceberg-core` для записи в таблицу с partition-преобразованием: добавлен в venv, нет в requirements.txt |
| 3 | Таблица fashion_sales, файлы в warehouse, запрос DuckDB | ch03_create_table.py | ok |
| 3 | Snapshot, time travel, отсечение файлов, schema evolution | ch03_snapshots.py | ok |
| 3 | Spark: namespace и writeTo | page block | не запускается: нужен Spark с Iceberg |
| 3 | Dremio: table_snapshot, AT SNAPSHOT | page block | не запускается: нужен Dremio |
| 3 | Практика в DuckDB (VALUES, GROUP BY, окно) | page block | ok |
| 4 | Код главы | — | нет кода в главе: чисто организационная глава, примеров SQL и Python нет |
| 5 | В главе нет кода (только схемы и таблицы) | — | ok: кода нет |
| 6 | append, overwrite partition, snapshot, DuckDB | ch06_write_ops.py | ok |
| 6 | upsert (аналог MERGE INTO) | ch06_upsert.py | ok |
| 6 | fail-fast, casting, DLQ, schema evolution | ch06_schema_dlq.py | ok |
| 6 | два писателя и повтор фиксации | ch06_commit_conflict.py | ok |
| 6 | Spark append, overwritePartitions, MERGE INTO, Structured Streaming; Flink SQL | (на странице) | не запускается: нужен Spark с Iceberg (Flink) |
| 7 | Каталог хранит имя таблицы и ссылку на файл метаданных (SqlCatalog на SQLite, чтение через DuckDB) | `ch07_catalog_pointer.py` | ok |
| 7 | Оптимистическая фиксация: два писателя, повтор попытки клиентом | `ch07_optimistic_commit.py` | ok |
| 7 | Настройка AWS Glue для Iceberg (Spark conf) | блок на странице | не запускается: нужен AWS Glue |
| 8 | Запрос с агрегатами к `iceberg.store.orders` (Dremio, рис. 8.8), блок на странице | — | не запускается: нужен Dremio. В главе больше нет кода |
| 9 | В главе нет кода | — | ok: код не нужен |
| 10 | Мелкие файлы, таблицы метаданных, compaction (замена `rewrite_data_files`) | ch10_small_files.py | ok |
| 10 | Удаление устаревших snapshot, метка, файлы без ссылок | ch10_expire.py | ok |
| 10 | `rewrite_data_files`, `rewrite_manifests`, `expire_snapshots` (Spark), `OPTIMIZE`, `VACUUM` (Dremio) | на странице | не запускается: нужен Spark с Iceberg (и Dremio) |
| 10 | Практика в DuckDB: отчёт по мелким файлам и расчёт удаления snapshot | на странице | ok |
| 11 | Триггеры обслуживания по metadata tables и политики на таблицу | ch11_metadata_triggers.py | ok (PyIceberg, DuckDB; compaction как overwrite) |
| 11 | Аудит snapshot, метки и ветки, `snapshot_properties` | ch11_audit_snapshots.py | ok |
| 11 | Логическое и физическое удаление | ch11_secure_delete.py | ok (PyIceberg `expire_snapshots` не удаляет файлы, файлы без ссылок чистим сами) |
| 11 | rollback, register_table, проверка файлов, абсолютные пути | ch11_recovery.py | ok |
| 11 | Airflow DAG, dbt-макрос, Prometheus, OpenLineage, CALL-процедуры | в тексте главы | не запускается: нужен Airflow, Spark с Iceberg, Nessie |
| 11 | Практика DuckDB: триггеры, аудит, кандидаты на expire | в тексте главы (SQL) | ok |
