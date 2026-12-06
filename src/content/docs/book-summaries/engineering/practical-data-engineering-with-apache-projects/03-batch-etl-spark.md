---
title: "Practical Data Engineering with Apache Projects, глава 3: Пакетный ETL на Spark"
head:
  - tag: title
    content: "Пакетный ETL на Spark: bronze и silver в Iceberg | Инжиниринг Данных"
description: "Конспект главы 3 Practical Data Engineering with Apache Projects на русском. Medallion architecture, таблицы Iceberg, загрузка из Postgres и JSON через PySpark, очистка bronze в silver."
sidebar:
  order: 3
  label: "3. Пакетный ETL на Spark"
tags:
  - books
  - spark
  - iceberg
---

**Главная мысль:** данные попадают в `lakehouse` в два шага. Сначала задания PySpark копируют их из источников в слой `bronze` почти без изменений. Потом другое задание чистит и обогащает их в слое `silver`. Таблицы Iceberg для обоих слоёв проектируют заранее, по схеме `medallion architecture`.

## О чём глава

В [прошлой главе](/book-summaries/engineering/practical-data-engineering-with-apache-projects/02-data-lakehouse/) команда магазина OneShop подняла локальный `lakehouse` на Iceberg. Он пока пуст, и теперь его нужно «увлажнить» (hydrate): загрузить в него данные. Глава отвечает на вопрос, как это сделать пакетным `ETL` (extract, transform, load — извлечь, преобразовать, загрузить) на PySpark.

Темы главы:

- источники данных OneShop и схема `medallion architecture`;
- стенд с Postgres и генератором нагрузки, роль для чтения;
- проектирование таблиц `bronze` и `silver` в Iceberg;
- задания загрузки из Postgres и из JSON-событий;
- преобразование `bronze` в `silver` и проверка результата.

Слой `gold` с агрегатами для отчётов автор оставляет на следующую главу, где данные уже показывают в [Superset](/book-summaries/engineering/practical-data-engineering-with-apache-projects/04-superset/).

![Схема medallion architecture: источники, слои bronze, silver и gold и то, что делает каждый слой](/assets/practical-data-engineering-with-apache-projects/ch03-medallion.png)

Чем правее слой, тем данные чище и ближе к бизнесу.

## Что и откуда загружаем

У OneShop два источника:

- **База Postgres** — это `OLTP`-база (для рабочих операций) со структурированными данными. В ней три таблицы: `users` (покупатели), `items` (каталог из более чем 1000 товаров) и `purchases` (покупки).
- **Хранилище MinIO** — в его `bucket` складываются события сайта. Пока записывают только просмотры страниц в формате JSON.

Данные нужно превратить в столбцовый формат Parquet и положить в таблицы Iceberg, удобные для `OLAP`. Для этого автор пишет задания `ETL` на PySpark. Lakehouse общий для многих отделов, поэтому в нём нужен порядок: кто за что отвечает и где лежат данные какого качества. Его даёт `medallion architecture`.

## Medallion architecture

`Medallion architecture` (её называют ещё multi-hop, то есть «многошаговой») — это способ разложить данные lakehouse по слоям. Слой выбирают по качеству и степени обработки данных, а названия трёх слоёв взяты от медалей.

| Слой | Что в нём | Пример |
|---|---|---|
| `bronze` | Сырые данные в том виде, в каком пришли. Это резервная копия источника | JSON-события сайта, выгрузки из баз |
| `silver` | Данные проверены, очищены, приведены к схеме. Дубликаты удалены, типы стандартизированы | События с разобранным JSON, проверенные клиенты |
| `gold` | Готовые для бизнеса агрегаты и обогащённые модели | Customer 360°, продажи по дням, аналитика по товарам |

Автор называет четыре выгоды такого деления. Во-первых, видно, откуда пришли данные и как менялись (`lineage`). Во-вторых, качество растёт постепенно. В-третьих, запросы конечных пользователей работают быстрее. Наконец, отладка и восстановление проще: можно перезапустить любой слой из предыдущего.

## Стенд: Postgres и роль только для чтения

Стенд главы почти повторяет стенд главы 2, но в `docker-compose` добавились два сервиса: `postgres` и `loadgen`. Postgres играет роль рабочей базы OneShop и служит источником для `ETL`. Скрипт запуска создаёт в нём три таблицы и роль для чтения. Сервис `loadgen` запускает скрипт на Python, который заполняет таблицы тестовыми данными, создаёт `bucket` `pageviews` в MinIO и кладёт в него JSON-события.

Для заданий `ETL` автор создаёт отдельного пользователя `etluser`. У него роль `readonly`: подключение к базе, чтение схемы и `SELECT` по всем таблицам. Так соблюдается принцип минимальных прав (`least privilege`). Автор называет четыре причины:

- при утечке пароля злоумышленник сможет только читать данные, но не менять и не удалять;
- заданию для работы нужно чтение, лишние права ему ни к чему;
- ошибка в коде не испортит и не сотрёт рабочие данные;
- отдельная учётная запись упрощает аудит: видно, кто и что читает.

> **Пояснение:** в нашем стенде нет MinIO, REST-каталога и Jupyter. Spark читает Postgres 17 по `JDBC`, таблицы Iceberg лежат в каталоге Hadoop во временной папке, а JSON-события — в обычной папке. Роль называется `ch03_etl`, база — `ch03`. Идея та же, что в книге.

Мы проверили, что права работают. Запрос `DELETE` от имени этой роли отклоняется:

```text
DELETE от имени ch03_etl: ERROR: permission denied for table purchases
```

## Моделируем таблицы Iceberg

Автор собрал DDL всех таблиц в ноутбук Jupyter на чистом Spark SQL: так короче и понятнее тем, кто знает SQL. Мы создаём те же таблицы в скрипте [ch03_batch_etl.py](https://github.com/surfalytics/dataengineer_ru/blob/main/scripts/practical-de-apache-code/ch03_batch_etl.py).

### Namespace

`Namespace` в Iceberg — это логический контейнер для таблиц, как папка для файлов. Он помогает держать порядок и раздавать права. В Spark `namespace` совпадает с базой данных, а три `namespace` — `bronze`, `silver` и `gold` — делят `lakehouse` на слои.

### Таблицы bronze

Таблицы `bronze` повторяют схему источника один к одному. Автор выбирает `partition` под частые фильтры: `users` и `purchases` делят по дню создания (`days(created_at)`), `items` — по `category`. Свойство `format-version = 2` включает возможности Iceberg версии 2: удаление отдельных строк и изменение схемы. Это запас на будущие исправления данных.

```sql
-- не запускается: Spark SQL, выполняется в скрипте ch03_batch_etl.py
CREATE TABLE IF NOT EXISTS lake.bronze.users (
    id BIGINT, first_name STRING, last_name STRING, email STRING,
    created_at TIMESTAMP, updated_at TIMESTAMP
)
USING iceberg
PARTITIONED BY (days(created_at))
TBLPROPERTIES ('format-version' = '2');
```

Таблица `bronze.purchases` — это таблица фактов. Таблица `bronze.pageviews` повторяет JSON-событие: `user_id`, `url`, `channel`, `received_at`. Так событие загружают почти без изменений, но всё равно получают `partition` и метаданные Iceberg.

### Таблицы silver

Таблицы `silver` повторяют `bronze`, но добавляют вычисляемые колонки:

- в `silver.users` — `full_name` (имя и фамилия через пробел) и `valid_email` (флаг, который отмечает пустые и неверно написанные адреса);
- в `silver.purchases_enriched` — `total_price` (количество, умноженное на цену), поля из справочников (`user_email`, `item_name`, `item_category`) и `purchase_date` с `purchase_hour`, полученные из `created_at`;
- в `silver.pageviews_by_items` — `item_id` и `page`, извлечённые из URL, плюс данные товара;
- схема `silver.items` совпадает со схемой `bronze.items`, а значения чистятся при загрузке.

Автор объясняет, зачем это нужно: готовые метрики и встроенные справочники экономят дорогие `JOIN`. Бизнес-пользователи работают с готовыми полями, а описательные поля делают данные понятнее нетехническим людям. Так каждый слой добавляет данным ценность для бизнеса — на этом построена вся схема слоёв.

После создания таблиц автор советует проверить результат: `SHOW DATABASES`, `SHOW TABLES IN bronze`, `DESCRIBE TABLE` и системные таблицы вроде `bronze.users.properties`. Они показывают схему, `partition` и свойства.

## Загрузка в bronze

![Задания ETL: Postgres и JSON-события загружаются в bronze, затем преобразуются в silver](/assets/practical-data-engineering-with-apache-projects/ch03-etl-jobs.png)

На схеме три задания Spark. Два загружают источники в `bronze`, третье строит `silver`.

### Из Postgres

Скрипт `postgres_loader.py` берёт таблицы `users`, `items` и `purchases` и кладёт их в Iceberg. Сначала он создаёт `SparkSession` — точку входа во все функции Spark — с обработкой ошибок. К базе он подключается под пользователем `etluser`. Затем `Spark` читает таблицу по `JDBC`, после чего скрипт явно приводит типы колонок к схеме Iceberg. Автор считает это хорошей практикой: так типы Postgres и Iceberg не расходятся. Наконец, `write` с форматом `iceberg` и режимом `overwrite` заменяет всё содержимое таблицы, и для первой загрузки это нормально.

```python
# не запускается: фрагмент скрипта ch03_batch_etl.py, нужен Spark
df = (spark.read.format("jdbc").option("driver", "org.postgresql.Driver")
      .option("url", f"{PG}/ch03").option("dbtable", "users")
      .option("user", "ch03_etl").option("password", "etlpassword").load())
df = df.select(col("id").cast("long"), col("email").cast("string"))  # и остальные колонки
df.write.format("iceberg").mode("overwrite").save("lake.bronze.users")
```

Остальные таблицы грузятся так же. При запуске через `spark-submit` нужно передать драйвер Postgres в `--jars`, иначе код не заработает.

### Из MinIO

Скрипт `minio_loader.py` читает JSON-события просмотров. Spark ходит в MinIO через плагин `S3AFileSystem` по протоколу `s3a://`. Для этого в сессии задают адрес сервера, ключи доступа и режим адресации `path.style.access`. Кроме того, нужны два JAR: `hadoop-aws` и AWS Java SDK Bundle.

Читать JSON так же просто, как реляционную таблицу: `spark.read.json("s3a://pageviews/")`. Затем колонки приводят к типам и пишут в `bronze.pageviews`. У нас JSON лежит в папке, поэтому вместо `s3a://` указан путь к ней.

Загрузку разделили на два скрипта, и автор называет плюсы такого деления: за каждую область данных отвечает своя команда, задания масштабируются независимо, их проще поддерживать, а ошибка одного не ломает другое. Разделение необязательно, но это принятая практика модульного `ETL`.

```text
bronze.users: 200 строк
bronze.items: 50 строк
bronze.purchases: 1000 строк
bronze.pageviews: 300 строк
```

## Из bronze в silver

Скрипт `bronze_to_silver_transformer.py` читает четыре таблицы `bronze` в `DataFrame` и строит четыре таблицы `silver`.

![Как строятся silver.purchases_enriched и silver.pageviews_by_items: соединения с users и items, разбор URL](/assets/practical-data-engineering-with-apache-projects/ch03-silver-enrich.png)

**Пользователи.** Адрес проверяют регулярным выражением и пишут результат в `valid_email`, а в `full_name` склеивают имя и фамилию.

**Товары.** Отрицательную цену заменяют нулём, а категорию переводят в верхний регистр.

**Покупки.** К `purchases` присоединяют `users` и `items` (`left join`, чтобы не потерять покупки без пары). Затем считают `total_price` и берут дату и час из `created_at`.

**Просмотры.** URL выглядит так: `/{page_name}/{item_id}`. Регулярные выражения достают из него `page` и `item_id`. Строки без `item_id` отбрасываются, а остальные просмотры соединяют с `items`, чтобы добавить название и категорию товара.

```python
# не запускается: фрагмент скрипта ch03_batch_etl.py, нужен Spark
silver_users = (bronze_users
    .withColumn("valid_email", col("email").rlike(EMAIL_RE))
    .withColumn("full_name", concat_ws(" ", col("first_name"), col("last_name"))))
silver_users.writeTo("lake.silver.users").overwritePartitions()
```

> **Пояснение:** в Spark 4 включён режим ANSI, и `cast('' as bigint)` падает с ошибкой. Для URL вроде `/home` регулярное выражение возвращает пустую строку, поэтому мы пишем `try_cast`: он даёт `NULL`, и строки отбрасываются фильтром.

Запись идёт методом `overwritePartitions()`: он заменяет только те `partition`, в которых данные изменились, а не всю таблицу. Для больших таблиц это эффективнее полной перезаписи, а история и метаданные Iceberg сохраняются. Заодно запуск становится идемпотентным: повторный запуск даёт тот же результат.

![Сравнение overwrite и overwritePartitions: полная замена таблицы и замена только изменённых partition](/assets/practical-data-engineering-with-apache-projects/ch03-overwrite-partitions.png)

Сверху `overwrite` заменяет все `partition`, снизу `overwritePartitions` — только затронутые.

В итоге в слое `silver` четыре таблицы: `users` (с `valid_email` и `full_name`), `items` (цена проверена, категории единые), `purchases_enriched` и `pageviews_by_items`.

## Проверка silver

Автор показывает два способа. Первый — ноутбук Spark: `SHOW TABLES IN silver`, `SELECT ... LIMIT 10`, `COUNT(*)` и `DESCRIBE TABLE`. Второй — командная строка PyIceberg (`pyiceberg list`, `pyiceberg describe`): она показывает версию формата, `partition` и историю схемы.

Что проверять:

- число записей соответствует ожиданиям;
- `valid_email` и `full_name` в `silver.users` заполнены;
- соединения дали нужную денормализованную структуру;
- в `silver.pageviews_by_items` из URL извлечены `page` и `item_id`.

На наших данных результат такой. Просмотры `/home` и `/cart` ушли в фильтр, поэтому из 300 событий осталось 248. Для 11 из них товара нет в каталоге: адрес вида `/products/999`.

```text
silver.users: 200 строк
silver.items: 50 строк
silver.purchases_enriched: 1000 строк
silver.pageviews_by_items: 248 строк
valid_email: NULL 11, false 8, true 181
```

> **Пояснение:** `PyIceberg` в нашем стенде нет. Те же сведения даёт Spark: системные таблицы `.partitions` и `.snapshots`. Для `silver.purchases_enriched` по `partition` видно пять дней по 200 записей. У `silver.users` после двух запусков два `snapshot` с операцией `overwrite`, а число строк осталось 200.

## Итоги главы

- Данные из источников попадают в `lakehouse` по схеме `medallion architecture`: `bronze` хранит сырое, `silver` — проверенное, `gold` — готовое для бизнеса.
- Слои дают понятный `lineage`, постепенный рост качества, быстрые запросы и простое восстановление.
- Для заданий `ETL` создают отдельного пользователя только для чтения: так меньше риска при утечке пароля и ошибке в коде.
- Таблицы `bronze` повторяют источник один к одному, `partition` выбирают под частые фильтры, а `format-version = 2` нужен для удаления строк и изменения схемы.
- Таблицы `silver` добавляют проверки и вычисляемые поля и заранее соединяют факты со справочниками.
- Spark читает Postgres по `JDBC`, а JSON из объектного хранилища — через `S3AFileSystem`. Типы колонок приводят явно.
- Загрузки разделены на независимые скрипты: у каждого свой владелец, их масштабируют отдельно, а ошибка одного не ломает другие.
- Метод `overwritePartitions()` заменяет только изменённые `partition`, сохраняет историю таблицы и делает запуск повторяемым.
- Результат проверяют запросами Spark SQL и метаданными Iceberg: числа строк, производные колонки, вид соединённых таблиц.

## Ключевые термины

| Термин | Значение |
|---|---|
| `ETL` | Извлечь данные, преобразовать и загрузить в хранилище |
| `medallion architecture` | Три слоя таблиц по качеству данных: `bronze`, `silver`, `gold` |
| слой `bronze` | Сырые данные, копия источника |
| слой `silver` | Очищенные, проверенные и обогащённые данные |
| слой `gold` | Агрегаты и модели для отчётов |
| `namespace` | Логическая группа таблиц Iceberg, в Spark это база данных |
| `lineage` | Путь данных от источника до таблицы |
| `JDBC` | Стандартный способ читать реляционную базу из Spark |
| `SparkSession` | Точка входа в Spark: из неё читают и пишут данные |
| `partition` | Часть таблицы, которую можно читать или заменять отдельно |
| `overwritePartitions` | Запись, которая заменяет только затронутые `partition` |
| `least privilege` | Принцип минимальных прав: пользователь получает только нужные ему права |

## Что это значит на практике

- Делайте для `ETL` отдельную учётную запись с правом только на чтение источника.
- Храните `bronze` без правок: из него можно пересобрать `silver`, если найдёте ошибку в правилах очистки.
- Приводите типы колонок явно при каждой загрузке. Так схема источника не ломает таблицу Iceberg.
- Соединяйте факты со справочниками через `left join`: покупки без пары в справочнике (как наш заказ от несуществующего клиента) надо видеть, а не терять.
- Выбирайте `overwritePartitions`, когда задание перезапускают: он не создаёт дубли и не трогает другие `partition`.

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку. Здесь мы повторяем идею `silver` на маленьких таблицах, а полный `pipeline` на Spark лежит в [ch03_batch_etl.py](https://github.com/surfalytics/dataengineer_ru/blob/main/scripts/practical-de-apache-code/ch03_batch_etl.py).

### Шаг 1. Создаём bronze

```sql
CREATE OR REPLACE TABLE bronze_users AS
SELECT * FROM (VALUES
  (1, 'Anna',  'Ivanov', 'anna@example.com'),
  (2, 'Boris', 'Petrov', NULL),
  (3, 'Chen',  'Smith',  'chen-at-example.com'),
  (4, 'Dina',  'Khan',   'dina@example.org')
) t(id, first_name, last_name, email);

CREATE OR REPLACE TABLE bronze_items AS
SELECT * FROM (VALUES
  (1, 'Atlas',  'books',  12.50),
  (2, 'Robot',  'toys',   -5.00),
  (3, 'Spade',  'garden', 20.00)
) t(id, name, category, price);

CREATE OR REPLACE TABLE bronze_purchases AS
SELECT * FROM (VALUES
  (1, 1, 1, 2, 12.50),
  (2, 2, 3, 1, 20.00),
  (3, 4, 2, 3,  9.00),
  (4, 3, 1, 1, 12.50),
  (5, 9, 3, 1, 20.00)
) t(id, user_id, item_id, quantity, purchase_price);

CREATE OR REPLACE TABLE bronze_pageviews AS
SELECT * FROM (VALUES
  (1, '/products/1',   'web'),
  (2, '/home',         'web'),
  (3, '/products/3',   'mobile'),
  (4, '/products/999', 'web'),
  (1, '/products/3',   'web')
) t(user_id, url, channel);
```

### Шаг 2. Проверяем

```sql
SELECT 'users' AS tbl, count(*) AS n FROM bronze_users
UNION ALL SELECT 'items', count(*) FROM bronze_items
UNION ALL SELECT 'purchases', count(*) FROM bronze_purchases
UNION ALL SELECT 'pageviews', count(*) FROM bronze_pageviews;
```

```text
┌───────────┬───────┐
│    tbl    │   n   │
│  varchar  │ int64 │
├───────────┼───────┤
│ users     │     4 │
│ items     │     3 │
│ purchases │     5 │
│ pageviews │     5 │
└───────────┴───────┘
```

### Шаг 3. Строим silver

```sql
CREATE OR REPLACE TABLE silver_users AS
SELECT *,
       regexp_matches(email, '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$') AS valid_email,
       first_name || ' ' || last_name AS full_name
FROM bronze_users;

CREATE OR REPLACE TABLE silver_items AS
SELECT id, name, upper(category) AS category, greatest(price, 0) AS price
FROM bronze_items;

CREATE OR REPLACE TABLE silver_purchases AS
SELECT p.id, p.user_id, p.item_id, p.quantity, p.purchase_price,
       p.quantity * p.purchase_price AS total_price,
       u.email AS user_email, i.name AS item_name, i.category AS item_category
FROM bronze_purchases p
LEFT JOIN bronze_users u ON p.user_id = u.id
LEFT JOIN bronze_items i ON p.item_id = i.id;

CREATE OR REPLACE TABLE silver_pageviews AS
SELECT v.user_id,
       regexp_extract(v.url, '^/([^/]+)/\d+$', 1) AS page,
       try_cast(regexp_extract(v.url, '/(\d+)$', 1) AS BIGINT) AS item_id,
       i.name AS item_name, v.channel
FROM bronze_pageviews v
LEFT JOIN bronze_items i ON try_cast(regexp_extract(v.url, '/(\d+)$', 1) AS BIGINT) = i.id
WHERE try_cast(regexp_extract(v.url, '/(\d+)$', 1) AS BIGINT) IS NOT NULL;
```

Посмотрим на результат. У Бориса нет адреса, поэтому `valid_email` пуст (`NULL`), а у Чена адрес написан неверно.

```sql
SELECT id, full_name, valid_email FROM silver_users ORDER BY id;
```

```text
┌───────┬──────────────┬─────────────┐
│  id   │  full_name   │ valid_email │
│ int32 │   varchar    │   boolean   │
├───────┼──────────────┼─────────────┤
│     1 │ Anna Ivanov  │ true        │
│     2 │ Boris Petrov │ NULL        │
│     3 │ Chen Smith   │ false       │
│     4 │ Dina Khan    │ true        │
└───────┴──────────────┴─────────────┘
```

Отрицательная цена робота стала нулём, а категории переведены в верхний регистр.

```sql
SELECT id, name, category, price FROM silver_items ORDER BY id;
```

```text
┌───────┬─────────┬──────────┬───────────────┐
│  id   │  name   │ category │     price     │
│ int32 │ varchar │ varchar  │ decimal(12,2) │
├───────┼─────────┼──────────┼───────────────┤
│     1 │ Atlas   │ BOOKS    │         12.50 │
│     2 │ Robot   │ TOYS     │          0.00 │
│     3 │ Spade   │ GARDEN   │         20.00 │
└───────┴─────────┴──────────┴───────────────┘
```

### Задания

**Задание 1.** Найдите покупки без адреса клиента: клиента нет в `bronze_users` или у него не указан адрес.

<details>
<summary>Решение</summary>

```sql
SELECT id, user_id
FROM silver_purchases
WHERE user_email IS NULL
ORDER BY id;
```

```text
┌───────┬─────────┐
│  id   │ user_id │
│ int32 │  int32  │
├───────┼─────────┤
│     2 │       2 │
│     5 │       9 │
└───────┴─────────┘
```

Покупка 5 принадлежит несуществующему клиенту 9, а покупка 2 — Борису, у которого просто нет адреса. При этом из-за `left join` обе покупки остались в таблице.

</details>

**Задание 2.** Посчитайте выручку по категориям товаров из `silver_purchases`.

<details>
<summary>Решение</summary>

```sql
SELECT item_category, sum(total_price) AS revenue
FROM silver_purchases
GROUP BY item_category
ORDER BY revenue DESC;
```

```text
┌───────────────┬───────────────┐
│ item_category │    revenue    │
│    varchar    │ decimal(38,2) │
├───────────────┼───────────────┤
│ garden        │         40.00 │
│ books         │         37.50 │
│ toys          │         27.00 │
└───────────────┴───────────────┘
```

Категории здесь строчные, потому что `silver_purchases` взяла их из `bronze_items`. Чтобы получить верхний регистр, соединяйте с `silver_items`.

</details>

**Задание 3.** Сколько просмотров в `silver_pageviews` относятся к товарам, которых нет в каталоге?

<details>
<summary>Решение</summary>

```sql
SELECT count(*) AS views_without_item
FROM silver_pageviews
WHERE item_name IS NULL;
```

```text
┌────────────────────┐
│ views_without_item │
│       int64        │
├────────────────────┤
│                  1 │
└────────────────────┘
```

Это просмотр `/products/999`. Событие `/home` отфильтровано раньше, а товар 999 в каталоге не нашёлся.

</details>

## Вопросы для самопроверки

1. Почему в слое `bronze` данные хранят без изменений? Что вы потеряете, если чистить их при загрузке?
2. Зачем заданию `ETL` отдельный пользователь с правом только на чтение? От каких проблем это защищает?
3. Почему в скрипте загрузки типы колонок приводят явно, хотя `JDBC` их уже определил?
4. Чем `overwritePartitions()` лучше обычного `overwrite` для ежедневного пересчёта большой таблицы? Когда он не подойдёт?
5. Зачем в `silver.purchases_enriched` хранят `user_email` и `item_name`, если они есть в справочниках?
6. Что произойдёт с покупкой, если клиента нет в `users`, при `left join` и при обычном `inner join`?

Предыдущая: [Строим lakehouse](/book-summaries/engineering/practical-data-engineering-with-apache-projects/02-data-lakehouse/). Следующая: [Визуализация в Superset](/book-summaries/engineering/practical-data-engineering-with-apache-projects/04-superset/).
