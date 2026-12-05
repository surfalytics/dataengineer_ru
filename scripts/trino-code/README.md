# Код конспекта

## Статус примеров

| Глава | Пример | Файл | Статус |
|---|---|---|---|
| 1 | SHOW CATALOGS, tpch | ch01_catalogs.sql | ok |
| 1 | federated query tpch + memory | ch01_federated.sql | ok |
| 1 | CTAS по годам | ch01_etl.sql | ok |
| 1 | Python-клиент | ch01_client.py | ok (same x6) |
| 1 | Практика: шаг 3, задания 1-3 | ch01_practice1.sql, ch01_task1-3.sql | ok |
| 2 | проверка сервера, tpch | ch02_check.sql | ok |
| 2 | полные имена, USE | ch02_names.sql | ok |
| 2 | Практика: задания 1-3 | ch02_task1-3.sql | ok |
| 3 | SHOW CATALOGS, SHOW SCHEMAS, SHOW TABLES, DESCRIBE | ch03_explore.sql | ok |
| 3 | USE и ошибка таблицы | ch03_use.sql | ok |
| 3 | SELECT, LIKE, JOIN, `\|\|`, avg | ch03_select.sql | ok |
| 3 | CLI: форматы вывода (--execute) | ch03_cli.sh | ok |
| 3 | Python-клиент, source | ch03_client.py | ok (same x6) |
| 3 | Практика: шаг 1, задания 1-3 | ch03_practice1.sql, ch03_task1-3.sql | ok |
| 4 | system.runtime.nodes, каталоги | ch04_nodes.sql, ch04_nodes2.sql | ok |
| 4 | Пример 4-1 (запрос для плана) | ch04_example41.sql | ok |
| 4 | Декорреляция и пример 4-7 | ch04_decorrelate.sql | ok |
| 4 | Планы: стадии, TopN, порядок join, broadcast и partitioned | ch04_plan.py | ok (same x6) |
| 4 | SHOW STATS, оценка фильтра | ch04_stats.sql | ok |
| 4 | Практика: шаг 1, задания 1-3 | ch04_practice1.sql, ch04_task1-3.sql | ok |
| 4 | ANALYZE и Hive-свойства | — | не запускается: нужен Hive connector, блоки помечены на странице |
| 5 | system.runtime.nodes | ch05_nodes.sql | ok |
| 5 | роли узлов | ch05_roles.sql | ok |
| 5 | Задание 1 | ch05_task1.sql | ok |
| 5 | Задание 2 | ch05_task2.sql | ok |
| 6 | SHOW CATALOGS | ch06_catalogs.sql | ok |
| 6 | схемы и размеры tpch, tpcds | ch06_tpch_schemas.sql, ch06_tpch_counts.sql, ch06_tpcds.sql | ok |
| 6 | pushdown через EXPLAIN | ch06_pushdown.sql, ch06_task3.sql | ok |
| 6 | JMX connector | ch06_jmx.sql | ok |
| 6 | Практика: copy в memory, проверка, задания | ch06_copy.sql, ch06_task2.sql, ch06_federated3.sql, ch06_task1.sql | ok |
| 6 | PostgreSQL, Hive, black hole, MinIO | блоки в тексте | не запускается: нужны внешние системы |
| 7 | federated query tpch + memory | ch07_federated.sql | ok |
| 7 | EXPLAIN, pushdown в tpch | ch07_explain.sql | ok |
| 7 | CTAS + INSERT SELECT | ch07_etl.sql | ok |
| 7 | Инкрементальная загрузка, watermark | ch07_incremental.py | ok (same x6) |
| 7 | Практика: шаги 1-2, задания 1-3 | ch07_step1-2.sql, ch07_task1-3.sql | ok |
| 7 | Accumulo, Phoenix, Cassandra, Kafka, Elasticsearch, SQL к S3 + PostgreSQL | блоки на странице | не запускается: нет этих систем (помечено в блоке) |
| 8 | SHOW, DESCRIBE, SHOW STATS | ch08_show1.sql | ok |
| 8 | EXPLAIN, VALIDATE | ch08_explain.sql, ch08_validate.sql | ok |
| 8 | system и catalog | ch08_system1.sql, ch08_catalogs.sql | ok |
| 8 | schema, information_schema | ch08_schemas.sql, ch08_infoschema.sql | ok |
| 8 | Таблицы, CTAS, ALTER, TRUNCATE | ch08_tables1-3.sql | ok |
| 8 | View | ch08_views.sql | ok |
| 8 | Сессия | ch08_session.sql | ok |
| 8 | Типы, время, CAST | ch08_chars.sql, ch08_collections.sql, ch08_time.sql, ch08_cast.sql | ok |
| 8 | SELECT, GROUP BY, JOIN, множества | ch08_select1.sql, ch08_groupby.sql, ch08_orderlimit.sql, ch08_join.sql, ch08_setops.sql | ok |
| 8 | ROLLUP, CUBE, WITH, подзапросы | ch08_rollup.sql, ch08_cube.sql, ch08_with.sql, ch08_subq.sql | ok |
| 8 | Практика | ch08_practice1.sql, ch08_task1-3.sql | ok |
| 9 | Логика NULL | ch09_logic.sql | ok |
| 9 | Математика, строки, map, Unicode, regex | ch09_math.sql, ch09_strings.sql, ch09_maps.sql, ch09_unicode.sql, ch09_regex.sql | ok |
| 9 | Фильтры BETWEEN, NULL | ch09_filter.sql, ch09_null.sql | ok |
| 9 | UNNEST | ch09_unnest1.sql, ch09_unnest2.sql | ok |
| 9 | JSON, даты, width_bucket | ch09_json.sql, ch09_dates1.sql, ch09_dates2.sql, ch09_hist.sql | ok |
| 9 | Агрегаты, map-агрегаты, approx, HLL | ch09_agg.sql, ch09_mapagg1-3.sql, ch09_approx.sql, ch09_hll.sql | ok (map_union даёт произвольное значение, на странице только число ключей) |
| 9 | Окна, lambda, гео, prepared | ch09_window1-2.sql, ch09_lambda.sql, ch09_geo.sql, ch09_prepared.sql | ok |
| 9 | Практика | ch09_practice1_setup.sql, ch09_practice2_check.sql, ch09_task1-3.sql | ok |
| 10 | Python-клиент: любое имя пользователя без аутентификации | ch10_users.py | ok |
| 10 | Представление без чувствительных столбцов | ch10_views.sql | ok |
| 10 | file-based system access control в отдельном контейнере (порт 8087) | ch10_access_control.sh, ch10_rules.json | ok |
| 10 | Практика: шаг 1, задания 1-3 | ch10_practice1.sql, ch10_task1-3.sql | ok |
| 10 | Конфиги (LDAP, TLS, Kerberos, keytool) | на странице | не запускаются: нужны LDAP, KDC, сертификаты |
| 11 | Запрос в стиле Athena на tpch | ch11_athena_style.sql | ok |
| 11 | Шаг пайплайна через Python-клиент | ch11_pipeline.py | ok (same x6) |
| 11 | HTTP-протокол без библиотек | ch11_rest.py | ok (same x6) |
| 11 | Практика: шаг 1, проверка, задания 1-3 | ch11_practice1.sql, ch11_check.sql, ch11_task1.sql, ch11_task2.py, ch11_task3.sql | ok (task2 same x6) |
| 11 | Конфиги (Superset URI, кэш Hive, Athena JSON/CLI) | — | не запускаются: нужны Superset, AWS, объектное хранилище |
| 12 | SHOW STATS FOR tpch.tiny.orders | ch12_stats.sql | ok |
| 12 | EXPLAIN: partial и final aggregation | ch12_explain_agg.sql | ok |
| 12 | Session properties join_reordering, push_aggregation | ch12_session.sql | ok |
| 12 | Resource groups (конфиг, не запускается как SQL; проверен на Trino 484) | ch12_resource-groups.json | ok (загружен в Trino 484) |
| 12 | Python-клиент: source, query ID, лимит памяти | ch12_client.py | ok (same x6) |
| 12 | Практика: шаг 1, задания 1-3 | ch12_practice1.sql, ch12_task1-3.sql | ok |
| 13 | Практика: таблица memory.ch13.deployments, проверка | ch13_setup.sql, ch13_check.sql | ok |
| 13 | Задания 1-3 | ch13_task1-3.sql | ok |
