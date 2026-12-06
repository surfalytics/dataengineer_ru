---
title: "Practical Data Engineering with Apache Projects, глава 1: Основы data engineering"
head:
  - tag: title
    content: "Что такое data engineering: жизненный цикл | Инжиниринг Данных"
description: "Конспект главы 1 Practical Data Engineering with Apache Projects на русском. Data engineering, ETL и ELT, жизненный цикл данных, Apache, кейс OneShop."
sidebar:
  order: 1
  label: "1. Основы data engineering"
tags:
  - books
  - data-engineering
  - etl
  - apache
---

**Главная мысль:** data engineering — это построение систем, которые берут сырые данные из разных источников, превращают их в полезную информацию и открывают к ней доступ. Книга ведёт читателя через один кейс, интернет-магазин OneShop, и через открытые проекты Apache.

## О чём глава

Это вводная глава: автор задаёт язык и рамку для остальных девяти. Общая картина книги — на [странице обзора](/book-summaries/engineering/practical-data-engineering-with-apache-projects/). Темы главы: операционные и аналитические системы, `ETL` и `ELT`, роль data engineer, четыре фазы жизненного цикла, Apache Software Foundation, кейс OneShop.

![Жизненный цикл data engineering: загрузка, обработка, хранение и выдача данных](/assets/practical-data-engineering-with-apache-projects/ch01-lifecycle.png)

Под каждой фазой указано, о чём инженер заботится на ней.

## Что такое data engineering

Определение автора: data engineering — это построение систем, которые собирают сырые данные, преобразуют их в осмысленную информацию и делают доступными для других.

### Операционные и аналитические системы

Компании создают операционные данные в ходе работы: продажи, карточки клиентов в `CRM`, остатки на складе, записи `HR`. Операционные системы рассчитаны на много пользователей и частые обновления, хранят текущее состояние и быстро, надёжно записывают отдельные транзакции. Но для сложного анализа они не годятся. Для этого есть аналитические системы: они берут эти данные и готовят их для отчётов, чтобы показать тренды во времени.

Трудность в том, чтобы вынуть данные из бизнес-систем и перенести их в аналитические. Каждое приложение хранит их в своём формате, поэтому появляются `data silo`: данные, которыми владеет и управляет один отдел, причём отделы часто находятся в разных странах. Data engineer строит `pipeline`, которые связывают такие `data silo`, и способов здесь два.

![ETL и ELT: два порядка шагов при переносе данных в аналитическую систему](/assets/practical-data-engineering-with-apache-projects/ch01-etl-elt.png)

- `ETL` (Extract, Transform, Load) преобразует данные до загрузки. Это традиционный способ, он подходит, когда данные нужно сильно чистить.
- `ELT` (Extract, Load, Transform) сначала загружает, а преобразует уже в целевой системе. Это современный способ: он использует вычислительную мощность аналитической системы и хорошо подходит для облачных хранилищ.

Книга в основном разбирает `ETL` и отмечает места, где лучше `ELT`.

## Роль data engineer

Data engineer проектирует, строит и поддерживает инфраструктуру для сбора, хранения, обработки и анализа больших данных. Он стоит между операционными и аналитическими системами. Его задачи: надёжные `pipeline`, архитектура и модели данных, качество и согласованность, настройка запросов, безопасность и `governance`, поддержка инфраструктуры. При этом он работает рядом с data scientists и аналитиками.

Главные инструменты: SQL (команды `SELECT`, `INSERT`, `UPDATE`, `DELETE`) и Python. Он особенно ценен тем, что на нём работают ноутбуки и машинное обучение.

## Жизненный цикл data engineering

Цикл показывает путь данных от источника до потребителя. Он нужен, чтобы на всём этом пути данные оставались точными и надёжными.

### Загрузка данных (`ingestion`)

Фаза собирает данные из операционных систем. `Batch` работает по расписанию, `stream` — в реальном времени, гибрид совмещает оба. На этой фазе инженер проверяет качество, учитывает `schema evolution`, не перегружает источники и ограничивает скорость. Для плавного потока данных служит `back pressure`: приём замедляется, когда получатель не успевает.

### Обработка данных

Сырые данные чистят, стандартизируют, обогащают контекстом, агрегируют и готовят из них `feature` для машинного обучения. Стратегия зависит от задачи: `ETL`, `ELT`, потоковая обработка или гибрид.

### Хранение

Цели фазы: дешёвое хранение и быстрый доступ. Данные кладут в столбцовые форматы (`columnar storage`): Parquet, Avro, ORC. Хранилище можно держать у себя или в облаке, и облако даёт масштабирование, надёжность и защиту. Тип хранилища выбирают по данным: `data warehouse` для структурированных данных, `data lake` для сырых, `lakehouse` для обоих. Кроме того, инженер продумывает партиционирование и сжатие, чтобы данные занимали меньше места и быстро читались.

### Выдача данных (`serving`)

Последняя фаза отдаёт данные потребителям, у которых разные ожидания.

![Потребители обработанных данных и способы доступа к ним](/assets/practical-data-engineering-with-apache-projects/ch01-consumers.png)

Аналитическая система отдаёт данные пяти группам потребителей, и у каждой свой способ доступа. Data scientists работают через SQL и ноутбуки. BI-команды берут заранее агрегированные представления и `OLAP` cubes, а приложения вызывают REST и GraphQL. Руководители бизнеса получают отчёты в PDF и Excel, партнёры используют SFTP и API с лимитами. При этом везде нужны защита, мониторинг и `SLA`.

## Apache Software Foundation

ASF основана в 1999 году вокруг веб-сервера Apache HTTP Server, потом пришла в большие данные и облака. Сегодня в ASF живут и развиваются многие ключевые инструменты data engineering. Её принцип «The Apache Way» — вклад принимают по навыкам, а не по должности, а ПО остаётся бесплатным.

Spark стал единым движком аналитики, Kafka — стандартом потоков событий, Iceberg — ключевым форматом больших аналитических таблиц. Книга называет также NiFi для загрузки (в следующих главах его нет), Flink для потоковой обработки, Airflow для оркестрации и Superset для визуализации.

## OneShop: кейс книги

OneShop — интернет-магазин: больше 1000 товаров, больше 1000 просмотров страниц в минуту и около 50 заказов в часы пик. Руководство хочет использовать аналитику и ИИ для роста выручки.

![Текущая архитектура OneShop: сайт, Postgres и data lake на MinIO](/assets/practical-data-engineering-with-apache-projects/ch01-oneshop.png)

Сейчас работают три системы: PostgreSQL с таблицами `users`, `items` и `purchases`, сайт с данными о кликах и просмотрах, а также data lake на MinIO, куда пока попадают только события просмотров. Три отдела хотят от данных разного: IT — точной и своевременной аналитики, Marketing — понимания поведения клиентов, Customer Support — анализа тональности отзывов. Читатель выступает в роли нового data engineer и строит десять `pipeline`.

## План книги

В части 1 книга строит основу. В [главе 2](/book-summaries/engineering/practical-data-engineering-with-apache-projects/02-data-lakehouse/) поднимается `lakehouse` на Iceberg, в [главе 3](/book-summaries/engineering/practical-data-engineering-with-apache-projects/03-batch-etl-spark/) слои `bronze` и `silver` грузятся на Spark. Затем [глава 4](/book-summaries/engineering/practical-data-engineering-with-apache-projects/04-superset/) задаёт слой `gold` и дашборды Superset, а [глава 5](/book-summaries/engineering/practical-data-engineering-with-apache-projects/05-airflow/) добавляет оркестрацию в Airflow.

Часть 2 посвящена потокам. Это `CDC` на Debezium ([глава 6](/book-summaries/engineering/practical-data-engineering-with-apache-projects/06-cdc-kafka-debezium/)), дашборд на ClickHouse ([глава 7](/book-summaries/engineering/practical-data-engineering-with-apache-projects/07-clickhouse-dashboard/)) и аномалии входов на Flink ([глава 8](/book-summaries/engineering/practical-data-engineering-with-apache-projects/08-flink-streaming-etl/)).

В части 3 данные готовят для AI и ML: рекомендации на Spark MLlib ([глава 9](/book-summaries/engineering/practical-data-engineering-with-apache-projects/09-spark-mllib-recommendations/)) и поиск по близости на `pgvector` ([глава 10](/book-summaries/engineering/practical-data-engineering-with-apache-projects/10-pgvector-search/)).

## Что нужно для практики

Проекты идут как Docker Compose: окружения изолированы, запускаются одной командой и одинаково работают в любой ОС. Нужны Docker Engine 20.10+ и Compose 2.0+, минимум 4 ядра, 8 GB памяти (лучше 16 GB для Spark) и 20 GB диска. Код лежит в репозитории книги на GitHub по папке на главу.

## Итоги главы

- Data engineering превращает сырые данные в доступную информацию.
- Операционные системы хранят текущее состояние, аналитические показывают тренды.
- Из-за разных форматов данные застревают в `data silo`, и `pipeline` их связывают.
- `ETL` преобразует до загрузки, `ELT` после.
- Цикл состоит из четырёх фаз: загрузка, обработка, хранение, выдача.
- Кейс OneShop даёт общий сюжет для десяти проектов на инструментах Apache.

## Ключевые термины

| Термин | Значение |
|---|---|
| `data silo` | Данные одного отдела, закрытые от остальных |
| `ETL` / `ELT` | Преобразуем до загрузки или после |
| `pipeline` | Цепочка шагов, которая двигает и меняет данные |
| Загрузка данных (`ingestion`) | Приём данных из источника в хранилище |
| `back pressure` | Приём замедляется, когда получатель не успевает |
| Выдача данных (`serving`) | Фаза, где потребители получают данные |

## Что это значит на практике

- Перед `pipeline` определите источник, потребителя и допустимую задержку.
- Не запускайте тяжёлую аналитику на операционной базе.
- Выбирайте `ETL` или `ELT` по тому, где удобнее преобразовывать данные: до загрузки или в целевой системе.
- Узнайте, кто и как потребляет данные: от этого зависят формат и `SLA`.

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку: мы собираем мини-версию данных OneShop и считаем таблицу продаж двумя способами.

### Шаг 1. Создаём операционные таблицы

```sql
CREATE OR REPLACE TABLE items AS
SELECT * FROM (VALUES
    (1, 'USB-кабель',  'gadgets',   5.00),
    (2, 'Наушники',    'gadgets',  40.00),
    (3, 'Кружка',      'household', 8.00),
    (4, 'Лампа',       'household', 25.00)
) AS t(item_id, name, category, price);

CREATE OR REPLACE TABLE purchases AS
SELECT i AS purchase_id,
       1 + (i * 7) % 5 AS user_id,
       1 + (i * 3) % 4 AS item_id,
       1 + i % 3 AS qty,
       DATE '2025-01-01' + (i % 4)::INTEGER AS purchase_date
FROM range(1, 21) AS r(i);
```

### Шаг 2. Проверяем

```sql
SELECT count(*) AS purchases, sum(qty) AS units, min(purchase_date) AS first_day, max(purchase_date) AS last_day
FROM purchases;
```

```text
┌───────────┬────────┬────────────┬────────────┐
│ purchases │ units  │ first_day  │  last_day  │
│   int64   │ int128 │    date    │    date    │
├───────────┼────────┼────────────┼────────────┤
│        20 │     41 │ 2025-01-01 │ 2025-01-04 │
└───────────┴────────┴────────────┴────────────┘
```

### Шаг 3. ETL и ELT дают одно и то же

В `ETL` выручку считаем до загрузки. В `ELT` сначала копируем сырые таблицы, а считаем внутри через представление. В итоге проверка должна вернуть 0 различающихся строк.

```sql
-- ETL: считаем до загрузки, в аналитику попадает только готовая таблица
CREATE OR REPLACE TABLE sales_etl AS
SELECT p.purchase_date, i.category, sum(p.qty * i.price) AS revenue
FROM purchases p JOIN items i USING (item_id)
GROUP BY p.purchase_date, i.category;

-- ELT: сначала грузим сырые данные как есть, потом считаем внутри аналитической системы
CREATE OR REPLACE TABLE raw_purchases AS SELECT * FROM purchases;
CREATE OR REPLACE TABLE raw_items AS SELECT * FROM items;
CREATE OR REPLACE VIEW sales_elt AS
SELECT p.purchase_date, i.category, sum(p.qty * i.price) AS revenue
FROM raw_purchases p JOIN raw_items i USING (item_id)
GROUP BY p.purchase_date, i.category;

SELECT count(*) AS different_rows FROM (
    (SELECT * FROM sales_etl EXCEPT SELECT * FROM sales_elt)
    UNION ALL
    (SELECT * FROM sales_elt EXCEPT SELECT * FROM sales_etl)
);
```

```text
┌────────────────┐
│ different_rows │
│     int64      │
├────────────────┤
│              0 │
└────────────────┘
```

При `ELT` сырые данные остаются в аналитической системе, и формулу можно менять без повторной загрузки.

### Задания

**Задание 1.** Посчитайте выручку по категориям на основе `sales_etl`.

<details><summary>Решение</summary>

```sql
SELECT category, sum(revenue) AS revenue FROM sales_etl GROUP BY category ORDER BY category;
```

```text
┌───────────┬───────────────┐
│ category  │    revenue    │
│  varchar  │ decimal(38,2) │
├───────────┼───────────────┤
│ gadgets   │        415.00 │
│ household │        355.00 │
└───────────┴───────────────┘
```

</details>

**Задание 2.** Найдите день с самой большой выручкой.

<details><summary>Решение</summary>

```sql
SELECT purchase_date, sum(revenue) AS revenue
FROM sales_etl GROUP BY purchase_date ORDER BY revenue DESC LIMIT 1;
```

```text
┌───────────────┬───────────────┐
│ purchase_date │    revenue    │
│     date      │ decimal(38,2) │
├───────────────┼───────────────┤
│ 2025-01-04    │        360.00 │
└───────────────┴───────────────┘
```

</details>

## Вопросы для самопроверки

1. Почему операционные системы не годятся для сложной аналитики?
2. Когда `ELT` лучше `ETL`, а когда выгоднее преобразовать данные до загрузки?
3. Зачем на фазе загрузки нужен `back pressure`?
4. Почему для хранения советуют столбцовые форматы вроде Parquet?

Предыдущая: [Обзор книги](/book-summaries/engineering/practical-data-engineering-with-apache-projects/). Следующая: [Строим lakehouse](/book-summaries/engineering/practical-data-engineering-with-apache-projects/02-data-lakehouse/).
