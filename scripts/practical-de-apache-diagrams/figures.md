# Figures

| Глава | Figure | Идея | Наш файл | Статус |
|---|---|---|---|---|
| 1 | Figure 1-1 | Жизненный цикл data engineering: ingestion, processing, storage, serving | ch01-lifecycle.png | redrawn |
| 1 | Figure 1-2 | Обработанные данные и их потребители | ch01-consumers.png | redrawn |
| 1 | Figure 1-3 | Текущая архитектура OneShop: Postgres, сайт, data lake | ch01-oneshop.png | redrawn |
| 1 | — (в книге только текст) | ETL и ELT | ch01-etl-elt.png | own |
| 2 | — (в книге нет рисунка) | Две системы и ETL против одного lakehouse | ch02-lakehouse-vs-two-systems.png | own |
| 2 | — | Слои формата таблиц: каталог, метаданные, snapshot, файлы | ch02-table-format-layers.png | own |
| 2 | Figure 2-1 | Архитектура стенда: Spark, MinIO, REST catalog | ch02-lab-architecture.png | redrawn |
| 2 | Figure 2-5, 2-6 | Файл метаданных и папки partition; hidden partitioning | ch02-hidden-partitioning.png | redrawn |
| 2 | Figure 2-2, 2-3, 2-4, 2-7 | Скриншоты MinIO, Jupyter и результата запроса | — | skipped: не концепция |
| 3 | (нет) | Три слоя medallion architecture | ch03-medallion.png | redrawn (наша схема, в книге только текст) |
| 3 | (нет) | Три задания Spark: загрузка и преобразование | ch03-etl-jobs.png | redrawn (наша схема) |
| 3 | (нет) | Как строятся обогащённые таблицы silver | ch03-silver-enrich.png | redrawn (наша схема) |
| 3 | (нет) | overwrite и overwritePartitions | ch03-overwrite-partitions.png | redrawn (наша схема) |
| 3 | Figure 3-1 | Бакет pageviews в консоли MinIO | — | skipped: скриншот |
| 3 | Figure 3-2 | Ноутбук с DDL в Jupyter Lab | — | skipped: скриншот |
| 3 | Figure 3-3 | Запуск ноутбука | — | skipped: скриншот |
| 3 | Figure 3-4 | SQL в ячейках ноутбука | — | skipped: скриншот |
| 4 | (нет) | silver -> Trino (CTAS) -> gold -> Superset -> дашборд | ch04-silver-to-dashboard.png | redrawn (наша схема) |
| 4 | (нет) | Стенд: Superset, superset-db, Trino, REST catalog, MinIO | ch04-stack.png | redrawn (наша схема) |
| 4 | (нет) | Соединение просмотров и покупок для конверсии | ch04-conversion-join.png | redrawn (наша схема) |
| 4 | (нет) | Шаги в Superset от запроса до дашборда | ch04-dashboard-steps.png | redrawn (наша схема) |
| 4 | Figure 4-1 | Подключение Superset к Trino | — | skipped: скриншот |
| 4 | Figure 4-2 | SQL Lab | — | skipped: скриншот |
| 4 | Figure 4-3 | Столбчатая диаграмма продаж по часам | — | skipped: скриншот |
| 4 | Figure 4-4 | Круговая диаграмма просмотров по каналам | — | skipped: скриншот |
| 4 | Figure 4-5 | Дашборд из двух графиков | — | skipped: скриншот |
| 4 | Figure 4-6 | Итоговый дашборд | — | skipped: скриншот |
| 5 | — (в книге схем нет) | Весь DAG OneShop: silver, четыре task, gold, bucket, письмо | ch05-segments-dag.png | own |
| 5 | — | Компоненты Airflow: scheduler, executor, workers, webserver, база метаданных | ch05-airflow-architecture.png | own |
| 5 | — | DAG, operator, task, sensor, XCom | ch05-dag-concepts.png | own |
| 5 | — | Упавший task останавливает следующие | ch05-failure-stops.png | own |
| 5 | 5-1 | Скриншот: Airflow находит DAG в папке dags | — | skipped: скриншот |
| 5 | 5-2 | Скриншот: форма connection | — | skipped: скриншот, поля есть в таблице |
| 5 | 5-3 | Скриншот: запуск DAG | — | skipped: скриншот |
| 5 | 5-4 | Скриншот: письмо в MailHog | — | skipped: скриншот |
| 6 | — (в книге нет рисунков) | Весь pipeline: Postgres, Debezium, Kafka, OpenSearch | ch06-cdc-pipeline.png | own |
| 6 | — | Опрос таблицы против CDC | ch06-polling-vs-cdc.png | own |
| 6 | — | Начальный snapshot, потом streaming | ch06-snapshot-streaming.png | own |
| 6 | — | Конверт события и SMT unwrap / extractKey | ch06-envelope-smt.png | own |
| 6 | Redpanda Console, OpenSearch JSON | Скриншоты и ответы API | — | skipped: не концепция |
| 7 | — (в книге нет рисунка) | Весь pipeline: Postgres, Debezium, Kafka, ClickHouse, Streamlit | ch07-flash-sale-pipeline.png | own |
| 7 | `{ a visual goes here }` | Четыре слоя real-time системы и инструменты главы | ch07-realtime-layers.png | own |
| 7 | — | Kafka-таблица, materialized view и MergeTree | ch07-kafka-engine-mv.png | own |
| 7 | — | Update даёт вторую строку; ReplacingMergeTree и FINAL | ch07-update-duplicates.png | own |
| 7 | Figure 7-1 | Скриншот дашборда Streamlit | — | skipped: скриншот, не концепция |
| 8 | — (в книге нет схем) | Весь pipeline: приложения, Kafka, две задачи Flink, оповещение | ch08-login-pipeline.png | own |
| 8 | — | Обработка без состояния и с состоянием, checkpoint | ch08-stateless-stateful.png | own |
| 8 | — | Кластер из docker-compose: client, JobManager, TaskManager, Kafka | ch08-flink-cluster.png | own |
| 8 | — | Правило «новая страна за 7 дней» | ch08-new-country-rule.png | own |
| 8 | Figure 8-1 | Скриншот Flink SQL client с белкой | — | skipped: скриншот, не концепция |
| 9 | (в книге рисунков нет) | Путь данных: silver, признаки, gold, ALS, Postgres, Flask, frontend | ch09-pipeline.png | redrawn (наша схема) |
| 9 | (в книге рисунков нет) | Шаги конвейера признаков: подсчёт, join, score, индексы, gold | ch09-features.png | redrawn (наша схема) |
| 9 | (в книге рисунков нет) | Два отдельных конвейера и версия признаков между ними | ch09-two-pipelines.png | redrawn (наша схема) |
| 10 | — | Поток целиком: отзывы, модель, `vector(384)`, запрос, `<=>`, N ближайших | ch10-search-pipeline.png | own |
| 10 | — | Пространство embeddings: близкие по смыслу тексты лежат рядом | ch10-embedding-space.png | own |
| 10 | — | Поиск по ключевым словам против поиска по близости | ch10-keyword-vs-vector.png | own |
| 10 | — | Четыре способа автоматизировать расчёт embeddings (итог главы) | ch10-embedding-automation.png | own |
| 10 | Figure 10-1, 10-2 | Скриншоты интерфейса Streamlit | — | skipped: не концепция, Streamlit не запускается в нашем стенде |
| 0 | — | Карта книги: введение и три части, 10 глав | ch00-book-map.png | own |
