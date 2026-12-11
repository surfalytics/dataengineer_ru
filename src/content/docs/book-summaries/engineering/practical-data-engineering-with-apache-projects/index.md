---
title: "Practical Data Engineering with Apache Projects — конспект книги"
head:
  - tag: title
    content: "Data engineering на Apache: Spark, Kafka, Flink | Инжиниринг Данных"
description: "Конспект книги Practical Data Engineering with Apache Projects на русском: lakehouse на Iceberg, Spark, Airflow, CDC, ClickHouse, Flink, pgvector. 10 глав."
author: "Dunith Danushka"
about: "Десять проектов для одного интернет-магазина: `lakehouse` на Iceberg, Spark, Superset, Airflow, `CDC` на Debezium и Kafka, ClickHouse, Flink, рекомендации на Spark MLlib и поиск в `pgvector`. 10 глав"
sidebar:
  order: 0
  label: "Обзор книги"
tags:
  - books
  - apache
  - spark
  - kafka
---

**Practical Data Engineering with Apache Projects: Solving Everyday Data Challenges with Spark, Iceberg, Kafka, Flink, and More** — книга Динита Данушки (Dunith Danushka), вышла в Apress в 2025 году. Это практическая книга: в каждой главе автор собирает в Docker небольшой проект на открытых инструментах Apache и других open source проектах. При этом все проекты решают задачи одного вымышленного интернет-магазина OneShop. В книге 10 глав: вводная глава и три части.

> Это подробный пересказ на русском, а не перевод. За полным текстом идите в оригинал.

📥 [Скачать конспект в EPUB](/downloads/practical-data-engineering-with-apache-projects.epub) — для телефона и электронной книги.

![Карта книги: вводная глава и три части — пакетная обработка в главах 2–5, потоки и real-time в главах 6–8, данные для AI и ML в главах 9–10](/assets/practical-data-engineering-with-apache-projects/ch00-book-map.png)

Читайте карту по колонкам слева направо. Вводная глава задаёт термины и кейс OneShop. Первая часть строит `lakehouse` и пакетный `pipeline` от сырых данных до дашборда, а вторая добавляет потоки событий, где данные приходят за секунды. В итоге третья часть готовит данные для машинного обучения и поиска по смыслу.

## О чём книга простыми словами

У OneShop есть сайт, база Postgres с пользователями, товарами и покупками, а также `data lake` на MinIO, куда пишутся просмотры страниц. Аналитического слоя у магазина нет, поэтому отделы ждут отчётов. IT хочет точных цифр продаж, маркетинг хочет понимать клиентов, а поддержка хочет разбирать отзывы. Читатель выступает в роли нового data engineer, который строит для них систему данных шаг за шагом.

Каждая глава отвечает на одну задачу бизнеса и решает её одним-двумя инструментами. Например, ежедневный отчёт о продажах требует `lakehouse`, пакетный `ETL` и дашборд. Но устаревшие остатки на сайте требуют уже `CDC`, а подозрительные входы в аккаунт требуют потоковой обработки с состоянием. Так книга показывает не отдельные технологии, а то, как они складываются в одну платформу.

Главная модель книги — жизненный цикл данных из четырёх фаз: загрузка, обработка, хранение и выдача. При этом пакетные главы проходят его раз в день по расписанию, потоковые проходят за секунды, а главы про ML используют его результат как сырьё для моделей.

## Что нужно знать заранее

- **SQL на уровне `JOIN` и `GROUP BY`.** Почти все преобразования в книге написаны на SQL: в Spark, Trino, ClickHouse и Flink. Освежить основы можно на [странице про SQL](/processing/sql/).
- **Python на уровне чтения кода.** Задания Spark, `DAG` в Airflow и API на Flask написаны на Python.
- **Docker и Docker Compose.** Каждая глава поднимает свой стенд из нескольких контейнеров. Если Docker для вас новый, начните с [практики по Docker](/practice/docker/).
- **Общее понимание `data warehouse` и потоков.** Пригодятся страницы [о `data warehouse`](/processing/dw/), [о Spark](/processing/spark/) и [о потоковой обработке](/processing/streaming/).

## Зачем читать

- Чтобы увидеть, как Iceberg, Spark, Trino, Superset и Airflow вместе дают пакетную платформу от сырых данных до дашборда.
- Чтобы понять, как `CDC` на Debezium и Kafka передаёт изменения базы в другие системы за секунды.
- Чтобы сравнить два способа real-time аналитики: хранение в ClickHouse и обработку в Flink SQL.
- Чтобы узнать, какую работу data engineer делает для ML: признаки, версии признаков и выдача рекомендаций через API.
- Чтобы попробовать поиск по смыслу в обычном Postgres с расширением `pgvector`, без отдельной векторной базы.

## Как устроена книга

Книга начинается с вводной главы. За ней идут три части, и каждая следующая опирается на данные предыдущей.

| Часть | Главы | О чём |
|---|---|---|
| Введение | 1 | Что такое data engineering, `ETL` и `ELT`, жизненный цикл данных, кейс OneShop |
| 1. Основы data engineering | 2–5 | `lakehouse` на Iceberg, загрузка слоёв `bronze` и `silver` на Spark, слой `gold` и дашборд в Superset, автоматизация в Airflow |
| 2. Потоки и real-time аналитика | 6–8 | `CDC` из Postgres через Debezium и Kafka, дашборд на ClickHouse, потоковый `ETL` и поиск аномалий на Flink |
| 3. Данные для AI и ML | 9–10 | Рекомендации на Spark MLlib, `embedding` и поиск по близости в `pgvector` |

Первая часть создаёт таблицы `silver`, и на них опираются слой `gold`, сегменты клиентов в Airflow и признаки для рекомендаций в главе 9. Вторая часть начинает с одного `CDC`-потока из Postgres, а глава 7 добавляет к нему ClickHouse. Но глава 8 работает с другим потоком: событиями входа в аккаунт.

## Главные идеи

| Идея | Глава |
|---|---|
| Операционные системы хранят текущее состояние, а аналитические показывают тренды, поэтому тяжёлую аналитику не запускают на рабочей базе | [Глава 1](/book-summaries/engineering/practical-data-engineering-with-apache-projects/01-foundational-concepts/) |
| `lakehouse` хранит данные в дешёвых файлах, а формат таблиц Iceberg добавляет к ним транзакции, схему и `snapshot` | [Глава 2](/book-summaries/engineering/practical-data-engineering-with-apache-projects/02-data-lakehouse/) |
| `medallion architecture` делит данные на слои: `bronze` хранит копию источника, `silver` — очищенные и обогащённые данные | [Глава 3](/book-summaries/engineering/practical-data-engineering-with-apache-projects/03-batch-etl-spark/) |
| Для каждой метрики дашборда заранее строят свою небольшую таблицу `gold`, и графики читают только её | [Глава 4](/book-summaries/engineering/practical-data-engineering-with-apache-projects/04-superset/) |
| `DAG` в Airflow описывает шаги кодом и сам запускает их по порядку и по расписанию | [Глава 5](/book-summaries/engineering/practical-data-engineering-with-apache-projects/05-airflow/) |
| `CDC` читает журнал базы, а не опрашивает таблицу, поэтому видит каждое изменение, включая удаления | [Глава 6](/book-summaries/engineering/practical-data-engineering-with-apache-projects/06-cdc-kafka-debezium/) |
| ClickHouse сам читает Kafka: Kafka-таблица и `materialized view` складывают события в `MergeTree`, и дашборд видит продажи через секунды | [Глава 7](/book-summaries/engineering/practical-data-engineering-with-apache-projects/07-clickhouse-dashboard/) |
| Обогащению события хватает его самого, а для поиска аномалий нужно состояние: что система помнит о пользователе | [Глава 8](/book-summaries/engineering/practical-data-engineering-with-apache-projects/08-flink-streaming-etl/) |
| Конвейер признаков и конвейер обучения работают отдельно, а связывает их версия признаков | [Глава 9](/book-summaries/engineering/practical-data-engineering-with-apache-projects/09-spark-mllib-recommendations/) |
| Для поиска по смыслу хватит Postgres: `embedding` лежит в колонке `vector`, а близкие тексты ищет оператор `<=>` | [Глава 10](/book-summaries/engineering/practical-data-engineering-with-apache-projects/10-pgvector-search/) |

## Как читать

- **Новичок.** Читайте по порядку. Глава 1 даёт язык, а главы 2–5 показывают полный пакетный `pipeline`, на котором держится остальная книга.
- **Analytics engineer.** Начните с глав 3 и 4: там слои `medallion architecture` и таблицы `gold` для дашборда. Затем прочитайте главу 5, чтобы автоматизировать расчёт.
- **Data engineer.** Если пакетную часть вы знаете, идите сразу ко второй части: главы 6–8 разбирают `CDC`, ClickHouse и Flink. Главы 9 и 10 покажут, что ML-команда ждёт от данных.
- **Руководитель.** Прочитайте главу 1 и вводные разделы каждой главы. Каждая глава начинается с задачи бизнеса OneShop и показывает, какой инструмент её решает.

## Как работать с практикой

В книге каждый проект запускается в Docker Compose. Мы переписали примеры на своих данных и проверили их в одном общем стенде: Postgres с `pgvector`, Kafka, Debezium, ClickHouse и образ Spark с Iceberg. Как его поднять, описано в README в папке `scripts/practical-de-apache-code/` репозитория сайта. Многие главы также дают короткую практику в DuckDB: её можно пройти прямо в браузере на [shell.duckdb.org](https://shell.duckdb.org).

Наш стенд упрощает книгу. Например, таблицы Iceberg лежат не в MinIO с `REST catalog`, а в локальной папке, а Trino, Superset, OpenSearch, Flink и Streamlit в стенде нет. Их код на страницах глав показан с пометкой «не запускается», и там же описаны остальные различия.

## Разбор по главам

| Глава | О чём |
|---|---|
| [1. Основы data engineering](/book-summaries/engineering/practical-data-engineering-with-apache-projects/01-foundational-concepts/) | Что делает data engineer, чем `ETL` отличается от `ELT` и из каких фаз состоит жизненный цикл данных |
| [2. Строим lakehouse](/book-summaries/engineering/practical-data-engineering-with-apache-projects/02-data-lakehouse/) | Как Iceberg превращает файлы в объектном хранилище в таблицы с транзакциями и как поднять `lakehouse` на Spark и MinIO |
| [3. Пакетный ETL на Spark](/book-summaries/engineering/practical-data-engineering-with-apache-projects/03-batch-etl-spark/) | Как загрузить данные из Postgres и JSON в слой `bronze` и очистить их в слое `silver` |
| [4. Визуализация в Superset](/book-summaries/engineering/practical-data-engineering-with-apache-projects/04-superset/) | Как построить таблицы `gold` в Trino и собрать по ним дашборд из пяти `KPI` |
| [5. Оркестрация в Airflow](/book-summaries/engineering/practical-data-engineering-with-apache-projects/05-airflow/) | Как устроен Airflow и как каждый день автоматически считать сегменты клиентов для маркетинга |
| [6. CDC на Kafka и Debezium](/book-summaries/engineering/practical-data-engineering-with-apache-projects/06-cdc-kafka-debezium/) | Как передать изменения таблицы Postgres через Kafka в OpenSearch за секунды |
| [7. Дашборд реального времени на ClickHouse](/book-summaries/engineering/practical-data-engineering-with-apache-projects/07-clickhouse-dashboard/) | Как ClickHouse читает события из Kafka и как дашборд на Streamlit показывает флеш-распродажу почти без задержки |
| [8. Потоковый ETL и аномалии на Flink](/book-summaries/engineering/practical-data-engineering-with-apache-projects/08-flink-streaming-etl/) | Как обогатить поток входов в Flink SQL и найти вход из новой страны с помощью состояния |
| [9. Рекомендации на Spark MLlib](/book-summaries/engineering/practical-data-engineering-with-apache-projects/09-spark-mllib-recommendations/) | Как превратить просмотры и покупки в признаки, обучить `ALS` и отдать рекомендации через API |
| [10. Векторный поиск в pgvector](/book-summaries/engineering/practical-data-engineering-with-apache-projects/10-pgvector-search/) | Как искать отзывы по смыслу в Postgres и как поддерживать `embedding` в актуальном виде |
