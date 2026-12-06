---
title: "Practical Data Engineering with Apache Projects, глава 6: CDC на Kafka и Debezium"
head:
  - tag: title
    content: "Как работает CDC: Debezium и Kafka Connect | Инжиниринг Данных"
description: "Конспект главы 6 Practical Data Engineering with Apache Projects на русском. CDC, Debezium, Kafka Connect, SMT, sink в OpenSearch, проверка цепочки."
sidebar:
  order: 6
  label: "6. CDC на Kafka и Debezium"
tags:
  - books
  - kafka
  - debezium
  - cdc
---

**Главная мысль:** если остатки на сайте обновляются раз в несколько часов, клиенты заказывают то, чего уже нет. Debezium читает изменения таблицы Postgres из журнала базы и отправляет их в Kafka как события, а Kafka Connect переносит события в OpenSearch. Копия данных обновляется почти сразу.

## О чём глава

Глава продолжает историю OneShop. В [предыдущей главе](/book-summaries/engineering/practical-data-engineering-with-apache-projects/05-airflow/) команда запускала batch-задачи по расписанию. Но остатки обновляются пачками, и клиент заказывает уже распроданный товар. Поэтому инженер Алекс предлагает обновлять остатки сразу.

Темы главы: Kafka и Kafka Connect, `CDC` и Debezium, `source connector` и `snapshot`, преобразования `SMT`, `sink connector` в OpenSearch и проверка цепочки.

![Схема CDC pipeline: Postgres, Debezium, Kafka topic, OpenSearch sink и индекс OpenSearch](/assets/practical-data-engineering-with-apache-projects/ch06-cdc-pipeline.png)

Изменение попадает из Postgres в `WAL`, Debezium превращает его в событие, Kafka хранит событие, а `sink connector` обновляет документ в OpenSearch.

## Потоковая обработка, Kafka и Kafka Connect

При batch-обработке данные копятся и обрабатываются большими кусками по расписанию. При потоковой обработке (`stream`) каждое событие обрабатывается сразу. Так задержка ниже, а это нужно для обнаружения мошенничества, `real-time` аналитики и мониторинга.
Kafka — распределённая платформа для потоков событий, её создали в LinkedIn. Автор называет Kafka стандартом де-факто и пишет, что она выдерживает триллионы событий в день. Основные понятия:

- `topic` — именованный канал, где хранятся однотипные события;
- `producer` — приложение, которое пишет события в `topic`;
- `consumer` — приложение, которое читает события из `topic`;
- `broker` — сервер кластера, на котором лежат события.

`Kafka Connect` — это фреймворк, который переносит данные между Kafka и другими системами без своего кода. Коннектор (`connector`) бывает двух видов: `source connector` загружает данные в Kafka, `sink connector` выгружает их из Kafka. По пути сообщения правят с помощью `SMT` (`Single Message Transforms`): это небольшие шаги, которые меняют каждое сообщение.

## CDC и Debezium

`CDC` (`change data capture`) — это подход, при котором изменения в базе замечают у источника и почти сразу передают другим системам. Таблицы при этом не сканируют целиком, а читают журнал транзакций: вставки, обновления и удаления. Для каждого изменения фиксируют тип операции, новые данные, время и служебные сведения.

![Сравнение опроса таблицы по расписанию и CDC по журналу базы](/assets/practical-data-engineering-with-apache-projects/ch06-polling-vs-cdc.png)

Debezium — открытая платформа, которая превращает базы данных в потоки событий. Она построена на Kafka и работает с PostgreSQL, MySQL, MongoDB и другими базами. При этом, по словам автора, Debezium справляется со сменой схемы, большими транзакциями и сбоями. В OneShop он следит за таблицей остатков: как только число изменилось в Postgres, событие сразу уходит в Kafka.

> **Пояснение:** журнал Postgres называется `WAL` (`write-ahead log`). Через `logical decoding` Postgres отдаёт из него изменения строк. Debezium подключается через `replication slot`: слот отмечает, до какого места журнал прочитан. Какие таблицы отдавать, задаёт `publication`.

## Стенд из книги

`docker compose` поднимает Postgres, Kafka из одного `broker`, `Kafka Connect` с коннекторами Debezium и OpenSearch, OpenSearch и Redpanda Console (веб-интерфейс для сообщений). Скрипт `items-loadgen` заполняет таблицу тысячей случайных товаров. Автор предупреждает, что в продакшене сервисов должно быть несколько.

Таблица `items` взята из схемы `oneshop` ([глава 3](/book-summaries/engineering/practical-data-engineering-with-apache-projects/03-batch-etl-spark/)). Главная колонка — `inventory`, остаток товара.

## Поток изменений: source connector

Поток изменений создаёт один запрос к REST API `Kafka Connect`: в нём лежит конфигурация коннектора Debezium.

```json
{
  "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
  "database.hostname": "postgres", "database.port": "5432",
  "database.user": "postgres", "database.password": "postgres", "database.dbname": "ch06",
  "table.include.list": "public.items",
  "topic.prefix": "ch06raw",
  "plugin.name": "pgoutput",
  "slot.name": "ch06_raw_slot",
  "publication.name": "ch06_raw_pub",
  "decimal.handling.mode": "double",
  "key.converter": "org.apache.kafka.connect.json.JsonConverter",
  "value.converter": "org.apache.kafka.connect.json.JsonConverter"
}
```

Ключевые параметры:

- `table.include.list` — какие таблицы отслеживать. Здесь только `public.items`.
- `plugin.name = pgoutput` — встроенный плагин логической репликации Postgres, быстрее и надёжнее старых способов.
- `decimal.handling.mode = double` — без него `price` приходит не числом, а строкой из случайных символов.

Debezium сам создаёт `topic` и составляет его имя из префикса, схемы и таблицы. В книге это `dbz.public.items`. Конфигурация выше взята из нашего стенда, и префикс в ней другой, но дальше на странице используем имя из книги.

При первом запуске коннектор делает начальный `snapshot`: читает всю таблицу и кладёт её в `topic`. Поэтому сначала там появляются все 1000 строк. После этого Debezium переходит в режим streaming и публикует только новые изменения. Все эти сообщения удобно смотреть в Redpanda Console.

![Порядок событий в topic: сначала snapshot, затем изменения из WAL](/assets/practical-data-engineering-with-apache-projects/ch06-snapshot-streaming.png)

На схеме журнал `topic` идёт слева направо. Сначала лежат строки `snapshot`, потом события из `WAL`.

## Структура события и SMT

Каждое сообщение — это событие изменения в конверте Debezium. В нём пять частей:

- `before` — строка до изменения;
- `after` — строка после изменения;
- `source` — версия, база, таблица, номер транзакции и `lsn` (позиция в `WAL`);
- `op` — тип операции: `r` (чтение при `snapshot`), `c` (вставка), `u` (обновление), `d` (удаление);
- `ts_ms` — время события.

> **Пояснение:** в нашем запуске `before` при `u` пустой: Postgres по умолчанию пишет в `WAL` только ключ старой строки. Чтобы `before` содержал всю строку, нужен `REPLICA IDENTITY FULL`.

Для OpenSearch конверт избыточен: нужна плоская запись товара. Её даёт цепочка из двух `SMT`:

- `unwrap` (`ExtractNewRecordState`) оставляет только состояние `after`;
- `extractKey` (`ExtractField$Key`) берёт поле `id` как ключ сообщения. Ключ сохраняет порядок событий одной строки.

Две настройки убирают лишнее: `schemas.enable = false` убирает описание схемы из ключа и значения каждого сообщения, а `include.schema.changes = false` не создаёт `topic` для изменений схемы.

![Конверт события Debezium превращается в плоское значение, а ключ в число](/assets/practical-data-engineering-with-apache-projects/ch06-envelope-smt.png)

Менять работающий коннектор автор не советует: в `topic` смешаются два формата. Поэтому он перезапускает стенд с нуля.

> **Пояснение:** `unwrap` по умолчанию выбрасывает событие удаления, и документ остаётся в индексе. Настройка `delete.tombstone.handling.mode = tombstone` превращает удаление в `tombstone`: по нему sink удаляет документ.

## Sink в OpenSearch

OpenSearch — открытый поисковый движок, форк Elasticsearch, с полнотекстовым поиском. Коннектор для Kafka к нему разработала Aiven, и он уже стоит в контейнере `connect`. Конфигурацию ниже мы не запускали: в нашем стенде для проверки кода нет OpenSearch (в стенде книги он есть).

```json
{
  "connector.class": "io.aiven.kafka.connect.opensearch.OpensearchSinkConnector",
  "tasks.max": "1",
  "topics": "dbz.public.items",
  "connection.url": "http://opensearch:9200",
  "key.ignore": false,
  "schema.ignore": true,
  "key.converter": "org.apache.kafka.connect.json.JsonConverter",
  "value.converter": "org.apache.kafka.connect.json.JsonConverter",
  "key.converter.schemas.enable": "false",
  "value.converter.schemas.enable": "false"
}
```

Главное здесь: `key.ignore = false` берёт ключ сообщения как ID документа, а `schema.ignore = true` говорит, что сообщения идут в JSON без схемы. Индекс в OpenSearch называется так же, как `topic`. ID документа равен `id` строки, поэтому обновление меняет документ и не создаёт дубликат.

## Проверяем цепочку от начала до конца

Автор берёт товар `id = 100`: остаток в Postgres и в документе OpenSearch одинаков (4855). После `UPDATE items SET inventory = inventory - 1 WHERE id = 100` документ показывает уже 4854. В итоге изменение прошло путь Postgres, Kafka, OpenSearch без ручной работы.

## Итоги главы

- Изменения таблицы `items` идут из Postgres через Debezium и Kafka в OpenSearch: это первый потоковый pipeline книги.
- `CDC` читает журнал базы, а не сканирует таблицы, поэтому замечает вставки, обновления и удаления сразу.
- Конверт события хранит `before`, `after`, `source` и `op`. `SMT` делают из него плоскую запись, а ключом становится `id`.
- Выгоды для OneShop: остатки обновляются мгновенно, а поисковые запросы идут в OpenSearch и не нагружают основную базу. В продакшене ещё нужны смена схемы, обработка ошибок, мониторинг и безопасность.

В [следующей главе](/book-summaries/engineering/practical-data-engineering-with-apache-projects/07-clickhouse-dashboard/) этот pipeline дополнит дашборд аналитики.

## Ключевые термины

| Термин | Значение |
|---|---|
| `CDC` | Чтение изменений из журнала базы |
| Debezium | Инструмент `CDC`, который пишет изменения в Kafka |
| `source connector` / `sink connector` | Коннектор читает из системы в Kafka или пишет из Kafka в систему |
| `SMT` | Шаг в `Kafka Connect`, который меняет сообщение |
| `snapshot` (начальный) | Первое чтение таблицы |
| `tombstone` | Сообщение с ключом и пустым значением: строку удалили |

## Что это значит на практике

- Для данных, которые удаляются, берите `CDC`, а не опрос по `updated_at`: опрос не видит удалений.
- Ненужный `replication slot` держит `WAL` и растит диск. Удаляйте слот вместе с коннектором.
- Проверьте `REPLICA IDENTITY` заранее: от неё зависит, что лежит в `before`.
- Чтобы sink узнал об удалении, настройте `tombstone` у `unwrap`.

## Практика: Debezium в Docker

В нашем стенде нет OpenSearch, поэтому вместо `sink connector` скрипт применяет события к словарю «ключ и документ». Событие с тем же ключом заменяет документ, а событие удаления стирает его. Так же работает OpenSearch sink. Скрипты `ch06_raw_events.py` и `ch06_smt_unwrap.py` лежат в `scripts/practical-de-apache-code/`.

```sql
-- Postgres, база ch06
DO $$ BEGIN
  PERFORM pg_drop_replication_slot(slot_name) FROM pg_replication_slots WHERE slot_name = 'ch06_demo_slot';
END $$;
DROP TABLE IF EXISTS items;
CREATE TABLE items (
    id serial PRIMARY KEY,
    name varchar(100),
    category varchar(100),
    price numeric(7,2),
    inventory int
);
INSERT INTO items (id, name, category, price, inventory)
SELECT i, 'item-' || i, (array['gadgets','widgets','doodads','clearance'])[1 + i % 4],
       round((10 + (i * 37) % 490) + 0.99, 2), 100 + (i * 53) % 900
FROM generate_series(1, 1000) i;

SELECT count(*) AS rows, sum(inventory) AS total FROM items;
SHOW wal_level;
SELECT relreplident FROM pg_class WHERE relname = 'items';
```

```text
 rows | total  
------+--------
 1000 | 547200
(1 row)

 wal_level 
-----------
 logical
(1 row)

 relreplident 
--------------
 d
(1 row)
```

`wal_level = logical` нужен для `CDC`. Значение `d` в `relreplident` — это `replica identity` по умолчанию. Теперь создадим слот с плагином `test_decoding`, изменим две строки и прочитаем их через `logical decoding`.

```sql
-- Postgres, база ch06
SELECT slot_name FROM pg_create_logical_replication_slot('ch06_demo_slot', 'test_decoding');
UPDATE items SET inventory = inventory - 1 WHERE id = 100;
DELETE FROM items WHERE id = 1000;
SELECT substring(data FROM '^table public.items: (\w+)') AS op,
       substring(data FROM 'id\[integer\]:(\d+)') AS id,
       substring(data FROM 'inventory\[integer\]:(\d+)') AS inventory
FROM pg_logical_slot_get_changes('ch06_demo_slot', NULL, NULL)
WHERE data LIKE 'table%';
DO $$ BEGIN PERFORM pg_drop_replication_slot('ch06_demo_slot'); END $$;
```

```text
   slot_name    
----------------
 ch06_demo_slot
(1 row)

   op   |  id  | inventory 
--------+------+-----------
 UPDATE | 100  | 899
 DELETE | 1000 | 
(2 rows)
```

Debezium читает тот же журнал. Результат `ch06_raw_events.py`:

| Шаг | Что видим в `topic` |
|---|---|
| `snapshot` | 1000 событий, все с `op = r` |
| `UPDATE`, `id = 100` | `op = u`, `before = null`, остаток 899 |
| `INSERT`, `id = 1001` | `op = c` |
| `DELETE`, `id = 1000` | `op = d`, в `before` только `id`, затем `tombstone` |
| `REPLICA IDENTITY FULL`, `UPDATE` для `id = 101` | `before.inventory = 953`, `after.inventory = 952` |

Результат `ch06_smt_unwrap.py`: два коннектора с разной обработкой удалений читают одну таблицу. Скрипт в роли sink применяет события каждого коннектора к своему индексу.

| Настройка `unwrap` | Документов в индексе | Строк в Postgres | Лишние документы |
|---|---|---|---|
| По умолчанию | 1001 | 1000 | `id = 1000` |
| С `tombstone` | 1000 | 1000 | нет |

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку. В них мы проигрываем журнал изменений в текущее состояние, как sink.

### Шаг 1. Создаём журнал изменений

```sql
CREATE OR REPLACE TABLE changes AS
SELECT * FROM (VALUES
    (1,  'r', 1, 100),
    (2,  'r', 2,  50),
    (3,  'r', 3,   7),
    (4,  'u', 1,  99),
    (5,  'u', 3,   6),
    (6,  'u', 3,   5),
    (7,  'c', 4,  20),
    (8,  'd', 2, NULL),
    (9,  'u', 1,  98),
    (10, 'u', 3,   4)
) AS t(lsn, op, id, inventory);
```

### Шаг 2. Проверяем

```sql
SELECT op, count(*) AS events FROM changes GROUP BY op ORDER BY op;
```

```text
┌─────────┬────────┐
│   op    │ events │
│ varchar │ int64  │
├─────────┼────────┤
│ c       │      1 │
│ d       │      1 │
│ r       │      3 │
│ u       │      5 │
└─────────┴────────┘
```

### Шаг 3. Текущее состояние

Для каждого `id` берём последнее событие и отбрасываем удалённые.

```sql
CREATE OR REPLACE TABLE items_now AS
SELECT id, inventory
FROM (
    SELECT *, row_number() OVER (PARTITION BY id ORDER BY lsn DESC) AS rn
    FROM changes
)
WHERE rn = 1 AND op <> 'd';

SELECT * FROM items_now ORDER BY id;
```

```text
┌───────┬───────────┐
│  id   │ inventory │
│ int32 │   int32   │
├───────┼───────────┤
│     1 │        98 │
│     3 │         4 │
│     4 │        20 │
└───────┴───────────┘
```

### Задания

**Задание 1.** Сколько раз менялся каждый товар и каким был первый и последний остаток? Опрос увидел бы только последнее значение.

<details><summary>Решение</summary>

```sql
SELECT id, count(*) AS updates, min_by(inventory, lsn) AS first_value, max_by(inventory, lsn) AS last_value
FROM changes
WHERE op = 'u'
GROUP BY id
ORDER BY id;
```

```text
┌───────┬─────────┬─────────────┬────────────┐
│  id   │ updates │ first_value │ last_value │
│ int32 │  int64  │    int32    │   int32    │
├───────┼─────────┼─────────────┼────────────┤
│     1 │       2 │          99 │         98 │
│     3 │       3 │           6 │          4 │
└───────┴─────────┴─────────────┴────────────┘
```

Журнал хранит все промежуточные значения.

</details>

**Задание 2.** Какие товары удалили? Опрос по `updated_at` их бы не нашёл.

<details><summary>Решение</summary>

```sql
SELECT DISTINCT id
FROM changes
WHERE op = 'd'
  AND id NOT IN (SELECT id FROM items_now);
```

```text
┌───────┐
│  id   │
│ int32 │
├───────┤
│     2 │
└───────┘
```

Удаление остаётся в журнале как событие `d`.

</details>

## Вопросы для самопроверки

1. Почему опрос таблицы по расписанию не подходит для остатков, а `CDC` подходит?
2. Зачем Debezium нужны `WAL` и `replication slot`?
3. Зачем коннектор делает `snapshot` и чем его события отличаются от остальных?
4. Что делают `unwrap` и `extractKey` и почему ключ важен для sink?
5. Что будет с документом в индексе, если строку удалили, а `unwrap` работает по умолчанию?

Предыдущая: [Оркестрация в Airflow](/book-summaries/engineering/practical-data-engineering-with-apache-projects/05-airflow/). Следующая: [Дашборд реального времени на ClickHouse](/book-summaries/engineering/practical-data-engineering-with-apache-projects/07-clickhouse-dashboard/).
