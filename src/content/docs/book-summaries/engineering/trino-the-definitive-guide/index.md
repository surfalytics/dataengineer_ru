---
title: "Trino: The Definitive Guide — конспект книги"
head:
  - tag: title
    content: "Trino: The Definitive Guide — конспект на русском | Инжиниринг Данных"
description: "Подробный конспект книги Trino: The Definitive Guide на русском: архитектура, установка, connector, federated query, SQL, безопасность, продакшен. 13 глав."
author: "Matt Fuller, Manfred Moser, Martin Traverso"
about: "Распределённый SQL-движок Trino: архитектура, установка, `connector` к PostgreSQL, Hive, Iceberg, Kafka, federated query, SQL, безопасность и работа в продакшене. 13 глав"
sidebar:
  order: 0
  label: "Обзор книги"
tags:
  - books
  - trino
  - sql
---

**Trino: The Definitive Guide, 2-е издание** — книга Matt Fuller, Manfred Moser и Martin Traverso (O'Reilly, 2022). Мартин Траверсо — один из создателей Presto и Trino. Книга объясняет, как устроен распределённый SQL-движок Trino, как его поставить и подключить к источникам, какой SQL он понимает и как держать `cluster` в продакшене. В книге 13 глав в трёх частях.

> Это подробный пересказ на русском, а не перевод. За полным текстом идите в оригинал.

📥 [Скачать конспект в EPUB](/downloads/trino-the-definitive-guide.epub) — для телефона и электронной книги.

![Карта книги: 13 глав в трёх частях — начало работы, Trino подробно и Trino на практике](/assets/trino-the-definitive-guide/ch00-book-map.png)

Читайте карту по колонкам слева направо. Первая часть помогает запустить Trino и отправить первые запросы, то есть даёт основу для практики. Вторая объясняет, как он устроен внутри, как подключать источники и какой SQL он понимает. Третья часть рассказывает о безопасности, интеграциях и работе большого `cluster` в продакшене.

## О чём книга простыми словами

В компании данные почти всегда лежат в разных местах. Заказы хранятся в PostgreSQL, клики пишутся файлами в объектное хранилище, события идут через Kafka. Но аналитику нужен один отчёт по всем этим данным, а обычный путь к нему долгий: сначала скопировать всё в одну базу через `ETL`, потом считать. При этом каждая новая копия стоит денег и быстро устаревает.

Trino решает эту проблему по-другому. Это `query engine`, то есть движок запросов, который сам данные не хранит. Он читает их там, где они лежат, через `connector` к каждому источнику. Поэтому один SQL-запрос может соединить таблицу из PostgreSQL с файлами в S3, и такой запрос называют `federated query`. Авторы называют этот подход `SQL-on-Anything`.

Главная модель книги — разделение хранения и вычислений. Иначе говоря, источники отвечают за хранение, а Trino отвечает за вычисления. `Coordinator` разбирает SQL, строит план и раздаёт работу, а `worker` параллельно читают данные и считают. Чтобы запрос шёл быстро, нужны хороший план, статистика таблиц и `predicate pushdown`, когда фильтр выполняет сам источник.

## Что нужно знать заранее

- **SQL на уровне `JOIN` и `GROUP BY`.** Если SQL пока даётся с трудом, начните с [практики по SQL](/practice/sql/) и [обзора SQL](/processing/sql/).
- **Что такое `data lake` и `lakehouse`.** Многие главы работают с файлами в объектном хранилище и с таблицами Iceberg. Основу даёт [конспект Apache Iceberg: The Definitive Guide](/book-summaries/engineering/apache-iceberg-the-definitive-guide/).
- **Распределённые вычисления в общих чертах.** Полезно сравнить Trino со Spark: прочитайте [обзор Spark](/processing/spark/) или [конспект Learning Spark](/book-summaries/engineering/learning-spark/).
- **Docker и командная строка.** Практика в каждой главе идёт в Trino в Docker. Основы есть в [практике по Docker](/practice/docker/) и [практике по командной строке](/practice/cli/).

## Зачем читать

- Чтобы понять, чем `query engine` отличается от базы данных и когда Trino лучше, чем копировать данные в одно место.
- Чтобы увидеть путь запроса внутри `cluster`: план, `stage`, `task`, `split` и `cost-based optimizer`.
- Чтобы научиться подключать PostgreSQL, `Hive connector`, Iceberg, Kafka и Cassandra и соединять их в одном запросе.
- Чтобы узнать полезные функции Trino: окна, `UNNEST`, `lambda`, приближённые агрегаты вроде `approx_distinct`.
- Чтобы защитить `cluster`: проверка пользователей, права, `TLS` и Kerberos.
- Чтобы настроить память, параллелизм и `resource group` для `cluster` с сотнями пользователей.

## Как устроена книга

Книга идёт от первого запуска к устройству движка, а потом к работе в продакшене.

| Часть | Главы | О чём |
|---|---|---|
| I. Начало работы с Trino | 1–3 | Что такое Trino и зачем он нужен, установка в Docker и из архива, клиенты: CLI, `JDBC`, `Web UI` |
| II. Trino подробно | 4–9 | Архитектура и оптимизатор, развёртывание `cluster`, `connector` к базам, `data lake` и NoSQL, SQL и встроенные функции |
| III. Trino на практике | 10–13 | Безопасность, интеграция с BI и оркестраторами, настройка и мониторинг, опыт компаний |

Первую часть стоит прочитать всем: после неё у вас будет работающий Trino для практики. Вторая часть опирается на архитектуру из главы 4, поэтому её лучше читать по порядку. Главы третьей части почти независимы, так что их можно читать по мере нужды.

## Главные идеи

| Идея | Глава |
|---|---|
| Trino не хранит данные, а читает их на месте, поэтому один SQL охватывает все источники | [1. Введение в Trino](/book-summaries/engineering/trino-the-definitive-guide/01-introducing-trino/) |
| Источник данных в Trino — это `catalog`: файл настроек с именем и `connector` | [2. Установка и настройка Trino](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/) |
| Все клиенты, от CLI до BI, отправляют один и тот же SQL, а `Web UI` показывает, что с ним происходит | [3. Работа с Trino](/book-summaries/engineering/trino-the-definitive-guide/03-using-trino/) |
| Скорость запроса зависит от плана, а для хорошего плана нужны правила оптимизации и статистика таблиц | [4. Архитектура Trino](/book-summaries/engineering/trino-the-definitive-guide/04-architecture/) |
| Узлы Trino берут крупными и немногими, а `cluster` задают несколько небольших файлов конфигурации | [5. Развёртывание в продакшене](/book-summaries/engineering/trino-the-definitive-guide/05-production-deployment/) |
| `Connector` переводит источник в таблицы, а `predicate pushdown` отдаёт фильтр самой базе | [6. Подключение источников через connector](/book-summaries/engineering/trino-the-definitive-guide/06-connectors/) |
| Даже key-value хранилище, поток или документы можно показать как таблицы и соединить в одном запросе | [7. Сложные connector и query federation](/book-summaries/engineering/trino-the-definitive-guide/07-advanced-connector-examples/) |
| Trino понимает стандартный SQL, но что можно сделать с таблицей, решает `connector` | [8. SQL в Trino](/book-summaries/engineering/trino-the-definitive-guide/08-using-sql/) |
| Большую часть работы делают встроенные функции, и учить их наизусть не нужно | [9. Продвинутый SQL](/book-summaries/engineering/trino-the-definitive-guide/09-advanced-sql/) |
| По умолчанию Trino пускает всех, поэтому защиту собирают из нескольких слоёв | [10. Безопасность](/book-summaries/engineering/trino-the-definitive-guide/10-security/) |
| Trino редко работает один: вокруг него BI, оркестраторы и облачные сервисы | [11. Интеграция Trino с другими инструментами](/book-summaries/engineering/trino-the-definitive-guide/11-integrations/) |
| Чтобы `cluster` работал днём и ночью, нужно видеть нагрузку и делить её на `resource group` | [12. Trino в продакшене](/book-summaries/engineering/trino-the-definitive-guide/12-trino-in-production/) |
| У крупных компаний в `cluster` больше десяти тысяч узлов, но все начинали с маленького | [13. Примеры из практики](/book-summaries/engineering/trino-the-definitive-guide/13-real-world-examples/) |

## Как читать

- **Новичок.** Читайте главы 1–3 и делайте практику в каждой: так вы поймёте идею и получите рабочий Trino. Потом прочитайте главу 8, где разобран SQL.
- **Analytics engineer.** После главы 1 переходите к главам 8 и 9 о SQL и функциях. Глава 11 покажет, как Trino работает с BI-инструментами и `dbt`.
- **Data engineer.** Главы 4, 6 и 7 объясняют движок, `connector` и `federated query`. Главы 5 и 12 нужны, если вы сами держите `cluster`.
- **Руководитель.** Прочитайте главу 1 о сценариях, главу 10 о безопасности и главу 13 о том, как Trino работает у других компаний.

## Как работать с практикой

В конце каждой главы есть «Практика в Trino» с короткими заданиями. Для неё нужен только Docker: образ `trinodb/trino` уже содержит тестовые `catalog` `tpch` и `tpcds` и `catalog` `memory` для своих таблиц. Код проверен на Trino 484, но книга писалась под более старые версии. Поэтому там, где поведение изменилось, в главах есть пояснение. Все примеры лежат в папке `scripts/trino-code/` в репозитории сайта, а скрипт `trino-up` поднимает нужный контейнер.

## Разбор по главам

| Глава | На какой вопрос отвечает |
|---|---|
| [1. Введение в Trino](/book-summaries/engineering/trino-the-definitive-guide/01-introducing-trino/) | Какую проблему решает Trino, для каких задач он подходит и откуда он взялся |
| [2. Установка и настройка Trino](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/) | Как запустить Trino в Docker или из архива и добавить первый `catalog` |
| [3. Работа с Trino](/book-summaries/engineering/trino-the-definitive-guide/03-using-trino/) | Какими клиентами подключаться к Trino и как отправить первые запросы |
| [4. Архитектура Trino](/book-summaries/engineering/trino-the-definitive-guide/04-architecture/) | Как `cluster` превращает SQL в план и выполняет его на многих узлах |
| [5. Развёртывание в продакшене](/book-summaries/engineering/trino-the-definitive-guide/05-production-deployment/) | Как настроить и запустить `cluster` из `coordinator` и `worker` и какого он должен быть размера |
| [6. Подключение источников через connector](/book-summaries/engineering/trino-the-definitive-guide/06-connectors/) | Как подключить PostgreSQL, `Hive connector`, Iceberg и другие источники |
| [7. Сложные connector и query federation](/book-summaries/engineering/trino-the-definitive-guide/07-advanced-connector-examples/) | Как работать с Accumulo, Cassandra, Kafka и Elasticsearch и соединять их в одном запросе |
| [8. SQL в Trino](/book-summaries/engineering/trino-the-definitive-guide/08-using-sql/) | Какие команды, типы данных и формы `SELECT` поддерживает Trino |
| [9. Продвинутый SQL](/book-summaries/engineering/trino-the-definitive-guide/09-advanced-sql/) | Какие функции есть для строк, дат, массивов, окон и приближённых расчётов |
| [10. Безопасность](/book-summaries/engineering/trino-the-definitive-guide/10-security/) | Как проверять пользователей, раздавать права и шифровать соединения |
| [11. Интеграция Trino с другими инструментами](/book-summaries/engineering/trino-the-definitive-guide/11-integrations/) | Как Trino работает с Superset, Airflow, Amazon Athena и своими программами |
| [12. Trino в продакшене](/book-summaries/engineering/trino-the-definitive-guide/12-trino-in-production/) | Как следить за `cluster` и настраивать запросы, память и `resource group` |
| [13. Примеры из практики](/book-summaries/engineering/trino-the-definitive-guide/13-real-world-examples/) | Где запускают Trino, какого размера бывают `cluster` и с чего начать |
