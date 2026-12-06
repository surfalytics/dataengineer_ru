# Код конспекта Data Engineering with AWS

## Запуск

Python 3.12, DuckDB 1.4.3, pandas 3.1.2 и pyarrow 26.0.1. Команды — из корня репозитория.

```sh
uv venv --python 3.12 scripts/de-with-aws-code/.venv
uv pip install --python scripts/de-with-aws-code/.venv/bin/python -r scripts/de-with-aws-code/requirements.txt
scripts/de-with-aws-code/.venv/bin/python -I scripts/de-with-aws-code/chNN_<имя>.py
```

Здесь ничего не запускается в AWS. Скрипты показывают идеи книги локально: на Python и DuckDB.

## Статус примеров

| Глава | Пример | Файл | Статус |
|---|---|---|---|
| 1 | В главе нет кода: только шаги в консоли AWS, они пересказаны списками | — | ok (кода нет) |
| 2 | ELT и star/snowflake schema на DuckDB | ch02_star_elt.py | ok |
| 2 | CSV и Parquet, чтение одного столбца | ch02_columnar.py | ok |
| 2 | Зоны озера в папках, hot/cold запрос | ch02_zones.py | ok |
| 2 | `aws s3 mb` для бакетов landing/clean/curated | (на странице) | не запускается: нужен аккаунт AWS |
| 3 | Применение журнала DMS (CDC) к снимку | ch03_dms_cdc.py | ok |
| 3 | Буфер Kinesis Firehose: лимит по размеру или времени | ch03_firehose_buffer.py | ok |
| 3 | Запрос к таблице хранилища и файлам озера (идея Spectrum) | ch03_spectrum_like.py | ok |
| 3 | Lambda CSV в Parquet, локальная версия | ch03_lambda_local.py | ok |
| 3 | Lambda CSV в Parquet с awswrangler (как в книге) | ch03_lambda_aws.py | не запускается: нужен аккаунт AWS |
| 4 | Повторная идентификация по индексу, полу и дате рождения | ch04_reidentify.py | ok |
| 4 | `tokenization` и атака на хеш | ch04_tokenize_hash.py | ok |
| 4 | Профиль столбцов и правила в стиле DQDL (DuckDB) | ch04_profile_quality.py | ok |
| 4 | Проверка IAM-политики (Action, Resource, IP) | ch04_iam_policy.py | ok |
| 4 | Слои прав IAM и Lake Formation, исключённый столбец | ch04_lake_formation.py | ok |
| 4 | Консольные шаги IAM и Lake Formation | - | не запускается: нужен аккаунт AWS |
| 5 | landing zone -> clean zone: проверка качества, стандартизация, Parquet, partition по дате (DuckDB) | ch05_clean_zone.py | ok |
| 6 | JSON с разными полями читается в одну таблицу | ch06_semi_structured.py | ok |
| 6 | Glue job bookmark: только новые строки | ch06_job_bookmark.py | ok |
| 6 | Буфер Firehose, префикс по году и месяцу, шаблон KDG | ch06_kdg_firehose.py | ok |
| 6 | Дедупликация при at-least-once | ch06_dedupe.py | ok |
| 6 | Политика IAM для DMS (JSON на странице) | — | не запускается: нужен аккаунт AWS |
| 7 | CSV и Parquet, метаданные, partitioning по году (DuckDB) | ch07_parquet_partition.py | ok |
| 7 | Практика: join, предагрегация, очистка и PII, CDC (SQL) | ch07_practice.sql | ok |
| 7 | Glue Studio job (консоль) | пошаговый пересказ на странице | не запускается: нужен аккаунт AWS |
| 8 | Recipe DataBrew локально: left join, заглавные буквы, lowercase, CSV | ch08_databrew_recipe.py | ok |
| 8 | Консольные шаги DataBrew (datasets, project, recipe, job) | — | не запускается: нужен аккаунт AWS |
| 9 | Zone Maps: сколько блоков читает фильтр | ch09_zone_maps.py | ok |
| 9 | Стили распределения EVEN, KEY, ALL | ch09_distribution.py | ok |
| 9 | Правило S3 Lifecycle по возрасту | ch09_lifecycle.py | ok |
| 9 | MERGE, выгрузка в Parquet с partitions, materialized view, approx distinct (DuckDB) | ch09_duckdb_practice.sql | ok |
| 9 | COPY, UNLOAD, CREATE EXTERNAL SCHEMA и TABLE в Redshift | страница главы | не запускается: нужен Redshift |
| 10 | DAG из рис. 10.1: волны запуска и цикл | ch10_dag.py | ok |
| 10 | Retry с exponential backoff, мягкий и жёсткий сбой | ch10_retry_backoff.py | ok |
| 10 | Проверка файлов по manifest (размер, SHA-256) | ch10_manifest.py | ok |
| 10 | Triggering criteria Glue workflow: 100 событий или час | ch10_glue_trigger.py | ok |
| 10 | Lambda из книги и локальная state machine с Choice, Catch, Pass | ch10_step_functions.py | ok |
| 10 | Airflow DAG (фрагмент на странице) | — | не запускается: нужен Airflow и аккаунт AWS |
| 10 | Шаблон события EventBridge (JSON на странице) | — | не запускается: нужен аккаунт AWS |
| 11 | CSV против Parquet, partition pruning, доля байт колонок | ch11_partition_pruning.py | ok |
| 11 | approx_count_distinct против count distinct | ch11_approx_distinct.py | ok |
| 11 | Модель workgroup: лимиты, кэш результатов, пороги | ch11_workgroup_sim.py | ok |
| 11 | SQL-практика на DuckDB (view, UNION ALL, топ категорий) | в тексте страницы | ok |
| 11 | CTAS и approx_distinct в Athena | в тексте страницы | не запускается: нужны Athena и таблицы |
| 12 | Цены QuickSight и размер SPICE | ch12_pricing.py | ok |
| 12 | Фильтр городов по населению (Points on map) | ch12_cities_filter.py | ok |
| 12 | Шаги регистрации в QuickSight, загрузка CSV, публикация dashboard | — | не запускается: нужен аккаунт AWS (шаги пересказаны в тексте) |
| 13 | Lambda: SQS -> Comprehend (с заменой клиента) | ch13_comprehend_reviews.py | ok |
| 13 | boto3-вызов Comprehend | (на странице) | не запускается: нужен аккаунт AWS |
| 14 | COW и MOR на маленькой таблице | ch14_cow_vs_mor.py | ok |
| 14 | Мини-модель метаданных Iceberg: commit, time travel, optimize, vacuum | ch14_mini_iceberg.py | ok |
| 14 | DuckDB: snapshot как таблица файлов, pruning по min/max, правило vacuum | ch14_practice.sql | ok |
| 14 | Athena: CREATE TABLE Iceberg, INSERT, DELETE, OPTIMIZE, VACUUM | (в тексте страницы) | не запускается: нужен аккаунт AWS |
| 15 | Автопроверка стандартов governance для data products (DuckDB) | ch15_governance_check.py | ok |
| 15 | Поиск и подписка в стиле DataZone, managed и unmanaged | ch15_subscription.py | ok |
| 15 | Практика DataZone в консоли AWS | — | не запускается: нужен аккаунт AWS (шаги пересказаны на странице) |
| 16 | Подстановка параметров в шаблон CloudFormation (модель) | ch16_cfn_params.py | ok |
| 16 | SQL Glue job «streams by category» на DuckDB и unit-тест | ch16_streams_by_category.py | ok |
| 16 | YAML-шаблон Glue job, CLI Cloud9, PySpark-код Glue | (блоки на странице) | не запускается: нужен аккаунт AWS |
| 17 | Модель двух очередей SQS у Netflix: пик сообщений «в полёте» | ch17_mouthful.py | ok |
| 17 | CodeWhisperer: колонка total_price (локальная версия на pandas, в книге PySpark) | ch17_total_price.py | ok |
| 17 | Цена Glue job: 10 DPU по умолчанию и 2 DPU | ch17_glue_cost.py | ok |
| 17 | Шаги уборки: Billing console, удаление Redshift, RDS, QuickSight, закрытие аккаунта | — | не запускается: нужен аккаунт AWS (шаги пересказаны в тексте) |
