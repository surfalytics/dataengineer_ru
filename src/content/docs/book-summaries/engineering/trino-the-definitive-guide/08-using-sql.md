---
title: "Trino: The Definitive Guide, глава 8: SQL в Trino"
head:
  - tag: title
    content: "SQL в Trino: DDL, типы данных, SELECT, подзапросы | Инжиниринг Данных"
description: "Конспект главы 8 Trino: The Definitive Guide на русском. Команды SHOW и EXPLAIN, system и information_schema, таблицы, представления, типы данных, SELECT, подзапросы."
sidebar:
  order: 8
  label: "8. SQL в Trino"
tags:
  - books
  - trino
  - sql
---

**Главная мысль:** Trino понимает стандартный SQL: DDL для `schema`, таблиц и представлений, богатые типы данных и полный `SELECT`. Но всё, что Trino делает с данными, зависит от `connector`. Если источник не умеет `DELETE` или `CREATE VIEW`, Trino тоже не сможет.

## О чём глава

В [главе 6](/book-summaries/engineering/trino-the-definitive-guide/06-connectors/) вы узнали, что через `connector` Trino читает много источников. Теперь автор разбирает сам SQL. Это обзор возможностей Trino, а не справочник по SQL. Операторы и функции вынесены в [главу 9](/book-summaries/engineering/trino-the-definitive-guide/09-advanced-sql/).

Темы: служебные команды и системные таблицы, `catalog` и `schema`, таблицы и `CTAS`, представления, `session property`, типы данных и `SELECT` с подзапросами.

![Имя таблицы в Trino: catalog, schema, table и источник метаданных](/assets/trino-the-definitive-guide/ch08-name-hierarchy.png)

Схема показывает, как строится полное имя таблицы и откуда `catalog` берёт метаданные: их отдаёт `connector`, а не сам Trino.

### Влияние connector

Любая операция проходит через `connector`. Если он не поддерживает `DELETE`, запрос с `DELETE` упадёт. Кроме того, подключение к источнику обычно идёт от имени конкретного пользователя. Его права остаются в силе: пользователь с правом только на чтение не сможет ни удалить, ни записать данные.

## Служебные команды Trino

Прежде чем писать запросы, нужно узнать, какие данные есть, где они лежат и какого типа. Для этого служат команды, которые читают метаданные. Они работают как обычный SQL.

| Команда | Что делает |
|---|---|
| `SHOW CATALOGS [LIKE ...]` | список `catalog` |
| `SHOW SCHEMAS [FROM catalog]` | список `schema` в `catalog` |
| `SHOW TABLES [FROM schema]` | список таблиц |
| `SHOW FUNCTIONS` | список функций SQL |
| `SHOW COLUMNS FROM table` или `DESCRIBE table` | столбцы, типы и атрибуты |
| `USE catalog.schema` | задаёт `catalog` и `schema` по умолчанию |
| `SHOW STATS FOR table` | статистика таблицы: размер и число значений |
| `EXPLAIN query` | план запроса (`query plan`) по шагам |

Если значения по умолчанию не заданы через `USE`, в частях `FROM` и `FOR` этих команд пишите полное имя. Фильтр `LIKE` работает как обычный `LIKE` в SQL.

```sql
SHOW SCHEMAS FROM tpch LIKE '%3%';
DESCRIBE tpch.tiny.nation;
SHOW STATS FOR tpch.tiny.nation;
```

```text
 Schema
---------
 sf300
 sf3000
 sf30000
(3 rows)
  Column   |     Type     | Extra | Comment
-----------+--------------+-------+---------
 nationkey | bigint       |       |
 name      | varchar(25)  |       |
 regionkey | bigint       |       |
 comment   | varchar(152) |       |
(4 rows)
 column_name | data_size | distinct_values_count | nulls_fraction | row_count | low_value | high_value
-------------+-----------+-----------------------+----------------+-----------+-----------+------------
 nationkey   |      NULL |                  25.0 |            0.0 |      NULL | 0         | 24
 name        |     177.0 |                  25.0 |            0.0 |      NULL | NULL      | NULL
 regionkey   |      NULL |                   5.0 |            0.0 |      NULL | 0         | 4
 comment     |    1857.0 |                  25.0 |            0.0 |      NULL | NULL      | NULL
 NULL        |      NULL |                  NULL |           NULL |      25.0 | NULL      | NULL
(5 rows)
```

`EXPLAIN` умеет больше, чем в таблице. Параметр `FORMAT` выбирает `TEXT`, `GRAPHVIZ` или `JSON`. Параметр `TYPE` выбирает `LOGICAL`, `DISTRIBUTED`, `IO` или `VALIDATE`. Планы помогают настраивать скорость и понимать, что Trino сделает с запросом. Подробнее об этом в [главе 4](/book-summaries/engineering/trino-the-definitive-guide/04-architecture/) и [главе 12](/book-summaries/engineering/trino-the-definitive-guide/12-trino-in-production/).

```sql
EXPLAIN
SELECT name FROM tpch.tiny.region;
```

```text
                               Query Plan
-------------------------------------------------------------------------
 Trino version: 484
 Fragment 0 [SOURCE]
     Output layout: [name]
     Output partitioning: SINGLE []
     Output[columnNames = [name]]
     │   Layout: [name:varchar(25)]
     │   Estimates: {rows: 5 (59B), cpu: 0, memory: 0B, network: 0B}
     └─ TableScan[table = tpch:tiny:region]
            Layout: [name:varchar(25)]
            Estimates: {rows: 5 (59B), cpu: 59, memory: 0B, network: 0B}
            name := tpch:name


(1 row)
```

Самый простой случай `EXPLAIN` — проверка синтаксиса. Запрос не выполняется, Trino только разбирает его.

```sql
EXPLAIN (TYPE VALIDATE)
SELECT name FROM tpch.tiny.region;
```

```text
 Valid
-------
 true
(1 row)
```

## Системные таблицы

`Catalog` `system` не нужно настраивать файлом: он есть всегда. В нём лежат данные о самом Trino, то есть о работе сервера, его узлах и `catalog`.

```sql
SHOW SCHEMAS FROM system;
SELECT coordinator, state FROM system.runtime.nodes;
SELECT count(*) > 0 AS has_queries FROM system.runtime.queries;
```

```text
       Schema
--------------------
 information_schema
 jdbc
 metadata
 runtime
(4 rows)
 coordinator | state
-------------+--------
 true        | active
(1 row)
 has_queries
-------------
 true
(1 row)
```

Для настройки запросов полезнее всего две таблицы. `system.runtime.queries` хранит текущие и прошлые запросы: состояние, пользователя, текст, время ожидания и планирования, код ошибки. `system.runtime.tasks` показывает работу на уровне `task`: число `split`, время CPU, прочитанные байты и строки.

Вот типичные запросы к ним:

```sql
-- не запускается: на пустом сервере нет упавших запросов
SELECT * FROM system.runtime.queries WHERE state = 'FAILED';
SELECT * FROM system.runtime.queries WHERE state = 'RUNNING';
```

Запущенный запрос можно остановить процедурой по его `query_id`:

```sql
-- не запускается: нужен реальный query_id
CALL system.runtime.kill_query(query_id => 'QUERY_ID', message => 'Killed');
```

Отдельные `connector` тоже добавляют системные таблицы о своём источнике. Например, `Hive connector` показывает в `datalake.system` данные о `partition`.

## Catalog

`catalog` — это источник данных, который настроен файлом свойств (`catalog properties`) и использует `connector`. Он содержит одну или несколько `schema`. Один и тот же `connector` можно подключить несколько раз: например, два `catalog` для двух баз PostgreSQL на одном сервере. Каждый запрос идёт к одному или нескольким `catalog`.

Полное имя таблицы всегда начинается с `catalog`: `datalake.test_data.test` — это таблица `test` в `schema` `test_data` в `catalog` `datalake`. Какой `connector` стоит под ним, пользователь почти не видит.

```sql
SHOW CATALOGS;
SELECT catalog_name, connector_name
FROM system.metadata.catalogs
ORDER BY catalog_name;
```

```text
 Catalog
---------
 jmx
 memory
 system
 tpcds
 tpch
(5 rows)
 catalog_name | connector_name
--------------+----------------
 jmx          | jmx
 memory       | memory
 system       | system
 tpcds        | tpcds
 tpch         | tpch
(5 rows)
```

Чтобы узнать `connector` у `catalog`, читайте `system.metadata.catalogs`. Сам Trino не хранит ни `catalog`, ни `schema`, ни таблицы: у него нет постоянного хранилища. Информацию отдаёт `connector`. Обычно он берёт её из базы, из отдельного metastore или из своей настройки.

## Schema

`schema` — это второй уровень имени: способ группировать таблицы, представления и другие объекты. Вместе `catalog` и `schema` задают набор таблиц, к которому можно обращаться. Как `schema` отображается на источник, решает `connector`. В PostgreSQL это та же `schema`. В `Hive connector` база Hive становится `schema` Trino.

Обычно `schema` уже есть при настройке `catalog`, но Trino умеет их создавать и менять. Предложение `WITH` задаёт свойства: для Hive `CREATE SCHEMA` создаёт базу, и можно задать другое расположение базы вместо пути по умолчанию из `hive.metastore.warehouse.dir`.

```sql
-- не запускается: нужен Hive connector и бакет S3
CREATE SCHEMA datalake.web
WITH (location = 's3://example-org/web/');
```

Список свойств `schema` хранит `system.metadata.schema_properties`. Есть также `ALTER SCHEMA ... RENAME TO` и `DROP SCHEMA [IF EXISTS]`. Перед удалением `schema` нужно удалить её таблицы: `CASCADE` в книге не поддерживался.

```sql
DROP SCHEMA IF EXISTS memory.ch08 CASCADE;
CREATE SCHEMA memory.ch08;
SHOW SCHEMAS FROM memory LIKE 'ch08%';
ALTER SCHEMA memory.ch08 RENAME TO ch08_tmp;
SHOW SCHEMAS FROM memory LIKE 'ch08%';
DROP SCHEMA memory.ch08_tmp;
CREATE SCHEMA memory.ch08;
DROP SCHEMA IF EXISTS memory.ch08_x;
CREATE SCHEMA memory.ch08_x;
CREATE TABLE memory.ch08_x.t (a int);
DROP SCHEMA memory.ch08_x CASCADE;
SHOW SCHEMAS FROM memory LIKE 'ch08%';
```

```text
DROP SCHEMA
CREATE SCHEMA
 Schema
--------
 ch08
(1 row)
RENAME SCHEMA
  Schema
----------
 ch08_tmp
(1 row)
DROP SCHEMA
CREATE SCHEMA
DROP SCHEMA
CREATE SCHEMA
CREATE TABLE
DROP SCHEMA
 Schema
--------
 ch08
(1 row)
```

> **Пояснение:** в Trino 484 `DROP SCHEMA ... CASCADE` уже работает, как видно выше. В книге (около версии 413) его не было.

## Information schema

`information_schema` — часть стандарта SQL: набор представлений о `schema`, таблицах, столбцах и других объектах. У каждого `catalog` она своя. Команды `SHOW TABLES` и `SHOW SCHEMAS` — это сокращения запросов к ней. BI-инструменты зависят от неё: они читают её, чтобы узнать, какие объекты есть.

В книге в ней девять представлений, одинаковых для всех `connector`. Если `connector` не поддерживает функцию (например, роли), запрос вернёт ошибку «не поддерживается».

```sql
SHOW TABLES FROM tpch.information_schema;
SELECT table_name, column_name, data_type
FROM tpch.information_schema.columns
WHERE table_schema = 'tiny' AND table_name = 'nation'
ORDER BY ordinal_position;
```

```text
      Table
------------------
 applicable_roles
 columns
 enabled_roles
 roles
 schemata
 table_privileges
 tables
 views
(8 rows)
 table_name | column_name |  data_type
------------+-------------+--------------
 nation     | nationkey   | bigint
 nation     | name        | varchar(25)
 nation     | regionkey   | bigint
 nation     | comment     | varchar(152)
(4 rows)
```

> **Пояснение:** в Trino 484 представлений восемь: `role_authorization_descriptors` в списке нет.

## Таблицы

Таблица — это неупорядоченный набор строк с именованными столбцами и типами. Как исходные данные становятся таблицей, определяет `catalog`. PostgreSQL отображается почти один к одному, различаются обычно только типы. Для систем без понятия таблицы нужна изобретательность: `Kafka connector` показывает каждый `topic` как таблицу.

Обращаются к таблице по полному имени `catalog.schema.table`. Синтаксис `CREATE TABLE` знаком из SQL. Особенность Trino — `WITH`. Hive расширил SQL своими словами (`STORED AS`, `LOCATION`). Это нарушает идею Trino держаться стандарта и сильно усложняет поддержку многих `connector`, поэтому такие вещи вынесли в свойства таблиц и столбцов через `WITH`.

После `CREATE TABLE` данные добавляет стандартный `INSERT INTO`. Если данные уже есть в другом запросе, вставляют результат `SELECT`. Если таблицы ещё нет, используют `CTAS` — `CREATE TABLE AS SELECT`. Такой `SELECT` может содержать условия и любые другие свои возможности.

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch08;
DROP TABLE IF EXISTS memory.ch08.page_views;
CREATE TABLE memory.ch08.page_views (
  view_time timestamp,
  user_id bigint,
  page_url varchar,
  country varchar
);
INSERT INTO memory.ch08.page_views VALUES
  (TIMESTAMP '2026-01-26 20:40:15', 2, 'https://a.example/', 'US'),
  (TIMESTAMP '2026-01-26 20:41:01', 3, 'https://a.example/x', 'US'),
  (TIMESTAMP '2026-01-27 09:00:00', 2, 'https://a.example/', 'DE');
SELECT count(*) AS n FROM memory.ch08.page_views;
SHOW CREATE TABLE memory.ch08.page_views;
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE
INSERT: 3 rows
 n
---
 3
(1 row)
             Create Table
---------------------------------------
 CREATE TABLE memory.ch08.page_views (
    view_time timestamp(3),
    user_id bigint,
    page_url varchar,
    country varchar
 )
(1 row)
```

### Свойства таблиц и столбцов

В Hive формат и расположение задают словами `STORED AS ORC` и `LOCATION`. В Trino для этого есть свойства `format` и `external_location`. Пример ниже создаёт такую же `external table`, но через свойства Trino.

```sql
-- не запускается: нужен Hive connector и S3
CREATE TABLE datalake.web.page_views (
  view_time timestamp, user_id bigint, page_url varchar,
  view_date date, country varchar
)
WITH (
  format = 'ORC',
  external_location = 's3://example-org/web/page_views'
);
```

Список свойств даёт `system.metadata.table_properties`, а для столбцов — `system.metadata.column_properties`.

### Копия таблицы

Предложение `LIKE` создаёт таблицу с теми же столбцами. Свойства таблицы и столбцов по умолчанию не копируются. Так как свойства в Trino важны, автор советует писать `INCLUDING PROPERTIES`. Копия удобна, когда Trino преобразует данные и пишет их в новую таблицу. Итог проверяют командой `SHOW CREATE TABLE`.

### Таблица из результата запроса

`CTAS` берёт определения столбцов из результата `SELECT`. Так делают временные таблицы или таблицы-результаты преобразований. Получается, что Trino выполняет `ETL` внутри одного `catalog` или между разными источниками. Например, автор переливает текстовые данные без секций в таблицу ORC с `partition`. Автор приводит и таблицу сессий: оконная функция (`window function`) `lag` находит паузы дольше 30 секунд, а `sum` нумерует сессии.

Если нужна только структура, в конце `CTAS` добавьте `WITH NO DATA`.

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch08;
DROP TABLE IF EXISTS memory.ch08.page_views;
CREATE TABLE memory.ch08.page_views (user_id bigint, page_url varchar, country varchar);
INSERT INTO memory.ch08.page_views VALUES (2, 'https://a.example/', 'US'), (3, 'https://a.example/x', 'US'), (2, 'https://a.example/', 'DE');
DROP TABLE IF EXISTS memory.ch08.views_copy;
CREATE TABLE memory.ch08.views_copy (
  comment varchar,
  LIKE memory.ch08.page_views INCLUDING PROPERTIES
);
DESCRIBE memory.ch08.views_copy;
DROP TABLE IF EXISTS memory.ch08.views_by_country;
CREATE TABLE memory.ch08.views_by_country AS
SELECT country, count(*) AS views
FROM memory.ch08.page_views
GROUP BY country;
SELECT * FROM memory.ch08.views_by_country ORDER BY country;
DROP TABLE IF EXISTS memory.ch08.views_empty;
CREATE TABLE memory.ch08.views_empty AS
SELECT * FROM memory.ch08.page_views
WITH NO DATA;
SELECT count(*) AS n FROM memory.ch08.views_empty;
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE
INSERT: 3 rows
DROP TABLE
CREATE TABLE
  Column  |  Type   | Extra | Comment
----------+---------+-------+---------
 comment  | varchar |       |
 user_id  | bigint  |       |
 page_url | varchar |       |
 country  | varchar |       |
(4 rows)
DROP TABLE
CREATE TABLE: 2 rows
 country | views
---------+-------
 DE      |     1
 US      |     2
(2 rows)
DROP TABLE
CREATE TABLE: 0 rows
 n
---
 0
(1 row)
```

### Изменение и удаление таблицы

`ALTER TABLE` умеет переименовать таблицу, добавить столбец, удалить столбец и переименовать столбец. Но это зависит от `connector` и прав: `Hive connector` по умолчанию такие операции запрещает.

`DROP TABLE [IF EXISTS]` удаляет таблицу. Удалятся ли данные, зависит от `connector`: например, у `external table` файлы остаются. Чтобы очистить таблицу и оставить структуру, есть `TRUNCATE TABLE`. Если `connector` её не поддерживает, остаётся `DROP TABLE`, а потом `CREATE TABLE`.

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch08;
DROP TABLE IF EXISTS memory.ch08.t;
CREATE TABLE memory.ch08.t AS SELECT nationkey, name FROM tpch.tiny.nation;
ALTER TABLE memory.ch08.t ADD COLUMN note varchar;
ALTER TABLE memory.ch08.t RENAME COLUMN note TO remark;
ALTER TABLE memory.ch08.t RENAME TO t2;
SELECT count(*) AS n FROM memory.ch08.t2;
TRUNCATE TABLE memory.ch08.t2;
SELECT count(*) AS n FROM memory.ch08.t2;
DROP TABLE memory.ch08.t2;
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 25 rows
ADD COLUMN
RENAME COLUMN
RENAME TABLE
 n
----
 25
(1 row)
TRUNCATE TABLE
 n
---
 0
(1 row)
DROP TABLE
```

### Ограничения из-за connector

Не каждый источник умеет каждую команду. Попытка создать таблицу в `system` вернёт ошибку `This connector does not support creating tables`. Так же будет при записи в `connector` только для чтения и при создании представления там, где их нет. Проверяйте страницу о SQL в документации `connector`. В нашем стенде `memory` не умеет удалять столбцы и менять строки, поэтому здесь нет примеров `DROP COLUMN` и `DELETE`.

## Представления

Представление (`view`) — это виртуальная таблица над результатом запроса. Многие РСУБД хорошо их поддерживают, а в Trino всё сложнее. Представления источника Trino видит как таблицы. Поэтому представления источника можно использовать, чтобы собрать данные из нескольких таблиц в одну, ограничить столбцы и строки или отдать готовые преобразованные данные. Но тогда источник сам хранит и обновляет представление и выполняет его запрос. Отсюда приём ускорения:

1. Находите медленный запрос.
2. Смотрите план `EXPLAIN`.
3. Видите, что узкое место — один подзапрос.
4. Создаёте в источнике представление, которое заранее считает этот подзапрос.
5. Заменяете таблицу в запросе на представление.

Trino умеет и свои представления. Представление Trino — это только текст запроса и имя. Для него нужен `catalog` с `Hive Metastore` или похожим хранилищем метаданных: у Trino нет своего. Запрос внутри может читать любые `catalog`, а само представление живёт в `catalog` с metastore. Когда пользователь читает представление, Trino берёт определение из metastore и выполняет запрос так, будто его написали вручную. Пользователь получает простой запрос и не видит сложность.

![Как работает представление Trino: определение из metastore, данные из двух catalog](/assets/trino-the-definitive-guide/ch08-view-flow.png)

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch08;
DROP VIEW IF EXISTS memory.ch08.rich_customers;
CREATE VIEW memory.ch08.rich_customers AS
SELECT c.custkey, c.name, n.name AS nation, c.acctbal
FROM tpch.tiny.customer AS c
JOIN tpch.tiny.nation AS n ON c.nationkey = n.nationkey
WHERE c.acctbal > 9900;
SELECT * FROM memory.ch08.rich_customers ORDER BY custkey LIMIT 3;
SHOW CREATE VIEW memory.ch08.rich_customers;
```

```text
CREATE SCHEMA
DROP VIEW
CREATE VIEW
 custkey |        name        |  nation   | acctbal
---------+--------------------+-----------+---------
      43 | Customer#000000043 | ROMANIA   | 9904.28
      45 | Customer#000000045 | INDONESIA | 9983.38
     140 | Customer#000000140 | EGYPT     | 9963.15
(3 rows)
                          Create View
---------------------------------------------------------------
 CREATE VIEW memory.ch08.rich_customers SECURITY DEFINER AS
 SELECT
   c.custkey
 , c.name
 , n.name nation
 , c.acctbal
 FROM
   (tpch.tiny.customer c
 INNER JOIN tpch.tiny.nation n ON (c.nationkey = n.nationkey))
 WHERE (c.acctbal > 9900)
(1 row)
```

`Materialized view` — представление с кэшем данных. Его поддерживает `Iceberg connector`. При создании запрос выполняется, результат сохраняется в отдельной таблице, и следующие запросы читают её, поэтому они быстрее. Зато при изменении исходных данных его нужно регулярно обновлять. `Memory connector` их не поддерживает: вернётся `This connector does not support creating materialized views`.

Отдельный случай — Hive views: старые представления на языке запросов Hive. Он несовместим с SQL, поэтому `Hive connector` переводит их встроенной библиотекой Coral.

## Сессия и её настройки

Вся настройка пользователя живёт в сессии: это набор пар «ключ — значение». `SHOW SESSION` показывает их, `LIKE` сужает список. Среди них лимиты памяти и CPU, алгоритмы планирования, `CBO`.

Пользователь меняет значения для своей сессии. Так настраивают отдельные запросы или проверяют настройку до того, как внести её в общий `config.properties`. `SET SESSION` ставит значение, `RESET SESSION` возвращает стандартное.

```sql
SHOW SESSION LIKE 'query_max%time';
SET SESSION query_max_execution_time = '30m';
SHOW SESSION LIKE 'query_max_execution_time';
RESET SESSION query_max_execution_time;
SHOW SESSION LIKE 'query_max_execution_time';
```

```text
           Name           |     Value      |    Default     |  Type   |                       Description
--------------------------+----------------+----------------+---------+----------------------------------------------------------
 query_max_cpu_time       | 1000000000.00d | 1000000000.00d | varchar | Maximum CPU time of a query
 query_max_execution_time | 100.00d        | 100.00d        | varchar | Maximum execution time of a query
 query_max_planning_time  | 10.00m         | 10.00m         | varchar | Maximum planning time of a query
 query_max_run_time       | 100.00d        | 100.00d        | varchar | Maximum run time of a query (includes the queueing time)
(4 rows)
SET SESSION
           Name           | Value | Default |  Type   |            Description
--------------------------+-------+---------+---------+-----------------------------------
 query_max_execution_time | 30m   | 100.00d | varchar | Maximum execution time of a query
(1 row)
RESET SESSION
           Name           |  Value  | Default |  Type   |            Description
--------------------------+---------+---------+---------+-----------------------------------
 query_max_execution_time | 100.00d | 100.00d | varchar | Maximum execution time of a query
(1 row)
```

В книге в примере стоит `SET SESSION colocated_join = true`. В Trino 484 это значение уже стоит по умолчанию, поэтому здесь показан лимит времени запроса.

Часть настроек `catalog` тоже можно менять на время сессии. Имя свойства `catalog` пишется через дефис, а имя в сессии — через подчёркивание и с префиксом `catalog`. Например, PostgreSQL `connector` по умолчанию игнорирует столбцы неподдерживаемого типа (`unsupported-type-handling = IGNORE`). Для сессии это можно изменить так, чтобы данные приходили строкой:

```sql
-- не запускается: нужен catalog crm на PostgreSQL
SET SESSION crm.unsupported_type_handling = 'CONVERT_TO_VARCHAR';
```

Теперь столбец доступен как `varchar`: его можно разобрать строковыми, датовыми и JSON-функциями и привести к нужному типу.

## Типы данных

Trino поддерживает почти все типы стандарта SQL. Но `connector` переводит типы между Trino и источником по-своему: тип может называться иначе или отсутствовать. Например, `MySQL connector` отображает `REAL` Trino в `FLOAT` MySQL. Неподдерживаемый тип `connector` либо превращает в `VARCHAR` (строковое представление), либо пропускает столбец. Детали ищите на странице type mapping в документации `connector`.

| Группа | Типы |
|---|---|
| Логический | `BOOLEAN` |
| Целые | `TINYINT` (8 бит), `SMALLINT` (16), `INTEGER` или `INT` (32), `BIGINT` (64) |
| Дробные | `REAL` (32 бита), `DOUBLE` (64 бита), по IEEE 754 |
| Точные | `DECIMAL` с фиксированной точностью |
| Строки | `VARCHAR`, `VARCHAR(n)`, `CHAR(n)`, `VARBINARY` |
| Коллекции | `ARRAY`, `MAP`, `ROW` |
| Время | `DATE`, `TIME(p)`, `TIMESTAMP(p)`, с `TIME ZONE` и без, `INTERVAL` |

### Строки: CHAR и VARCHAR

`CHAR(n)` всегда занимает `n` символов, `VARCHAR(n)` хранит ровно столько, сколько есть. Правила:

- Строка короче `n` при приведении к `CHAR(n)` дополняется пробелами.
- Строка длиннее `n` при приведении (`CAST`) обрезается без ошибки.
- Вставка в таблицу `VARCHAR` или `CHAR` длиннее столбца даёт ошибку.
- Короткий `CHAR` при вставке дополняется пробелами, короткий `VARCHAR` хранится как есть.
- При сравнении `CHAR` пробелы в конце не учитываются.

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch08;
SELECT length(cast('hello world' AS char(100))) AS char_len;
SELECT cast('hello world' AS char(15)) || '~' AS padded;
SELECT cast('hello world' AS char(5)) AS cut;
SELECT length(cast('hello world' AS varchar(15))) AS varchar_len;
SELECT cast('hello world' AS char(15)) = cast('hello world' AS char(14)) AS char_eq;
DROP TABLE IF EXISTS memory.ch08.varchars;
CREATE TABLE memory.ch08.varchars (col varchar(5));
INSERT INTO memory.ch08.varchars VALUES ('1234');
```

```text
CREATE SCHEMA
 char_len
----------
      100
(1 row)
    padded
--------------
 hello world~
(1 row)
  cut
-------
 hello
(1 row)
 varchar_len
-------------
          11
(1 row)
 char_eq
---------
 true
(1 row)
DROP TABLE
CREATE TABLE
INSERT: 1 row
```

Вставка шестизначной строки в `varchar(5)` вернёт ошибку `Cannot truncate non-space characters when casting from varchar(6) to varchar(5) on INSERT`.

### Коллекции

`ARRAY`, `MAP` и `ROW` Trino поддерживает как родные типы. Их разворачивает `UNNEST`, о нём в [главе 9](/book-summaries/engineering/trino-the-definitive-guide/09-advanced-sql/).

```sql
SELECT
  ARRAY['apples', 'oranges', 'pears'] AS fruits,
  MAP(ARRAY['a', 'b', 'c'], ARRAY[1, 2, 3]) AS m,
  ROW(1, 2, 3) AS r;
```

```text
          fruits          |        m        |     r
--------------------------+-----------------+-----------
 [apples, oranges, pears] | {a=1, b=2, c=3} | {1, 2, 3}
(1 row)
```

### Дата и время

Для даты и времени есть `DATE`, `TIME(p)`, `TIMESTAMP(p)` с `TIME ZONE` и без, а также два вида `INTERVAL`. Параметр `p` — число знаков дробной части секунд, по умолчанию 3 (миллисекунды), а Trino поддерживает до 12 (пикосекунды). Внутри Trino хранит `TIMESTAMP` как время до или после эпохи Java, но пользователь этого не видит.

Типы без пояса показываются во времени сессии, типы с поясом — в своём поясе. Для строгого ISO 8601 есть функции `from_iso8601_timestamp`, `from_iso8601_date` и `to_iso8601`.

Точность ниже секунды зависит и от источника, и от `connector`, и от JVM. Три знака поддерживают почти все. Если формат файла или база не умеют пикосекунды, полную точность Trino не получит, хотя сам движок её поддерживает.

#### Часовые пояса

`TIME WITH TIME ZONE` поддерживается, но автор советует связывать пояс с `DATE` или `TIMESTAMP`: тогда учитывается переход на летнее время. Пояс задают числовым смещением от UTC, например `+08:00` или `-10:00`. Меняет пояс `AT TIME ZONE`.

#### Интервалы

`INTERVAL` бывает двух видов: `YEAR TO MONTH` (годы и месяцы) и `DAY TO SECOND` (дни, часы, минуты, секунды). Нельзя смешивать единицы: `'4-1' DAY TO SECOND` вернёт ошибку `Invalid INTERVAL DAY TO SECOND value`.

```sql
SELECT TIME '02:56:15' AT TIME ZONE '+08:00' AS perth_time;
SELECT TIMESTAMP '1983-10-19 17:30:05.123456' AT TIME ZONE '-08:00' AS sf_time;
SELECT INTERVAL '1-2' YEAR TO MONTH AS ym;
SELECT INTERVAL '4 01:03:05.44' DAY TO SECOND AS dts;
SELECT DATE '2026-12-04' + INTERVAL '30' DAY AS in_30_days;
```

```text
   perth_time
----------------
 10:56:15+08:00
(1 row)
              sf_time
-----------------------------------
 1983-10-19 09:30:05.123456 -08:00
(1 row)
 ym
-----
 1-2
(1 row)
        dts
-------------------
 4 01:03:05.440000
(1 row)
 in_30_days
------------
 2027-01-03
(1 row)
```

В Trino 484 интервал `DAY TO SECOND` печатается с шестью знаками, в книге — с тремя.

### Приведение типов

`CAST(value AS type)` явно меняет тип. Сравнение даты со строкой `'1998-01-01'` не работает: у оператора нет версии для `date` и `varchar`, Trino вернёт `Cannot apply operator: date < varchar(10)`. Решение — привести строку к `DATE`. Функция `try_cast` ведёт себя так же, но при неудаче возвращает `NULL` вместо ошибки. Её используют, когда ошибка не нужна.

```sql
SELECT count(*) AS n FROM tpch.tiny.orders WHERE orderdate > CAST('1998-01-01' AS DATE);
SELECT cast('1' AS integer) AS ok;
SELECT try_cast('a' AS integer) AS bad;
```

```text
  n
------
 1344
(1 row)
 ok
----
  1
(1 row)
 bad
------
 NULL
(1 row)
```

## Основы SELECT

`SELECT` возвращает данные из одной или нескольких таблиц в виде таблицы, иногда в одну строку или одно значение. В Trino в одном запросе могут быть таблицы из разных `catalog`, то есть из разных источников (см. [главу 1](/book-summaries/engineering/trino-the-definitive-guide/01-introducing-trino/)). Общий вид:

```sql
-- не запускается: схема синтаксиса
[ WITH with_query [, ...] ]
SELECT [ ALL | DISTINCT ] select_expr [, ...]
[ FROM from_item [, ...] ]
[ WHERE condition ]
[ GROUP BY [ ALL | DISTINCT ] grouping_element [, ...] ]
[ HAVING condition ]
[ { UNION | INTERSECT | EXCEPT } [ ALL | DISTINCT ] select ]
[ ORDER BY expression [ ASC | DESC ] [, ...] ]
[ LIMIT [ count | ALL ] ]
```

`select_expr` — это столбец, вычисляемый столбец, константа или выражение с функциями и операторами. `SELECT` без `FROM` годится для проверки. Примеры в главе взяты из набора TPC-H (таблицы `nation` и `customer`).

```sql
SELECT 1, 1+1, upper('lower');
SELECT custkey, nationkey, acctbal, round(acctbal) AS rounded
FROM tpch.tiny.customer
ORDER BY custkey
LIMIT 3;
SELECT custkey, acctbal FROM tpch.tiny.customer
WHERE acctbal > 0 AND acctbal < 20
ORDER BY custkey;
```

```text
 _col0 | _col1 | _col2
-------+-------+-------
     1 |     2 | LOWER
(1 row)
 custkey | nationkey | acctbal | rounded
---------+-----------+---------+---------
       1 |        15 |  711.56 |   712.0
       2 |        13 |  121.65 |   122.0
       3 |         1 | 7498.12 |  7498.0
(3 rows)
 custkey | acctbal
---------+---------
      17 |    6.34
     350 |   19.31
     504 |    0.51
     804 |    3.43
    1141 |    0.97
    1327 |    0.97
(6 rows)
```

### WHERE

`WHERE` — фильтр. Условие считается для каждой строки и бывает `TRUE`, `FALSE` или `UNKNOWN`. Если не `TRUE`, строка отбрасывается. Условие собирают из логических выражений через `AND` и `OR`. Оно важно и для оптимизаций (см. [главу 4](/book-summaries/engineering/trino-the-definitive-guide/04-architecture/)): по нему Trino строит эффективный план. Если запрос читает несколько таблиц и связывает их условиями в `WHERE`, Trino тоже учитывает эти условия при выборе плана.

### GROUP BY и HAVING

`GROUP BY` склеивает строки с одинаковым значением в одну. В аналитике его сочетают с агрегатами, которые считаются по строкам группы. Агрегат можно применить и без `GROUP BY`: тогда вся таблица — одна группа. `HAVING` похож на `WHERE`, но работает после `GROUP BY` по сгруппированным строкам, а `WHERE` — до него, по отдельным.

![Порядок обработки: WHERE до GROUP BY, HAVING после](/assets/trino-the-definitive-guide/ch08-clause-order.png)

Схема показывает, на каком шаге какой фильтр работает: `WHERE` отсекает строки, `HAVING` отсекает уже готовые группы.

```sql
SELECT mktsegment, round(sum(acctbal), 1) AS acctbal_per_mktsegment
FROM tpch.tiny.customer
GROUP BY mktsegment
ORDER BY mktsegment;
SELECT mktsegment, round(sum(acctbal), 1) AS acctbal_per_mktsegment
FROM tpch.tiny.customer
GROUP BY mktsegment
HAVING sum(acctbal) > 1300000
ORDER BY mktsegment;
```

```text
 mktsegment | acctbal_per_mktsegment
------------+------------------------
 AUTOMOBILE |              1395695.7
 BUILDING   |              1444587.8
 FURNITURE  |              1265282.8
 HOUSEHOLD  |              1279340.7
 MACHINERY  |              1296958.6
(5 rows)
 mktsegment | acctbal_per_mktsegment
------------+------------------------
 AUTOMOBILE |              1395695.7
 BUILDING   |              1444587.8
(2 rows)
```

### ORDER BY и LIMIT

`ORDER BY` задаёт порядок слева направо. Следующие выражения разрешают ничьи в предыдущих. Направление: по возрастанию (`ASC`) или убыванию (`DESC`). `LIMIT` возвращает не больше заданного числа строк. Вместе они дают первые N результатов. Часто Trino выполняет их одним шагом.

`LIMIT` без `ORDER BY` допустим, но порядок строк не гарантирован стандартом SQL. Поэтому один и тот же запрос может каждый раз вернуть разное. В распределённой системе это заметнее.

```sql
SELECT mktsegment, round(sum(acctbal), 2) AS acctbal_per_mktsegment
FROM tpch.tiny.customer
GROUP BY mktsegment
HAVING sum(acctbal) > 0
ORDER BY acctbal_per_mktsegment DESC
LIMIT 3;
```

```text
 mktsegment | acctbal_per_mktsegment
------------+------------------------
 BUILDING   |              1444587.8
 AUTOMOBILE |             1395695.72
 MACHINERY  |             1296958.61
(3 rows)
```

### JOIN

Trino поддерживает `INNER`, `LEFT OUTER`, `RIGHT OUTER`, `FULL OUTER` и `CROSS JOIN`. Есть и неявное соединение: таблицы перечисляют через запятую, а условие пишут в `WHERE`.

Соединения — одна из самых дорогих операций. Если в запросе несколько `JOIN`, их можно выполнить в разном порядке. Хороший пример такого запроса — Q09 из бенчмарка TPC-H: шесть таблиц и подзапрос.

```sql
SELECT c.custkey, c.mktsegment, n.name AS nation
FROM tpch.tiny.nation AS n
JOIN tpch.tiny.customer AS c ON n.nationkey = c.nationkey
ORDER BY c.custkey
LIMIT 3;
SELECT c.custkey, c.mktsegment, n.name AS nation
FROM tpch.tiny.nation AS n, tpch.tiny.customer AS c
WHERE n.nationkey = c.nationkey
ORDER BY c.custkey
LIMIT 3;
```

```text
 custkey | mktsegment |  nation
---------+------------+-----------
       1 | BUILDING   | MOROCCO
       2 | AUTOMOBILE | JORDAN
       3 | AUTOMOBILE | ARGENTINA
(3 rows)
 custkey | mktsegment |  nation
---------+------------+-----------
       1 | BUILDING   | MOROCCO
       2 | AUTOMOBILE | JORDAN
       3 | AUTOMOBILE | ARGENTINA
(3 rows)
```

### UNION, INTERSECT и EXCEPT

Это операции над множествами: они склеивают результаты нескольких запросов. Того же можно добиться `JOIN` с условиями, но проще и быстрее использовать их, потому что Trino выполняет их эффективнее. `UNION` объединяет значения и убирает дубли, `UNION ALL` оставляет дубли, `INTERSECT` возвращает общие значения, `EXCEPT` возвращает значения первого запроса, которых нет во втором. Модификатор `DISTINCT` стоит по умолчанию, а `ALL` сохраняет дубли.

```sql
SELECT * FROM (VALUES 1, 2) UNION SELECT * FROM (VALUES 2, 3) ORDER BY 1;
SELECT * FROM (VALUES 1, 2) UNION ALL SELECT * FROM (VALUES 2, 3) ORDER BY 1;
SELECT * FROM (VALUES 1, 2) INTERSECT SELECT * FROM (VALUES 2, 3);
SELECT * FROM (VALUES 1, 2) EXCEPT SELECT * FROM (VALUES 2, 3);
```

```text
 _col0
-------
     1
     2
     3
(3 rows)
 _col0
-------
     1
     2
     2
     3
(4 rows)
 _col0
-------
     2
(1 row)
 _col0
-------
     1
(1 row)
```

## Группировки: GROUPING SETS, ROLLUP и CUBE

Эти конструкции стандарта SQL считают агрегаты по нескольким наборам столбцов за один запрос. С `GROUPING SETS` вы перечисляете наборы, например `(state, city, street)`, `(state, city)` и `(state)`. Без них пришлось бы писать запрос на каждый набор и склеивать. Результат содержит столбцы всех наборов, а там, где столбец не входит в группу, стоит `NULL`.

Две следующие конструкции сокращают запись `GROUPING SETS`. `ROLLUP(a, b, c)` строит иерархию: `(a, b, c)`, `(a, b)`, `(a)`, `()`. `CUBE(a, b, c)` строит все комбинации: `(a, b, c)`, `(a, b)`, `(a, c)`, `(b, c)`, `(a)`, `(b)`, `(c)`, `()`.

В примере ниже `ROLLUP` считает сумму остатков по сегментам рынка и общий итог. Последняя строка — итог, в ней `mktsegment` равен `NULL`. Функция `GROUPING` показывает, какие строки к какой группе относятся: 0 — обычная группа, 1 — итог. Без `ROLLUP` пришлось бы склеить два запроса через `UNION`.

```sql
SELECT mktsegment,
       round(sum(acctbal), 2) AS total_acctbal,
       GROUPING(mktsegment) AS id
FROM tpch.tiny.customer
GROUP BY ROLLUP (mktsegment)
ORDER BY id, total_acctbal;
```

```text
 mktsegment | total_acctbal | id
------------+---------------+----
 FURNITURE  |     1265282.8 |  0
 HOUSEHOLD  |    1279340.66 |  0
 MACHINERY  |    1296958.61 |  0
 AUTOMOBILE |    1395695.72 |  0
 BUILDING   |     1444587.8 |  0
 NULL       |    6681865.59 |  1
(6 rows)
```

```sql
SELECT a, b, count(*) AS n
FROM (VALUES ('x', 1), ('x', 2), ('y', 1)) AS t(a, b)
GROUP BY CUBE (a, b)
ORDER BY a, b;
```

```text
  a   |  b   | n
------+------+---
 x    |    1 | 1
 x    |    2 | 1
 x    | NULL | 2
 y    |    1 | 1
 y    | NULL | 1
 NULL |    1 | 2
 NULL |    2 | 1
 NULL | NULL | 3
(8 rows)
```

## WITH

`WITH` задаёт встроенное представление на время одного запроса. Так длинные запросы читаются легче. В примере ищем сегменты, чей итог выше среднего по сегментам. Второе представление использует первое.

```sql
WITH
total AS (
  SELECT mktsegment, round(sum(acctbal)) AS total_per_mktsegment
  FROM tpch.tiny.customer
  GROUP BY 1
),
average AS (
  SELECT round(avg(total_per_mktsegment)) AS average
  FROM total
)
SELECT mktsegment, total_per_mktsegment, average
FROM total, average
WHERE total_per_mktsegment > average
ORDER BY mktsegment;
```

```text
 mktsegment | total_per_mktsegment |  average
------------+----------------------+-----------
 AUTOMOBILE |            1395696.0 | 1336373.0
 BUILDING   |            1444588.0 | 1336373.0
(2 rows)
```

Книга предупреждает: Trino выполняет такое представление при каждом обращении к нему, а не сохраняет результат для повторного использования. Иногда вычислить дважды дешевле, чем сохранить и прочитать.

## Подзапросы

Подзапрос — это выражение, которое служит входом для выражения выше. Они бывают трёх видов: скалярные, `ANY` или `SOME`, `ALL`. Каждый вид бывает некоррелированным и коррелированным. Коррелированный подзапрос ссылается на столбцы внешнего запроса.

### Скалярный подзапрос

Скалярный подзапрос возвращает одно значение: одну строку и один столбец. Логически его считают для каждой строки внешнего запроса, но Trino считает его один раз и дальше берёт готовое значение.

### EXISTS

`EXISTS` истинен, если подзапрос вернул хотя бы одну строку. Чаще всего он коррелированный: с некоррелированным он почти бесполезен, потому что любая строка даёт `true`. `NOT EXISTS` просто отрицает результат.

### Квантифицированные подзапросы

`ANY` записывают так: `выражение оператор ANY (подзапрос)`. Операторы: `<`, `>`, `<=`, `>=`, `=`, `<>`. Слово `SOME` — синоним. Самая знакомая форма — `IN`: `x IN (...)` равно `x = ANY (...)`. Подзапрос должен возвращать ровно один столбец: сравнение по нескольким столбцам Trino в книге не поддерживает. Если хоть одно сравнение истинно, `ANY` истинен.

Здесь есть тонкости. Если выражение равно `NULL`, `IN` даст `NULL`. Если ни одно сравнение не истинно, но в подзапросе есть `NULL`, результат тоже `NULL`. Обычно это незаметно, потому что `FALSE` и `NULL` оба отфильтровывают строку. Но если `IN` попал в выражение, чувствительное к `NULL` (например, под `NOT`), разница важна.

`ALL` работает похоже: истинен, если все сравнения истинны, ложен при хотя бы одном `FALSE`. Для пустого подзапроса `ALL` равен `TRUE`. Если нет `FALSE`, но есть `NULL`, результат `NULL`. Знакомая форма — `<> ALL`: это то же, что `NOT IN`.

```sql
SELECT regionkey, name
FROM tpch.tiny.nation
WHERE regionkey = (SELECT regionkey FROM tpch.tiny.region WHERE name = 'AMERICA')
ORDER BY name;
SELECT count(*) AS n FROM tpch.tiny.nation
WHERE regionkey IN (SELECT regionkey FROM tpch.tiny.region WHERE name LIKE 'A%');
SELECT r.name,
  EXISTS (SELECT 1 FROM tpch.tiny.nation AS n WHERE n.regionkey = r.regionkey AND n.name = 'CHINA') AS has_china
FROM tpch.tiny.region AS r
ORDER BY r.name;
SELECT 1 NOT IN (SELECT x FROM (VALUES 2, CAST(NULL AS integer)) AS t(x)) AS not_in_null;
SELECT 1 <> ALL (SELECT x FROM (VALUES 2, 3) AS t(x)) AS not_in_values;
SELECT 1 = ALL (SELECT x FROM (VALUES 1) AS t(x) WHERE x > 5) AS all_on_empty;
```

```text
 regionkey |     name
-----------+---------------
         1 | ARGENTINA
         1 | BRAZIL
         1 | CANADA
         1 | PERU
         1 | UNITED STATES
(5 rows)
 n
----
 15
(1 row)
    name     | has_china
-------------+-----------
 AFRICA      | false
 AMERICA     | false
 ASIA        | true
 EUROPE      | false
 MIDDLE EAST | false
(5 rows)
 not_in_null
-------------
 NULL
(1 row)
 not_in_values
---------------
 true
(1 row)
 all_on_empty
--------------
 true
(1 row)
```

## Удаление данных

`DELETE FROM table [WHERE condition]` удаляет строки. Без `WHERE` удалятся все. Многие `connector` ограничивают удаление или не поддерживают его вовсе: Kafka, например, не поддерживает. `Hive connector` удаляет только когда `WHERE` задаёт ключ `partition` и удаляется целая `partition`.

```sql
-- не запускается: нужен Hive connector
DELETE FROM datalake.web.page_views
WHERE view_date = DATE '2019-01-14' AND country = 'US';
```

## Итоги главы

- Служебные команды `SHOW`, `DESCRIBE`, `SHOW STATS` и `EXPLAIN` показывают метаданные, статистику и план без чтения таблиц.
- `Catalog` `system` есть всегда и описывает работу самого Trino: узлы, запросы и `task`.
- `catalog`, `schema` и таблицы описывает `connector`, а не Trino: у Trino нет постоянного хранилища метаданных.
- У каждого `catalog` есть `information_schema`, на которую опираются BI-инструменты.
- Свойства в `WITH` заменяют расширения SQL, чтобы Trino оставался близок к стандарту.
- `CTAS` делает `ETL` внутри одного источника или между разными, а `WITH NO DATA` копирует только структуру.
- Представления Trino хранят текст запроса в metastore, `materialized view` — ещё и результат. Что доступно, зависит от `connector`.
- Типы данных и их точность зависят от источника. `CAST` падает при ошибке, `try_cast` возвращает `NULL`.
- Полный `SELECT` с `JOIN`, операциями над множествами, `GROUPING SETS`, `WITH` и подзапросами работает над любым `catalog`.
- Порядок строк без `ORDER BY` не гарантирован, а `NULL` в подзапросах (`IN`, `NOT IN`, `ALL`) меняет результат.

## Ключевые термины

| Термин | Значение |
|---|---|
| `catalog` | Настроенный экземпляр `connector` с именем: первый уровень имени таблицы. |
| `schema` | Второй уровень имени: группа таблиц внутри `catalog`. |
| `information_schema` | Стандартный набор представлений о метаданных `catalog`. |
| `system` | Служебный `catalog` с данными о работе самого Trino. |
| `CTAS` | `CREATE TABLE AS SELECT`: таблица из результата запроса. |
| Свойства таблицы | Параметры в `WITH`, например `format` или `external_location`. |
| Представление (`view`) | Сохранённый запрос под именем. |
| `materialized view` | Представление с сохранённым результатом. |
| `session property` | Настройка, которая действует в одной сессии. |
| `CAST` и `try_cast` | Приведение типа: с ошибкой и с `NULL` при неудаче. |
| `GROUPING SETS`, `ROLLUP`, `CUBE` | Агрегаты по нескольким наборам столбцов в одном запросе. |
| Коррелированный подзапрос | Подзапрос, который ссылается на столбцы внешнего запроса. |

## Что это значит на практике

- Прежде чем писать `DELETE`, `ALTER TABLE` или `CREATE VIEW`, откройте документацию `connector`: Trino передаст команду источнику, и тот может отказать.
- Для проверки запроса без запуска используйте `EXPLAIN (TYPE VALIDATE)`, а для разбора скорости — `EXPLAIN` и `system.runtime.queries`.
- Сравнивайте дату со строкой только после `CAST(... AS DATE)`. Для грязных данных используйте `try_cast`, чтобы одна плохая строка не роняла запрос.
- Всегда пишите `ORDER BY` вместе с `LIMIT`, если важен порядок строк.
- Для итогов и подитогов берите `ROLLUP` вместо `UNION` нескольких запросов.
- Для `NOT IN` проверяйте, нет ли `NULL` в подзапросе. Безопаснее `NOT EXISTS`.

## Практика в Trino

Запустите Trino по инструкции из [главы 2](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/) и откройте CLI. Блоки идут по порядку. Данные берём из `tpch.tiny`, а все созданные таблицы лежат в `memory.ch08`.

### Шаг 1. Смотрим данные

Сначала проверим размер таблиц.

```sql
SELECT (SELECT count(*) FROM tpch.tiny.customer) AS customers,
       (SELECT count(*) FROM tpch.tiny.orders) AS orders,
       (SELECT count(*) FROM tpch.tiny.nation) AS nations;
```

```text
 customers | orders | nations
-----------+--------+---------
      1500 |  15000 |      25
(1 row)
```

### Задания

**Задание 1.** Назовите пять стран с наибольшим числом крупных заказов (`totalprice > 300000`). Берите страны, где таких заказов не меньше пяти.

<details>
<summary>Решение</summary>

```sql
SELECT n.name AS nation, count(*) AS big_orders
FROM tpch.tiny.orders AS o
JOIN tpch.tiny.customer AS c ON o.custkey = c.custkey
JOIN tpch.tiny.nation AS n ON c.nationkey = n.nationkey
WHERE o.totalprice > 300000
GROUP BY n.name
HAVING count(*) >= 5
ORDER BY big_orders DESC, nation
LIMIT 5;
```

```text
    nation    | big_orders
--------------+------------
 SAUDI ARABIA |         32
 EGYPT        |         30
 IRAN         |         28
 CANADA       |         27
 MOROCCO      |         27
(5 rows)
```

`WHERE` отбирает заказы до группировки, а `HAVING` отсекает страны с малым числом.

</details>

**Задание 2.** Постройте число заказов по годам и приоритетам за 1997 и 1998, с подитогами по году и общим итогом.

<details>
<summary>Решение</summary>

```sql
SELECT yr, orderpriority, count(*) AS orders, GROUPING(yr, orderpriority) AS g
FROM (SELECT year(orderdate) AS yr, orderpriority FROM tpch.tiny.orders WHERE year(orderdate) >= 1997)
GROUP BY ROLLUP (yr, orderpriority)
ORDER BY g, yr, orderpriority;
```

```text
  yr  |  orderpriority  | orders | g
------+-----------------+--------+---
 1997 | 1-URGENT        |    479 | 0
 1997 | 2-HIGH          |    429 | 0
 1997 | 3-MEDIUM        |    432 | 0
 1997 | 4-NOT SPECIFIED |    512 | 0
 1997 | 5-LOW           |    435 | 0
 1998 | 1-URGENT        |    265 | 0
 1998 | 2-HIGH          |    286 | 0
 1998 | 3-MEDIUM        |    268 | 0
 1998 | 4-NOT SPECIFIED |    269 | 0
 1998 | 5-LOW           |    258 | 0
 1997 | NULL            |   2287 | 1
 1998 | NULL            |   1346 | 1
 NULL | NULL            |   3633 | 3
(13 rows)
```

Группа `g = 0` — строки года и приоритета, `g = 1` — итог по году, `g = 3` — общий итог.

</details>

**Задание 3.** Сколько клиентов не сделали ни одного заказа? Напишите тремя способами: `NOT EXISTS`, `NOT IN` и `LEFT JOIN`.

<details>
<summary>Решение</summary>

```sql
SELECT count(*) AS customers_without_orders
FROM tpch.tiny.customer AS c
WHERE NOT EXISTS (SELECT 1 FROM tpch.tiny.orders AS o WHERE o.custkey = c.custkey);
SELECT count(*) AS customers_without_orders
FROM tpch.tiny.customer
WHERE custkey NOT IN (SELECT custkey FROM tpch.tiny.orders);
SELECT count(*) AS customers_without_orders
FROM tpch.tiny.customer AS c
LEFT JOIN tpch.tiny.orders AS o ON o.custkey = c.custkey
WHERE o.orderkey IS NULL;
```

```text
 customers_without_orders
--------------------------
                      500
(1 row)
 customers_without_orders
--------------------------
                      500
(1 row)
 customers_without_orders
--------------------------
                      500
(1 row)
```

Все три способа дают 500. В `orders.custkey` нет `NULL`, иначе `NOT IN` вернул бы пустой результат.

</details>

Скрипты лежат в `scripts/trino-code/`: файлы `ch08_*.sql`.

## Вопросы для самопроверки

1. Почему Trino не может создавать `schema` и таблицы сам, без `connector`, и откуда он берёт метаданные?
2. Чем `information_schema` отличается от `catalog` `system`, и зачем она нужна BI-инструментам?
3. Зачем в Trino свойства таблицы в `WITH`, если в Hive можно написать `STORED AS`?
4. Когда стоит использовать `materialized view`, а когда достаточно обычного представления?
5. Почему запрос `WHERE orderdate > '1998-01-01'` падает и как это исправить? Чем `try_cast` отличается от `CAST`?
6. Что вернёт `x NOT IN (подзапрос)`, если в подзапросе есть `NULL`, и чем это опасно?

Предыдущая: [Сложные connector и query federation](/book-summaries/engineering/trino-the-definitive-guide/07-advanced-connector-examples/). Следующая: [Продвинутый SQL](/book-summaries/engineering/trino-the-definitive-guide/09-advanced-sql/).
