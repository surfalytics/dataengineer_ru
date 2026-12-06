---
title: "Practical Data Engineering with Apache Projects, глава 7: Дашборд реального времени на ClickHouse"
head:
  - tag: title
    content: "Дашборд реального времени на ClickHouse и Kafka | Инжиниринг Данных"
description: "Конспект главы 7 Practical Data Engineering with Apache Projects на русском. Real-time аналитика, CDC из Postgres в Kafka, Kafka-таблица и materialized view в ClickHouse, дашборд на Streamlit."
sidebar:
  order: 7
  label: "7. Дашборд реального времени на ClickHouse"
tags:
  - books
  - clickhouse
  - real-time
---

**Главная мысль:** дашборд Superset отстаёт от продаж на минуты и часы, а для флеш-распродажи нужны секунды. Поэтому к CDC-`pipeline` из главы 6 добавляют ClickHouse, который сам читает изменения из Kafka, и дашборд на Streamlit.

## О чём глава

[Глава 6](/book-summaries/engineering/practical-data-engineering-with-apache-projects/06-cdc-kafka-debezium/) довела изменения таблицы `items` до OpenSearch. Здесь тот же приём питает аналитику: изменения таблицы `purchases` идут из Kafka в ClickHouse, а дашборд читает их оттуда. Темы главы:

- `real-time` аналитика и её отличие от batch;
- Debezium-коннектор для `purchases`;
- Kafka-таблица, `MergeTree` и `materialized view` в ClickHouse;
- дашборд на Streamlit.

![Схема pipeline главы: Postgres, Debezium, Kafka, ClickHouse и дашборд Streamlit](/assets/practical-data-engineering-with-apache-projects/ch07-flash-sale-pipeline.png)


## Дашборд флеш-распродажи

Маркетинг OneShop хочет видеть, какие товары идут лучше всех и сколько продаётся каждый час. Тогда команда вовремя поправит остатки. Дашборд из [главы 4](/book-summaries/engineering/practical-data-engineering-with-apache-projects/04-superset/) показывает данные возрастом от 5 минут до 24 часов.

Поэтому pipeline получает два новых звена: ClickHouse читает change feed таблицы `purchases` из Kafka и держит `materialized view` с показателями распродажи, а дашборд на Streamlit показывает этот view.

## Что такое real-time аналитика

`Real-time` аналитика — это сбор, обработка и анализ данных сразу, как только они появились: за секунды или миллисекунды. Batch-аналитика работает порциями по расписанию. Автор называет четыре выгоды: решения принимают в момент события, проблемы находят до того, как они вырастут, клиенту отвечают с учётом контекста, а задержка между событием и действием сокращается.

Такая система состоит из четырёх слоёв:

- загрузка (`ingestion`): CDC, события приложений, датчики;
- потоковая обработка: преобразования и агрегаты на лету;
- хранение: база, быстрая на аналитических запросах;
- визуализация: дашборды с живыми метриками.

![Четыре слоя real-time системы и инструменты главы](/assets/practical-data-engineering-with-apache-projects/ch07-realtime-layers.png)

В нашем pipeline ClickHouse совмещает два средних слоя: `materialized view` обрабатывает, `MergeTree` хранит.

## Окружение

К сервисам главы 6 Docker Compose добавляет три новых: `clickhouse`, `streamlit` и `flashsale-loadgen` — скрипт, который пишет покупки в Postgres. Наш стенд для проверки кода отличается от книжного: в нём нет ZooKeeper, Redpanda Console и Streamlit, а пароль ClickHouse — `clickhouse` (в книге пароль другой).

## Источник и change feed

Схема `oneshop` та же, что в главе 6, но в `purchases` добавлено поле `campaign_id`: оно показывает, какая кампания привела к покупке. Есть также `quantity`, `purchase_price`, флаг `deleted` и время создания и обновления. Loadgen пишет покупки с кодом кампании `FLASH2025`.

Debezium-коннектор такой же, как в главе 6. Отличается только список таблиц: `table.include.list` указывает на `public.purchases`. Преобразование `unwrap` оставляет в сообщении лишь новую строку, а префикс `dbz` даёт topic `dbz.public.purchases`. Сообщение — плоский JSON, время в нём хранится числом микросекунд:

```json
{"id": 1, "user_id": 101, "item_id": 305, "campaign_id": "FLASH2025", "status": 1, "quantity": 2,
 "purchase_price": 34.99, "deleted": false, "created_at": 1796577189933772, "updated_at": 1796577189933772}
```

## ClickHouse: Kafka-таблица, MergeTree и view

ClickHouse — столбцовая база для аналитики (`columnar storage`). По словам автора, она держит миллиарды строк и отвечает за доли секунды. Три объекта работают вместе:

- `purchases_raw` — таблица с движком `Kafka`. Она читает topic в формате `JSONEachRow`, но данные не хранит. Её `offset` сдвигается при каждом чтении, поэтому повторный запрос уже прочитанные сообщения не вернёт. Вернуть их можно только ручным сбросом offset, а в продакшене так делать не советуют;
- `purchases` — таблица на `MergeTree`. Она хранит строки на диске, сортирует по ключу (`id`) и в фоне сливает куски данных;
- `mv_purchases` — `materialized view`. Она срабатывает на каждую порцию из Kafka-таблицы и записывает её в `purchases`.

Дашборд обращается только к `purchases`.

![Kafka-таблица, materialized view и MergeTree в ClickHouse](/assets/practical-data-engineering-with-apache-projects/ch07-kafka-engine-mv.png)

```sql
-- не запускается: нужны Kafka и topic. То же самое выполняет скрипт ch07_clickhouse_cdc.py
CREATE TABLE purchases_raw (
    id Int32, user_id Int64, item_id Int64, campaign_id String, status Int16, quantity Int32,
    purchase_price Decimal(12, 2), deleted Bool, created_at Int64, updated_at Int64
) ENGINE = Kafka
SETTINGS kafka_broker_list = 'kafka:9092', kafka_topic_list = 'dbz.public.purchases',
         kafka_group_name = 'clickhouse-consumer-group', kafka_format = 'JSONEachRow', kafka_num_consumers = 1;

CREATE TABLE purchases (
    id Int32, user_id Int64, item_id Int64, campaign_id String, status Int16, quantity Int32,
    purchase_price Decimal(12, 2), deleted Bool, created_at DateTime64(6), updated_at DateTime64(6)
) ENGINE = MergeTree ORDER BY id;

CREATE MATERIALIZED VIEW mv_purchases TO purchases AS
SELECT id, user_id, item_id, campaign_id, status, quantity, purchase_price, deleted,
       fromUnixTimestamp64Micro(created_at) AS created_at,
       fromUnixTimestamp64Micro(updated_at) AS updated_at
FROM purchases_raw;
```

> **Пояснение:** в книге столбцы времени в `purchases_raw` — `DateTime64(6)`. Наш ClickHouse 26.8 не читает из JSON микросекундное число и отвечает «Numeric value is out of range». Поэтому в Kafka-таблице стоит `Int64`, а view переводит число в время функцией `fromUnixTimestamp64Micro`.

Дашборд строится на двух запросах. Первый показывает десять самых продаваемых товаров: суммирует `quantity` и выручку `quantity * purchase_price` по `item_id`. Второй считает продажи по часам за последние 24 часа через `toStartOfHour` и пропускает удалённые покупки (`deleted = 0`).

> **Пояснение:** `MergeTree` не склеивает строки с одним `id`. Если покупку обновили, Debezium присылает второе событие, и в `purchases` появляются две версии: `SUM` посчитает покупку дважды. Выход — `ReplacingMergeTree(updated_at)` и чтение с `FINAL`.

![Update в Postgres даёт вторую строку в MergeTree, а ReplacingMergeTree с FINAL оставляет последнюю версию](/assets/practical-data-engineering-with-apache-projects/ch07-update-duplicates.png)

Скрипт [ch07_clickhouse_cdc.py](https://github.com/surfalytics/dataengineer_ru/blob/main/scripts/practical-de-apache-code/ch07_clickhouse_cdc.py) проходит весь путь: от коннектора до двух запросов через `clickhouse_connect` и одного `update`. Имена topic и таблиц в скрипте свои, поэтому в выводе они другие. Вторая view в скрипте пишет те же события в таблицу с последними версиями строк, поэтому после обновления строк там столько же, сколько было. Вывод скрипта:

```text
коннектор: RUNNING | task: RUNNING | topic: ch07.public.purchases
ClickHouse: таблицы kf_purchases_raw (Kafka), kf_purchases (MergeTree) и две materialized view созданы
строк в ClickHouse после нагрузки: 200
почасовой запрос: часов = 24 | продано штук = 311
последние часы (hours_ago, штук): [(0, 6), (1, 14), (2, 21), (3, 6), (4, 12)]
топ-10 товаров по выручке:
 item_id  total_quantity total_revenue
     310              51       3059.49
     311              34       2209.66
     307              48       2159.52
     308              34       1699.66
     304              51       1529.49
     305              34       1189.66
     309              16        879.84
     301              51        764.49
     306              17        679.83
     302              32        639.68
строк в kf_purchases после update: 201
kf_purchases_latest FINAL: строк = 200 | со status = 2 : 1
```

## Дашборд на Streamlit

Streamlit — Python-фреймворк для быстрых интерактивных приложений. ClickHouse можно подключить и к Tableau, Power BI или Grafana, но автор выбирает Streamlit: у него простой API, встроенный кэш и тесная связь с Pandas и Plotly. Приложение `streamlit/app.py` открывается на `localhost:8501`.

Код подключается к ClickHouse драйвером `clickhouse_connect` по HTTP-порту 8123, рисует почасовые продажи столбчатой диаграммой `px.bar` и показывает топ-10 товаров таблицей `st.dataframe`.

```python
# не запускается: в нашем стенде нет Streamlit. Данные и запросы те же, что в скрипте ch07_clickhouse_cdc.py
client = get_client(host="clickhouse", port=8123, username="default", password="mysecret")
hourly_sales_df = client.query_df(hourly_sales_query)   # SELECT toStartOfHour(created_at) ... GROUP BY hour
st.plotly_chart(px.bar(hourly_sales_df, x="hour", y="total_sales"), use_container_width=True)
top_products_df = client.query_df(top_products_query)   # SELECT item_id, SUM(quantity) ... LIMIT 10
st.dataframe(top_products_df, use_container_width=True)
```

## Итоги главы

- Дашборд Superset отстаёт на минуты и часы, а флеш-распродаже нужны секунды.
- `Real-time` аналитика обрабатывает данные сразу после события. Batch остаётся для истории и тяжёлых расчётов.
- Система состоит из слоёв загрузки, обработки, хранения и визуализации.
- Debezium шлёт изменения `purchases` в Kafka, а ClickHouse читает их Kafka-таблицей.
- Kafka-таблица данные не хранит, поэтому `materialized view` переписывает их в `MergeTree`.
- Дашборд читает только `purchases`, и столбцовое хранение делает запросы быстрыми.
- Маркетинг и цепочка поставок видят продажи сразу и решают, как перераспределить остатки, за минуты, а не за часы.

## Ключевые термины

| Термин | Значение |
|---|---|
| `real-time` | Данные видны почти сразу после события |
| ClickHouse | Столбцовая база для быстрой аналитики |
| движок `Kafka` | Таблица ClickHouse, которая читает `topic` и данные не хранит |
| `MergeTree` | Основной движок таблиц ClickHouse |
| `materialized view` | Срабатывает при вставке и пишет в другую таблицу |
| `ReplacingMergeTree` | Оставляет самую новую версию строки |
| Streamlit | Python-фреймворк для дашбордов |

## Что это значит на практике

- Сначала узнайте, какая задержка нужна бизнесу: для суточного отчёта хватает batch.
- Читайте `MergeTree`, а не Kafka-таблицу.
- Если строки в источнике обновляются, продумайте дубли до первого `SUM`.
- Проверяйте типы времени: Debezium отдаёт микросекунды числом.
- Фильтр `deleted = 0` нужен в каждом запросе, а первый запрос книги его не содержит. Автообновления в `app.py` нет: новые покупки видны после перезагрузки страницы.

## Практика в ClickHouse

Kafka здесь не нужна: `Null`-таблица передаёт строки в `materialized view` и не хранит их, как и Kafka-таблица. Блок вставляет 60 покупок и запускает оба запроса дашборда. Столбец `hours_ago` делает вывод независимым от часа запуска.

```sql
-- ClickHouse, база ch07
DROP TABLE IF EXISTS mv_purchases;
DROP TABLE IF EXISTS purchases_raw;
DROP TABLE IF EXISTS purchases;

CREATE TABLE purchases_raw (
    id Int32, user_id Int64, item_id Int64, campaign_id String, status Int16, quantity Int32,
    purchase_price Decimal(12, 2), deleted Bool, created_at Int64, updated_at Int64
) ENGINE = Null;

CREATE TABLE purchases (
    id Int32, user_id Int64, item_id Int64, campaign_id String, status Int16, quantity Int32,
    purchase_price Decimal(12, 2), deleted Bool, created_at DateTime64(6), updated_at DateTime64(6)
) ENGINE = MergeTree ORDER BY id;

CREATE MATERIALIZED VIEW mv_purchases TO purchases AS
SELECT id, user_id, item_id, campaign_id, status, quantity, purchase_price, deleted,
       fromUnixTimestamp64Micro(created_at) AS created_at,
       fromUnixTimestamp64Micro(updated_at) AS updated_at
FROM purchases_raw;

-- 60 покупок: время от 0 до 29 часов назад, каждая 17-я помечена deleted
INSERT INTO purchases_raw
SELECT number + 1, 100 + number % 50, 300 + (number * 5) % 12, 'FLASH2025', 1, 1 + number % 3,
       9.99 + ((number * 5) % 12) * 5, number % 17 = 0,
       toUnixTimestamp64Micro(now64(6) - toIntervalHour(number % 30)),
       toUnixTimestamp64Micro(now64(6) - toIntervalHour(number % 30))
FROM numbers(60);

SELECT (SELECT count() FROM purchases_raw) AS in_raw, (SELECT count() FROM purchases) AS in_purchases;

SELECT item_id, SUM(quantity) AS total_quantity, SUM(quantity * purchase_price) AS total_revenue
FROM purchases
GROUP BY item_id
ORDER BY total_revenue DESC
LIMIT 5;

SELECT dateDiff('hour', toStartOfHour(created_at), toStartOfHour(now())) AS hours_ago,
       SUM(quantity) AS total_sales
FROM purchases
WHERE deleted = 0 AND created_at >= now() - INTERVAL 24 HOUR
GROUP BY hours_ago
ORDER BY hours_ago ASC
LIMIT 5;
```

```text
   ┌─in_raw─┬─in_purchases─┐
1. │      0 │           60 │
   └────────┴──────────────┘
   ┌─item_id─┬─total_quantity─┬─total_revenue─┐
1. │     310 │             15 │        899.85 │
2. │     307 │             15 │        674.85 │
3. │     311 │             10 │         649.8 │
4. │     308 │             10 │         499.9 │
5. │     304 │             15 │        449.85 │
   └─────────┴────────────────┴───────────────┘
   ┌─hours_ago─┬─total_sales─┐
1. │         0 │           1 │
2. │         1 │           4 │
3. │         2 │           6 │
4. │         3 │           2 │
5. │         4 │           2 │
   └───────────┴─────────────┘
```

В `purchases_raw` пусто, а в `purchases` 60 строк: view перенесла их при вставке.

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку. Время зафиксировано, чтобы вывод не менялся.

### Шаг 1. Создаём таблицу

```sql
CREATE OR REPLACE TABLE purchases AS
SELECT i AS id, 100 + i % 50 AS user_id, 300 + (i * 5) % 12 AS item_id, 'FLASH2025' AS campaign_id,
       1::SMALLINT AS status, 1 + i % 3 AS quantity,
       (9.99 + ((i * 5) % 12) * 5)::DECIMAL(12, 2) AS purchase_price, i % 17 = 0 AS deleted,
       TIMESTAMP '2026-12-06 12:00:00' - to_hours(i % 30) AS created_at,
       TIMESTAMP '2026-12-06 12:00:00' - to_hours(i % 30) AS updated_at
FROM generate_series(1, 60) AS t(i);
```

### Шаг 2. Проверяем

```sql
SELECT count(*) AS purchases, count(*) FILTER (WHERE deleted) AS deleted, count(DISTINCT item_id) AS items FROM purchases;
```

```text
┌───────────┬─────────┬───────┐
│ purchases │ deleted │ items │
│   int64   │  int64  │ int64 │
├───────────┼─────────┼───────┤
│        60 │       3 │    12 │
└───────────┴─────────┴───────┘
```

### Задания

1. Найдите пять товаров с самой большой выручкой.
2. Посчитайте продажи по часам за 24 часа до 12:00 (первые пять часов), без удалённых покупок.
3. Обновите покупку 1 (статус 2), затем посчитайте покупки и штуки по последним версиям строк.

<details><summary>Решение 1</summary>

```sql
SELECT item_id, sum(quantity) AS total_quantity, sum(quantity * purchase_price) AS total_revenue
FROM purchases
GROUP BY item_id
ORDER BY total_revenue DESC
LIMIT 5;
```

```text
┌─────────┬────────────────┬───────────────┐
│ item_id │ total_quantity │ total_revenue │
│  int64  │     int128     │ decimal(38,2) │
├─────────┼────────────────┼───────────────┤
│     310 │             15 │        899.85 │
│     307 │             15 │        674.85 │
│     311 │             10 │        649.90 │
│     308 │             10 │        499.90 │
│     304 │             15 │        449.85 │
└─────────┴────────────────┴───────────────┘
```

Запрос тот же, что в ClickHouse, и суммы совпали.

</details>

<details><summary>Решение 2</summary>

```sql
SELECT date_trunc('hour', created_at) AS hour, sum(quantity) AS total_sales
FROM purchases
WHERE NOT deleted AND created_at > TIMESTAMP '2026-12-06 12:00:00' - INTERVAL 24 HOUR
GROUP BY hour
ORDER BY hour
LIMIT 5;
```

```text
┌─────────────────────┬─────────────┐
│        hour         │ total_sales │
│      timestamp      │   int128    │
├─────────────────────┼─────────────┤
│ 2026-12-05 13:00:00 │           6 │
│ 2026-12-05 14:00:00 │           4 │
│ 2026-12-05 15:00:00 │           1 │
│ 2026-12-05 16:00:00 │           6 │
│ 2026-12-05 17:00:00 │           4 │
└─────────────────────┴─────────────┘
```

`date_trunc('hour', ...)` в DuckDB — то же, что `toStartOfHour` в ClickHouse.

</details>

<details><summary>Решение 3</summary>

```sql
INSERT INTO purchases
SELECT id, user_id, item_id, campaign_id, 2, quantity, purchase_price, deleted, created_at,
       TIMESTAMP '2026-12-06 12:30:00'
FROM purchases WHERE id = 1;

WITH latest AS (
    SELECT * FROM purchases
    QUALIFY row_number() OVER (PARTITION BY id ORDER BY updated_at DESC) = 1
)
SELECT count(*) AS purchases, sum(quantity) AS units, count(*) FILTER (WHERE status = 2) AS refunded FROM latest;
```

```text
┌───────────┬────────┬──────────┐
│ purchases │ units  │ refunded │
│   int64   │ int128 │  int64   │
├───────────┼────────┼──────────┤
│        60 │    120 │        1 │
└───────────┴────────┴──────────┘
```

В таблице 61 строка, но `QUALIFY` оставляет по одной, самой новой, на каждый `id`. `FINAL` в `ReplacingMergeTree` делает то же.

</details>

## Вопросы для самопроверки

1. Почему дашборд Superset не подходит для флеш-распродажи, а суточному отчёту его хватает?
2. Почему запрос к Kafka-таблице ClickHouse нельзя повторить, и как `materialized view` решает эту проблему?
3. Чем `materialized view` в ClickHouse отличается от запроса по расписанию?
4. Что будет с суммами в дашборде, если в Postgres обновят строку `purchases`? Как это исправить?
5. Когда вместо Streamlit лучше взять Grafana?

Предыдущая: [CDC на Kafka и Debezium](/book-summaries/engineering/practical-data-engineering-with-apache-projects/06-cdc-kafka-debezium/). Следующая: [Потоковый ETL и аномалии на Flink](/book-summaries/engineering/practical-data-engineering-with-apache-projects/08-flink-streaming-etl/).
