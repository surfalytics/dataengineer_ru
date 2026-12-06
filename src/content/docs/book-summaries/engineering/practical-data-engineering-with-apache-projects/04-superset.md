---
title: "Practical Data Engineering with Apache Projects, глава 4: Визуализация в Superset"
head:
  - tag: title
    content: "Дашборд в Superset и gold-таблицы в Trino | Инжиниринг Данных"
description: "Конспект главы 4 Practical Data Engineering with Apache Projects на русском. Gold-таблицы через CTAS в Trino, пять KPI, подключение Superset, графики и дашборд."
sidebar:
  order: 4
  label: "4. Визуализация в Superset"
tags:
  - books
  - superset
  - trino
---

**Главная мысль:** таблицы `silver` ещё не отвечают на вопросы бизнеса. Команда OneShop собирает из них в `Trino` небольшие агрегаты слоя `gold`, по одному на метрику. Потом `Superset` рисует по ним графики и объединяет их в дашборд.

## О чём глава
В [главе 3](/book-summaries/engineering/practical-data-engineering-with-apache-projects/03-batch-etl-spark/) мы получили таблицы `silver`. Теперь `pipeline` доходит до человека, который читает цифры. Глава описывает пять метрик OneShop, стенд с `Trino` и `Superset`, таблицы `gold` на `CTAS` и дашборд. При этом почти всё запускается вручную, а автоматизацию отдают `Airflow` в [главе 5](/book-summaries/engineering/practical-data-engineering-with-apache-projects/05-airflow/).

![Схема: таблицы silver, запросы CTAS в Trino, таблицы gold и дашборд в Superset](/assets/practical-data-engineering-with-apache-projects/ch04-silver-to-dashboard.png)

Читаем слева направо: `Trino` превращает `silver` в `gold`, а `Superset` берёт `gold` тоже через `Trino`.

## Пять метрик OneShop

Руководство ждёт в дашборде пять `KPI`, и для каждого нужна своя таблица `gold`.

| Метрика | Что считаем | Таблица `gold` |
|---|---|---|
| Топ-10 товаров по выручке | сумма продаж по товару | `top_selling_items` |
| Продажи за последние 24 часа | выручка по часам | `sales_performance_24h` |
| Товары с лучшей конверсией | покупки к просмотрам по товару | `top_converting_items` |
| Объём продаж по категориям | сколько продано в каждой категории | в тексте главы запроса нет |
| Просмотры по каналам | откуда приходит трафик | `pageviews_by_channel` |

## Стенд: Trino и Superset в Docker
К сервисам главы 3 добавлены три:

- `trino` — движок запросов (`query engine`): читает данные из разных источников, в том числе из таблиц Iceberg;
- `superset` — BI-приложение для графиков и дашбордов;
- `superset-db` — отдельный Postgres для метаданных `Superset`: запросов, дашбордов, пользователей.

![Схема стенда: браузер, Superset с базой метаданных, Trino, каталог Iceberg и MinIO](/assets/practical-data-engineering-with-apache-projects/ch04-stack.png)

Скрипт `lakehouse-preparer.sh` готовит `lakehouse`: запускает ноутбук, который создаёт таблицы Iceberg `bronze` и `silver`, два загрузчика (Postgres и MinIO) и преобразование `bronze` в `silver`. `Trino` уже настроен на тот же `REST catalog`, что в главах 2 и 3: коннектор `iceberg`, файлы Parquet, MinIO через `path-style access`. В итоге команда `SHOW TABLES` в CLI показывает таблицы `bronze` и `silver`.

## Таблицы gold в Trino

Таблицы `gold` — это агрегированные денормализованные таблицы под вопросы бизнеса. Автор мог бы написать их на PySpark, но аналитикам привычнее работать в SQL. Поэтому здесь появляется `Trino`: он создаёт таблицы Iceberg обычными SQL-командами.

Таблицы создаются запросом `CTAS` (`CREATE TABLE AS SELECT`) — он строит таблицу прямо из результата `SELECT`. Автор создаёт четыре таблицы:

- `top_selling_items` суммирует `total_price` по товару и оставляет десять первых. Запрос читает `purchases_enriched`;
- `sales_performance_24h` суммирует выручку по часам для покупок за последние сутки. Поля `total_price` и `purchase_hour` уже посчитаны в `silver`, поэтому запрос короткий;
- `pageviews_by_channel` считает просмотры по каналам в таблице `pageviews_by_items`;
- `top_converting_items` соединяет `pageviews_by_items` и `purchases_enriched`.

Так выглядит версия для `Trino`:

```sql
-- не запускается: нужен Trino с каталогом Iceberg, ниже тот же запрос для DuckDB
CREATE TABLE gold.sales_performance_24h AS
SELECT p.purchase_hour AS purchase_hour, SUM(p.total_price) AS total_revenue
FROM silver.purchases_enriched p
WHERE p.created_at >= CURRENT_TIMESTAMP - INTERVAL '24' HOUR
GROUP BY purchase_hour
ORDER BY purchase_hour ASC;
```

Конверсия — это отношение покупок к просмотрам. Запрос делает `LEFT JOIN` просмотров с покупками по товару, пользователю и дню. Кроме конверсии он считает уникальных пользователей: сколько смотрели товар и сколько его купили.

![Схема соединения просмотров и покупок для расчёта конверсии](/assets/practical-data-engineering-with-apache-projects/ch04-conversion-join.png)

> **Пояснение:** у этих запросов есть две ловушки. Во-первых, `CURRENT_TIMESTAMP` вычисляется один раз, при создании таблицы. Поэтому `sales_performance_24h` — снимок на момент запуска, и окно в 24 часа само не двигается. Таблицу надо пересоздавать, и это задача для `Airflow`. Во-вторых, если пользователь трижды смотрел товар за день и один раз его купил, `join` даст три строки, а `COUNT(pe.id)` покажет три покупки. Ниже мы увидим это в DuckDB.

## Дашборд в Superset
`Superset` — открытое BI-приложение под лицензией Apache. Автор хвалит в нём конструктор графиков без кода, больше 40 типов графиков, `SQL Lab` для своих запросов и масштабируемость.

`Superset` подключается к `Trino` через драйвер `SQLAlchemy`: отправляет SQL, `Trino` выполняет его над таблицами `gold`, а `Superset` рисует результат. При этом данные не копируются. Драйвер уже стоит в образе. Открываем `http://localhost:8088`, входим как `admin` с паролем `admin`, идём в Settings, Database Connections, `+ Database`, выбираем Trino и вводим строку:

```text
trino://admin@trino:8080/iceberg
```

![Схема шагов в Superset: от запроса в SQL Lab до готового дашборда](/assets/practical-data-engineering-with-apache-projects/ch04-dashboard-steps.png)

Первый график показывает продажи за 24 часа. Сначала проверяем запрос в `SQL Lab`, потом жмём Create Chart и выбираем столбчатую диаграмму: по оси X `purchase_hour`, по оси Y `SUM(total_revenue)`. Второй график — круговая диаграмма просмотров по `gold.pageviews_by_channel`: измерение `channel`, метрика `SUM(total_pageviews)`. Для сохранённых графиков создаются виртуальные `dataset`, их можно использовать в других графиках.

Для дашборда открываем меню `Dashboards`, `+ Dashboard`, задаём имя, жмём `Edit Dashboard`, перетаскиваем графики с вкладки Charts, меняем размеры и жмём Save. Дальше можно добавить фильтры, автообновление и текстовые блоки. В главе показаны только два графика, остальные метрики добавляют так же.

## Итоги главы
- Таблицы `gold` — готовые агрегаты под вопросы бизнеса, их читают BI-инструменты.
- `Trino` создаёт таблицы Iceberg запросами `CTAS`, и аналитикам не нужен PySpark.
- В главе четыре таблицы `gold` на пять метрик: запрос для категорий не показан.
- `Superset` подключается к `Trino` через `SQLAlchemy` и не копирует данные.
- `SQL Lab` позволяет проверить запрос до построения графика.
- Условие `join` из книги завышает число покупок, если пользователь смотрел товар несколько раз за день, и конверсия выходит выше настоящей.
- Шаги выполнены вручную. Автоматизацию возьмёт `Airflow`.

## Ключевые термины
| Термин | Значение |
|---|---|
| `Trino` | Движок SQL-запросов, читает таблицы Iceberg |
| `CTAS` | `CREATE TABLE AS SELECT`: таблица из результата запроса |
| `Superset` | Открытое BI-приложение для дашбордов |
| `SQL Lab` | Редактор запросов в `Superset` |
| `chart` | Один график |
| `dataset` в `Superset` | Таблица или запрос, на которых строят `chart` |
| конверсия | Отношение покупок к просмотрам |

## Что это значит на практике
- Делайте таблицу `gold` под один вопрос: запросы дашборда останутся простыми.
- Не используйте `CURRENT_TIMESTAMP` в таблице, которую не пересоздают по расписанию.
- Проверяйте `join` на дубли: сравните `COUNT(*)` и `COUNT(DISTINCT id)`.

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку. `Trino` и `Superset` в нашей лаборатории не работают, поэтому повторяем идею в DuckDB: схемы `silver` и `gold` с теми же именами таблиц и те же запросы. Время «сейчас» зафиксировано: `2026-03-10 12:30`.

### Шаг 1. Создаём silver

```sql
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;

CREATE OR REPLACE TABLE silver.items AS
SELECT * FROM (VALUES
  (1, 'Кофемашина', 'kitchen'),
  (2, 'Чайник',     'kitchen'),
  (3, 'Наушники',   'audio'),
  (4, 'Колонка',    'audio'),
  (5, 'Книга',      'books')
) t(item_id, item_name, item_category);

CREATE OR REPLACE TABLE silver.purchases_enriched AS
SELECT p.id, p.user_id, p.item_id, i.item_name, i.item_category, p.quantity,
       p.quantity * p.unit_price AS total_price,
       p.created_at,
       CAST(p.created_at AS DATE) AS purchase_date,
       date_trunc('hour', p.created_at) AS purchase_hour
FROM (VALUES
  (1,  101, 1, 1, 300.0, TIMESTAMP '2026-03-08 09:10:00'),
  (2,  102, 3, 2, 120.0, TIMESTAMP '2026-03-09 13:05:00'),
  (3,  103, 3, 1, 120.0, TIMESTAMP '2026-03-09 13:40:00'),
  (4,  101, 2, 1,  40.0, TIMESTAMP '2026-03-09 15:20:00'),
  (5,  104, 4, 1,  80.0, TIMESTAMP '2026-03-09 15:45:00'),
  (6,  105, 1, 1, 300.0, TIMESTAMP '2026-03-09 18:00:00'),
  (7,  102, 5, 3,  15.0, TIMESTAMP '2026-03-10 08:30:00'),
  (8,  106, 3, 1, 120.0, TIMESTAMP '2026-03-10 09:15:00'),
  (9,  103, 1, 1, 300.0, TIMESTAMP '2026-03-10 09:50:00'),
  (10, 107, 2, 2,  40.0, TIMESTAMP '2026-03-10 11:05:00'),
  (11, 104, 5, 1,  15.0, TIMESTAMP '2026-03-10 11:20:00'),
  (12, 108, 4, 1,  80.0, TIMESTAMP '2026-03-10 12:10:00')
) p(id, user_id, item_id, quantity, unit_price, created_at)
JOIN silver.items i USING (item_id);

CREATE OR REPLACE TABLE silver.pageviews_by_items AS
SELECT v.user_id, v.item_id, i.item_name, i.item_category, v.channel, v.received_at
FROM (VALUES
  (103, 3, 'search', TIMESTAMP '2026-03-09 13:00:00'),
  (103, 3, 'search', TIMESTAMP '2026-03-09 13:20:00'),
  (103, 3, 'email',  TIMESTAMP '2026-03-09 13:30:00'),
  (102, 3, 'ads',    TIMESTAMP '2026-03-09 12:50:00'),
  (104, 4, 'ads',    TIMESTAMP '2026-03-09 15:30:00'),
  (101, 2, 'direct', TIMESTAMP '2026-03-09 15:00:00'),
  (105, 1, 'search', TIMESTAMP '2026-03-09 17:40:00'),
  (106, 3, 'ads',    TIMESTAMP '2026-03-10 09:00:00'),
  (103, 1, 'email',  TIMESTAMP '2026-03-10 09:30:00'),
  (107, 2, 'direct', TIMESTAMP '2026-03-10 10:50:00'),
  (104, 5, 'search', TIMESTAMP '2026-03-10 11:10:00'),
  (108, 4, 'search', TIMESTAMP '2026-03-10 12:00:00'),
  (109, 1, 'ads',    TIMESTAMP '2026-03-10 10:00:00'),
  (110, 1, 'search', TIMESTAMP '2026-03-10 10:30:00'),
  (111, 3, 'ads',    TIMESTAMP '2026-03-10 11:00:00'),
  (112, 2, 'search', TIMESTAMP '2026-03-10 11:30:00'),
  (113, 5, 'direct', TIMESTAMP '2026-03-10 11:45:00'),
  (109, 4, 'ads',    TIMESTAMP '2026-03-10 12:20:00')
) v(user_id, item_id, channel, received_at)
JOIN silver.items i USING (item_id);
```

### Шаг 2. Проверяем

```sql
SELECT 'purchases_enriched' AS tbl, count(*) AS n FROM silver.purchases_enriched
UNION ALL SELECT 'pageviews_by_items', count(*) FROM silver.pageviews_by_items;
```

```text
┌────────────────────┬───────┐
│        tbl         │   n   │
│      varchar       │ int64 │
├────────────────────┼───────┤
│ purchases_enriched │    12 │
│ pageviews_by_items │    18 │
└────────────────────┴───────┘
```

### Шаг 3. Строим gold

Первая таблица — топ товаров по выручке. Запрос совпадает с запросом из книги.

```sql
CREATE OR REPLACE TABLE gold.top_selling_items AS
SELECT item_id, item_name, item_category, SUM(total_price) AS total_revenue
FROM silver.purchases_enriched
GROUP BY item_id, item_name, item_category
ORDER BY total_revenue DESC
LIMIT 10;

SELECT * FROM gold.top_selling_items;
```

```text
┌─────────┬────────────┬───────────────┬───────────────┐
│ item_id │ item_name  │ item_category │ total_revenue │
│  int32  │  varchar   │    varchar    │ decimal(38,1) │
├─────────┼────────────┼───────────────┼───────────────┤
│       1 │ Кофемашина │ kitchen       │         900.0 │
│       3 │ Наушники   │ audio         │         480.0 │
│       4 │ Колонка    │ audio         │         160.0 │
│       2 │ Чайник     │ kitchen       │         120.0 │
│       5 │ Книга      │ books         │          60.0 │
└─────────┴────────────┴───────────────┴───────────────┘
```

Вторая таблица — продажи за сутки. Вместо `CURRENT_TIMESTAMP` стоит фиксированное время, а интервал записан в синтаксисе DuckDB. Покупка № 1 старше суток, поэтому в таблицу не попадает.

```sql
CREATE OR REPLACE TABLE gold.sales_performance_24h AS
SELECT purchase_hour, SUM(total_price) AS total_revenue
FROM silver.purchases_enriched
WHERE created_at >= TIMESTAMP '2026-03-10 12:30:00' - INTERVAL 24 HOUR
GROUP BY purchase_hour
ORDER BY purchase_hour;

SELECT * FROM gold.sales_performance_24h;
```

```text
┌─────────────────────┬───────────────┐
│    purchase_hour    │ total_revenue │
│      timestamp      │ decimal(38,1) │
├─────────────────────┼───────────────┤
│ 2026-03-09 13:00:00 │         360.0 │
│ 2026-03-09 15:00:00 │         120.0 │
│ 2026-03-09 18:00:00 │         300.0 │
│ 2026-03-10 08:00:00 │          45.0 │
│ 2026-03-10 09:00:00 │         420.0 │
│ 2026-03-10 11:00:00 │          95.0 │
│ 2026-03-10 12:00:00 │          80.0 │
└─────────────────────┴───────────────┘
```

Третья таблица — просмотры по каналам.

```sql
CREATE OR REPLACE TABLE gold.pageviews_by_channel AS
SELECT channel, COUNT(*) AS total_pageviews
FROM silver.pageviews_by_items
GROUP BY channel
ORDER BY total_pageviews DESC, channel;

SELECT * FROM gold.pageviews_by_channel;
```

```text
┌─────────┬─────────────────┐
│ channel │ total_pageviews │
│ varchar │      int64      │
├─────────┼─────────────────┤
│ search  │               7 │
│ ads     │               6 │
│ direct  │               3 │
│ email   │               2 │
└─────────┴─────────────────┘
```

Четвёртая таблица — конверсия. Условие `join` взято из книги.

```sql
CREATE OR REPLACE TABLE gold.top_converting_items AS
SELECT pvi.item_id, pvi.item_name,
       COUNT(DISTINCT pvi.user_id) AS unique_pageview_users,
       COUNT(DISTINCT pe.user_id) AS unique_purchase_users,
       COUNT(pe.id) AS total_purchases,
       COUNT(pvi.user_id) AS total_pageviews,
       ROUND(CAST(COUNT(pe.id) AS DOUBLE) / COUNT(pvi.user_id), 2) AS conversion_rate
FROM silver.pageviews_by_items pvi
LEFT JOIN silver.purchases_enriched pe
  ON pvi.item_id = pe.item_id
 AND pvi.user_id = pe.user_id
 AND CAST(pvi.received_at AS DATE) = pe.purchase_date
GROUP BY pvi.item_id, pvi.item_name
ORDER BY conversion_rate DESC, pvi.item_id
LIMIT 10;

SELECT * FROM gold.top_converting_items;
```

```text
┌─────────┬────────────┬───────────────────────┬───────────────────────┬─────────────────┬─────────────────┬─────────────────┐
│ item_id │ item_name  │ unique_pageview_users │ unique_purchase_users │ total_purchases │ total_pageviews │ conversion_rate │
│  int32  │  varchar   │         int64         │         int64         │      int64      │      int64      │     double      │
├─────────┼────────────┼───────────────────────┼───────────────────────┼─────────────────┼─────────────────┼─────────────────┤
│       3 │ Наушники   │                     4 │                     3 │               5 │               6 │            0.83 │
│       2 │ Чайник     │                     3 │                     2 │               2 │               3 │            0.67 │
│       4 │ Колонка    │                     3 │                     2 │               2 │               3 │            0.67 │
│       1 │ Кофемашина │                     4 │                     2 │               2 │               4 │             0.5 │
│       5 │ Книга      │                     2 │                     1 │               1 │               2 │             0.5 │
└─────────┴────────────┴───────────────────────┴───────────────────────┴─────────────────┴─────────────────┴─────────────────┘
```

### Задания

**Задание 1.** Постройте пятую метрику: объём продаж по категориям (штуки и выручка).

<details>
<summary>Решение</summary>

```sql
SELECT item_category, SUM(quantity) AS units, SUM(total_price) AS revenue
FROM silver.purchases_enriched
GROUP BY item_category
ORDER BY units DESC, item_category;
```

```text
┌───────────────┬────────┬───────────────┐
│ item_category │ units  │    revenue    │
│    varchar    │ int128 │ decimal(38,1) │
├───────────────┼────────┼───────────────┤
│ audio         │      6 │         640.0 │
│ kitchen       │      6 │        1020.0 │
│ books         │      4 │          60.0 │
└───────────────┴────────┴───────────────┘
```

Книги дешёвые: четыре штуки дают всего 60.

</details>

**Задание 2.** Найдите товар, у которого `COUNT(pe.id)` из запроса конверсии завышает число покупок. Посчитайте честное число через `COUNT(DISTINCT pe.id)`.

<details>
<summary>Решение</summary>

```sql
SELECT pvi.item_id, pvi.item_name,
       COUNT(pvi.user_id) AS views,
       COUNT(pe.id) AS purchases_join,
       COUNT(DISTINCT pe.id) AS purchases_real
FROM silver.pageviews_by_items pvi
LEFT JOIN silver.purchases_enriched pe
  ON pvi.item_id = pe.item_id
 AND pvi.user_id = pe.user_id
 AND CAST(pvi.received_at AS DATE) = pe.purchase_date
GROUP BY pvi.item_id, pvi.item_name
ORDER BY pvi.item_id;
```

```text
┌─────────┬────────────┬───────┬────────────────┬────────────────┐
│ item_id │ item_name  │ views │ purchases_join │ purchases_real │
│  int32  │  varchar   │ int64 │     int64      │     int64      │
├─────────┼────────────┼───────┼────────────────┼────────────────┤
│       1 │ Кофемашина │     4 │              2 │              2 │
│       2 │ Чайник     │     3 │              2 │              2 │
│       3 │ Наушники   │     6 │              5 │              3 │
│       4 │ Колонка    │     3 │              2 │              2 │
│       5 │ Книга      │     2 │              1 │              1 │
└─────────┴────────────┴───────┴────────────────┴────────────────┘
```

Пользователь 103 трижды смотрел наушники и один раз их купил, поэтому `join` дал три строки. Честная конверсия — 3 из 6, а не 5 из 6.

</details>

**Задание 3.** Нарисуйте столбчатую диаграмму выручки по часам прямо в терминале.

<details>
<summary>Решение</summary>

```sql
SELECT purchase_hour, total_revenue,
       repeat('█', CAST(total_revenue / 20 AS INTEGER)) AS bar
FROM gold.sales_performance_24h
ORDER BY purchase_hour;
```

```text
┌─────────────────────┬───────────────┬───────────────────────┐
│    purchase_hour    │ total_revenue │          bar          │
│      timestamp      │ decimal(38,1) │        varchar        │
├─────────────────────┼───────────────┼───────────────────────┤
│ 2026-03-09 13:00:00 │         360.0 │ ██████████████████    │
│ 2026-03-09 15:00:00 │         120.0 │ ██████                │
│ 2026-03-09 18:00:00 │         300.0 │ ███████████████       │
│ 2026-03-10 08:00:00 │          45.0 │ ██                    │
│ 2026-03-10 09:00:00 │         420.0 │ █████████████████████ │
│ 2026-03-10 11:00:00 │          95.0 │ █████                 │
│ 2026-03-10 12:00:00 │          80.0 │ ████                  │
└─────────────────────┴───────────────┴───────────────────────┘
```

Это грубый аналог первого графика из `Superset`.

</details>

## Вопросы для самопроверки
1. Почему таблицы `gold` строят под каждую метрику отдельно?
2. Зачем стенду отдельная база `superset-db`?
3. Почему `sales_performance_24h` через сутки показывает не последние 24 часа?
4. Чем конверсия из запроса книги может отличаться от настоящей?
5. Зачем проверять запрос в `SQL Lab` до Create Chart?

Предыдущая: [Пакетный ETL на Spark](/book-summaries/engineering/practical-data-engineering-with-apache-projects/03-batch-etl-spark/). Следующая: [Оркестрация в Airflow](/book-summaries/engineering/practical-data-engineering-with-apache-projects/05-airflow/).

