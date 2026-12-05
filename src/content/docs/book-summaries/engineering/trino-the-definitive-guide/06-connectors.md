---
title: "Trino: The Definitive Guide, глава 6: Подключение источников через connector"
head:
  - tag: title
    content: "Trino connector: PostgreSQL, Hive, TPC-H, JMX | Инжиниринг Данных"
description: "Конспект главы 6 Trino: The Definitive Guide на русском. Connector и catalog, PostgreSQL и pushdown, Hive connector, partition, lakehouse, JMX, memory."
sidebar:
  order: 6
  label: "6. Подключение источников"
tags:
  - books
  - trino
---

**Главная мысль:** `connector` переводит запросы и типы данных источника на язык таблиц, столбцов и строк Trino. Поэтому одним SQL можно читать базы, файлы в объектном хранилище и NoSQL. Самый важный `connector` для большинства команд — `Hive connector`.

## О чём глава

В [главе 4](/book-summaries/engineering/trino-the-definitive-guide/04-architecture/) мы разобрали `catalog`, `schema` и `connector`. Здесь мы смотрим на примерах, как `connector` настраиваются и работают: РСУБД (PostgreSQL), тестовые `tpch` и `tpcds`, `Hive connector` с файлами и `partition`, `lakehouse`-форматы и служебные JMX, black hole и memory. Примеры для NoSQL и потоков вынесены в [главу 7](/book-summaries/engineering/trino-the-definitive-guide/07-advanced-connector-examples/).

![Схема: клиент, coordinator и worker с connector PostgreSQL, который через JDBC обращается к базе PostgreSQL](/assets/trino-the-definitive-guide/ch06-postgres-jdbc.png)

## Что такое connector

`Connector` — это модуль, который подключает Trino к источнику данных. Он переводит запрос пользователя в операции, которые источник умеет выполнять. Каждый `connector` реализует часть `SPI` (service provider interface). Поэтому одни и те же SQL-инструменты работают с любым источником, а Trino становится системой «SQL-on-Anything».

От реализации зависит и скорость. Простейший `connector` открывает одно соединение. Продвинутый читает в несколько соединений параллельно и отдаёт статистику таблиц для `cost-based optimizer`. Такой `connector` сложнее написать.

В проекте Trino больше двух десятков `connector`, есть и коммерческие. Если нужного нет, свой можно написать на `SPI` и положить в папку плагинов. Все `catalog` доступны в одном запросе одновременно, поэтому один `federated query` соединяет базу с файлами в объектном хранилище.

## Настройка

Каждый источник описывается файлом свойств `catalog` (`catalog properties`) в `etc/catalog`. Имя файла становится именем `catalog` в запросах. Обязательное свойство — `connector.name`: оно выбирает `connector`. Один и тот же `connector` можно подключить несколько раз под разными именами: два сервера PostgreSQL или два `cluster` Hive дают два `catalog`.

В нашем Docker-образе есть пять `catalog`:

```sql
SHOW CATALOGS;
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
```

## РСУБД на примере PostgreSQL

Trino содержит `connector` для MySQL, PostgreSQL, Oracle, Amazon Redshift, Microsoft SQL Server и других СУБД. Все они ходят в источник по `JDBC`. Сервер PostgreSQL содержит несколько баз, а база — `schema` с таблицами и представлениями (`view`). В Trino вы выбираете одну базу, и она становится одним `catalog`:

```properties
# etc/catalog/postgresql.properties
connector.name=postgresql
connection-url=jdbc:postgresql://db.example.com:5432/database
connection-user=root
connection-password=secret
```

Пользователь и пароль из этого файла определяют права Trino в источнике: с правом только на чтение Trino тоже сможет только читать.

После перезапуска `SHOW SCHEMAS IN postgresql` покажет `schema` базы, а `SHOW TABLES` — её таблицы. Схема в начале главы показывает путь запроса:

1. Клиент шлёт запрос на `coordinator`.
2. `Coordinator` поручает работу `worker`.
3. `Worker` через `connector` отправляет запрос в PostgreSQL по JDBC.
4. PostgreSQL выполняет его и возвращает строки.
5. `Connector` переводит их во внутренний формат Trino, `worker` выполняет остальную часть запроса.

### Query pushdown

Trino не тянет всю таблицу к себе, а передаёт часть запроса источнику: это `query pushdown`. Источник возвращает меньше данных, поэтому экономятся память, CPU и сеть. К тому же в базе часто есть индексы по столбцам фильтра.

По книге `SPI` разрешает проталкивать только фильтры и список столбцов. Возьмём запрос:

```sql
-- не запускается: нужен PostgreSQL
SELECT state, count(*)
FROM airport
WHERE country = 'US'
GROUP BY state;
```

В PostgreSQL уйдёт такой запрос:

```sql
-- не запускается: нужен PostgreSQL
SELECT state
FROM airport
WHERE country = 'US';
```

В `SELECT` остался только нужный столбец `state`, фильтр `country = 'US'` выполнит база, а `GROUP BY` остаётся в Trino. Авторы считают это плюсом: Trino — распределённый движок, а PostgreSQL — нет.

![Схема: фильтр и столбцы уходят в PostgreSQL, GROUP BY остаётся в Trino](/assets/trino-the-definitive-guide/ch06-pushdown.png)

> **Пояснение:** в Trino 484 JDBC-`connector` умеют проталкивать больше, чем в книге: агрегаты, `join`, `LIMIT` и `TopN`, если источник это поддерживает. Проверяйте результат через `EXPLAIN`.

Хотите отдать базе всю обработку, в том числе родные индексы, — создайте в ней `view`. Trino увидит `view` как обычную таблицу, и считать будет PostgreSQL:

```sql
-- не запускается: нужен PostgreSQL
CREATE VIEW airline.airports_per_us_state AS
SELECT state, count(*) AS count_star
FROM airline.airport
WHERE country = 'US'
GROUP BY state;
```

Pushdown можно увидеть и без внешней базы: встроенный `tpch` тоже принимает фильтры. Запустим `EXPLAIN` (план обрезан до сканирования):

```sql
EXPLAIN
SELECT orderpriority, count(*) AS orders
FROM tpch.tiny.orders
WHERE orderstatus = 'F'
GROUP BY orderpriority;
```

```text
 Fragment 1 [tpch:orders:15000]
     └─ TableScan[table = tpch:tiny:orders]
            tpch:orderstatus
                :: [[F]]
```

Фильтр `[[F]]` стоит прямо в `TableScan`: `connector` получил его и отфильтровал строки сам.

### Параллелизм и соединения

Все РСУБД-`connector` открывают одно JDBC-соединение на таблицу, и данные таблицы читаются без параллелизма, даже если источник параллельный. Для систем вроде Teradata или Vertica нужны свои параллельные `connector`.

Если запрос читает две таблицы PostgreSQL, Trino открывает два соединения. Они работают параллельно, а `join` потом делает Trino. Но книга оговаривает исключение: `connector` PostgreSQL умеет `join pushdown`: если тип столбца и условие позволяют, `join` выполнит сама база.

![Схема: worker открывает отдельное JDBC-соединение на каждую таблицу PostgreSQL](/assets/trino-the-definitive-guide/ch06-jdbc-connections.png)

### Другие РСУБД

`Connector` для MySQL, MariaDB, Oracle, PostgreSQL, Redshift и SQL Server уже лежат в папке плагинов. Несколько серверов — это несколько файлов `*.properties`, например `mysql-dev` и `mysql-prod`. Отличия видны в `connection-url`:

| СУБД | Особенность `connection-url` |
|---|---|
| MySQL | База и `schema` — одно и то же, URL указывает на сервер: `jdbc:mysql://example.net:3306` |
| PostgreSQL | URL указывает на конкретную базу: `.../database` |
| Redshift | Похож на PostgreSQL: `jdbc:redshift://example.net:5439/database` |
| SQL Server | URL указывает на сервер, другую базу задают так: `;databaseName=sales` |

### Безопасность

Проще всего хранить логин и пароль в файле `catalog`. Машины Trino считаются доверенными, поэтому в большинстве случаев этого хватает. Но доступ к машинам и к файлу нужно защищать как приватный ключ. Все пользователи Trino ходят в РСУБД под одной учётной записью. Чтобы не хранить пароль открытым текстом, его передают от клиента или берут из переменной окружения. Подробности — в [главе 10](/book-summaries/engineering/trino-the-definitive-guide/10-security/).

### Query pass-through

Некоторые РСУБД-`connector` дают `table function` `query pass-through`. Trino не разбирает такой запрос, а передаёт источнику, и тот возвращает таблицу, которую можно использовать дальше в SQL Trino. Так в запрос встраивают родной SQL источника, например кусок на диалекте Oracle. Это нужно при миграции старого кода и для возможностей, которых нет в Trino.

## TPC-H и TPC-DS

`Connector` `tpch` и `tpcds` встроены в Trino. Они дают данные двух эталонных тестов Transaction Processing Performance Council. Данные генерируются «на лету» детерминированным алгоритмом, внешний источник не нужен. Настройка — одна строка:

```properties
# etc/catalog/tpch.properties
connector.name=tpch
```

Для `tpcds` пишут `connector.name=tpcds`. У `tpch` есть `schema` разного размера:

```sql
SHOW SCHEMAS FROM tpch;
```

```text
       Schema       
--------------------
 information_schema 
 sf1                
 sf100              
 sf1000             
 sf10000            
 sf100000           
 sf300              
 sf3000             
 sf30000            
 tiny               
(10 rows)
```

Чем больше число после `sf` (scale factor), тем больше строк. Для таблицы `orders` разница хорошо видна:

```sql
SELECT 'tiny' AS schema_name, count(*) AS orders FROM tpch.tiny.orders
UNION ALL
SELECT 'sf1', count(*) FROM tpch.sf1.orders
UNION ALL
SELECT 'sf3', count(*) FROM tpch.sf3.orders
ORDER BY orders;
```

```text
 schema_name | orders  
-------------+---------
 tiny        |   15000 
 sf1         | 1500000 
 sf3         | 4500000 
(3 rows)
```

В книге для `sf100` приведено 150 млн строк. `tpcds` устроен так же, например в `tpcds.tiny.store_sales` 120 527 строк.

Зачем нужны эти данные:

- учиться SQL без своей базы (главы [8](/book-summaries/engineering/trino-the-definitive-guide/08-using-sql/) и [9](/book-summaries/engineering/trino-the-definitive-guide/09-advanced-sql/));
- тестировать и разрабатывать запросы, даже на продакшен-развёртывании;
- создавать большую нагрузку на `cluster`: достаточно взять большую `schema`;
- проверять инфраструктуру: скопируйте данные через `CTAS` в РСУБД или объектное хранилище и запускайте те же тестовые запросы. Так видно, как система ведёт себя со временем и после обновлений.

## Hive connector для распределённого хранилища

`Hive connector` появился в Trino одним из первых, потому что в Facebook огромные данные лежали в Hive.

### Hadoop и Hive

Ядро Hadoop — файловая система `HDFS` и программы `MapReduce`, ресурсами управляет YARN. Модель `MapReduce` надёжна, но аналитические вопросы на ней писать неудобно, а привычные SQL-инструменты с ней не работают.

Hive добавил над Hadoop слой SQL. Он состоит из трёх частей:

- **Файлы в `HDFS`** в форматах ORC, Parquet и других, разложенные по папкам (`partition`, `bucketing`). Такую раскладку книга называет `Hive-style`.
- **Метаданные**: как файлы соответствуют `schema`, таблицам и столбцам. Они лежат в базе (MySQL или PostgreSQL) и доступны через сервис `Hive Metastore` (`HMS`).
- **Runtime Hive**: язык HiveQL и исполнение. Запрос превращается в программы `MapReduce`, позже — в Tez или Spark.

Формат файлов `HDFS` стали поддерживать и другие хранилища: S3, Azure, Google Cloud Storage.

### Как работает Hive connector

`Hive connector` читает и пишет файлы в распределённом хранилище. Он не привязан к `HDFS`: работают также S3, Azure, Google Cloud Storage и S3-совместимые системы вроде MinIO и Ceph, лишь бы они реализовывали S3 API. По мнению авторов, это главный `connector` для объектного хранилища.

Отличие от РСУБД-`connector`: Hive runtime Trino не использует вообще, поэтому SQL в Hive отправить нельзя. Trino заменяет Hive для интерактивных запросов: он берёт `schema` из `HMS` и сам читает файлы. Данные при этом должны лежать в `Hive-style` раскладке.

![Схема: Hive connector берёт метаданные из HMS и читает файлы напрямую из хранилища](/assets/trino-the-definitive-guide/ch06-hive-connector.png)

Вне Hadoop своего `HMS` часто нет. Тогда подключают `HMS` существующего Hadoop, отдельный `HMS` или замену вроде AWS Glue.

В минимальном виде файл `catalog` содержит имя `connector` и адрес `HMS`:

```properties
# etc/catalog/datalake.properties
connector.name=hive
hive.metastore.uri=thrift://example.net:9083
```

> **Пояснение:** в книге S3 подключается старыми настройками Hive. В Trino 484 для S3 включают нативную файловую систему: `fs.native-s3.enabled=true` и свойства `s3.*`. Проверьте документацию своей версии.

### Раскладка Hive-style

`Schema` создают командой с адресом хранилища. В `HMS` попадают только метаданные:

```sql
-- не запускается: нужен Hive Metastore и хранилище
CREATE SCHEMA datalake.web
WITH (location = 's3://example-org/web');
```

Для `HDFS` меняется лишь протокол: `hdfs://...`. Таблицы становятся вложенными папками:

```text
s3://example-org/web/customers
s3://example-org/web/clicks
s3://example-org/web/sessions
```

### Managed и external таблицы

Hive различает два вида таблиц. У `managed table` данные лежат в папке `schema`, и Hive (а с ним Trino) владеет ими: `DROP TABLE` удаляет и метаданные, и файлы. У `external table` данные лежат вне папки Hive: `DROP TABLE` удаляет только метаданные.

Выбор зависит от того, кто владеет данными: Trino, Hadoop, Spark или другой инструмент `ETL`. Если вы начинаете с запроса к существующему Hadoop, нужны `external table`, и писать в них Trino обычно не разрешают. Если вы уходите с Hadoop или начинаете с нуля, чаще в облаке, DDL лучше выполнять в Trino, чтобы он владел данными.

`Managed table` создают обычным DDL, данные лягут в папку `page_views` внутри `schema`:

```sql
-- не запускается: нужен Hive Metastore и хранилище
CREATE TABLE datalake.web.page_views (
  view_time timestamp,
  user_id bigint,
  page_url varchar,
  view_date date,
  country varchar
);
```

Для данных, которые создал Spark или другой `ETL`, делают `external table` с адресом:

```sql
-- не запускается: нужен Hive Metastore и хранилище
CREATE TABLE datalake.web.page_views (
  view_time timestamp,
  user_id bigint,
  page_url varchar,
  view_date date,
  country varchar
)
WITH (external_location = 's3://starburst-external/page_views');
```

В `HMS` попадает путь и признак, что таблица внешняя. Если данные уже лежат там, запросы работают сразу. Папка может быть пустой, но создать её нужно заранее, иначе DDL упадёт.

### Partition

`Partition` делит таблицу по горизонтали на части. Идея пришла из РСУБД, а Hive применил её к файлам, и теперь это стандарт для `HDFS` и объектных хранилищ.

```sql
-- не запускается: нужен Hive Metastore и хранилище
CREATE TABLE datalake.web.page_views (
  view_time timestamp,
  user_id bigint,
  page_url varchar,
  view_date date
)
WITH (partitioned_by = ARRAY['view_date']);
```

> **Предупреждение:** столбцы из `partitioned_by` должны стоять последними в списке столбцов DDL, иначе Trino вернёт ошибку.

Для каждого значения создаётся папка внутри папки таблицы:

```text
.../page_views/view_date=2019-01-14/
.../page_views/view_date=2019-01-15/
.../page_views/view_date=2019-01-16/
```

При нескольких столбцах (`ARRAY['view_date', 'country']`) папки вкладываются друг в друга: `view_date=2019-01-15/country=US`. Запрос с условием по ним читает только нужную папку:

```sql
-- не запускается: нужен Hive Metastore и хранилище
SELECT DISTINCT user_id
FROM page_views
WHERE view_date = DATE '2019-01-15' AND country = 'US';
```

На маленьких данных выигрыш незаметен, но с ростом данных он становится большим.

### Загрузка данных

Если таблицы создаёт Trino, он поддерживает `INSERT INTO ... VALUES`, `INSERT INTO ... SELECT` и `CTAS`. `INSERT ... VALUES` годится для учёбы, но в работе плох: каждая команда создаёт отдельный файл с одной строкой. `INSERT SELECT` пишет в существующую таблицу, `CTAS` создаёт таблицу при загрузке.

> **Предупреждение:** по умолчанию Trino запрещает писать в `external table`. Чтобы разрешить, задайте `hive.non-managed-table-writes-enabled=true` в файле `catalog`.

Trino делает `dynamic partitioning`: папка `partition` создаётся, когда он впервые видит новое значение столбца.

Бывает наоборот: данные в S3 уже лежат в папках `view_date=...`, вы создали `external table` с `partitioned_by`, а `SELECT *` возвращает 0 строк. `HMS` не знает о `partition`. В Hive для этого есть `MSCK REPAIR TABLE`, а в Trino — процедура:

```sql
-- не запускается: нужен Hive Metastore и хранилище
CALL system.sync_partition_metadata('web', 'page_views', 'FULL');
```

После неё запрос возвращает строки. Добавлять `partition` можно и вручную через `system.create_empty_partition`: это нужно, когда папки создаёт внешний `ETL`. Удалить `partition` можно командой `DELETE` с условием по её столбцу, в `external table` файлы при этом остаются. Управлять данными через Trino необязательно: многие создают их в Hive или других инструментах, а Trino только читает.

### Форматы файлов и сжатие

Trino читает форматы мира Hadoop: ORC, Parquet, Avro, JSON, CSV, TEXTFILE и другие. Три самых частых — ORC, Parquet и Avro, их читатели сильно оптимизированы. Формат записан в `HMS`, поэтому Trino знает, как открыть файл. По умолчанию новые таблицы идут в ORC. Формат меняют в `WITH` (`format = 'PARQUET'`) или для всего `catalog` свойством `hive.storage-format`. Сжатие по умолчанию — GZIP, его меняют свойством `hive.compression-codec` на `SNAPPY` или `NONE`.

### MinIO

MinIO — лёгкое S3-совместимое хранилище. Его можно поставить на рабочую машину и вместе с `Hive connector` попробовать всё локально.

## Современные хранилища: Iceberg, Delta Lake, Hudi

Озёра данных на Hive показали проблемы: не хватало `ACID`, а `schema evolution` была критична, но на больших объёмах очень трудна. Из этого выросли три проекта:

Delta Lake (Databricks, из мира Spark), Apache Hudi (изначально Uber) и Apache Iceberg (Netflix).

Развёртывание таких систем называют `lakehouse`: оно объединяет сильные стороны `data warehouse` и `data lake`. Iceberg ведёт по возможностям:

- `ACID`-транзакции и `schema evolution` без большой операционной нагрузки;
- `snapshot`, `time travel` и откат транзакций;
- продвинутые `partitioning` и `bucketing`, сжатие мелких файлов, индексы;
- эффективные метаданные, CDC, потоковая загрузка и история аудита.

У Iceberg есть открытая спецификация формата, сейчас версия 2. Delta Lake умеет многое из этого же, а Hudi, по словам авторов, архитектурно более ограничен.

Состояние `connector` по книге:

| `Connector` | Состояние в книге |
|---|---|
| Iceberg | Создан первым, развивается вместе с сообществом Iceberg, есть в каждом релизе. Поддерживает `time travel` и `materialized view` |
| Delta Lake | Создан в Starburst Enterprise, передан сообществу в 2022. Полное чтение и запись, есть в каждом релизе |
| Hudi | В разработке вместе с авторами Hudi |

Настройка похожа на Hive: нужны объектное хранилище, `metastore` и файл `catalog`:

```properties
# etc/catalog/iceberg.properties
connector.name=iceberg
hive.metastore.uri=thrift://metastore.example.com:9083
```

> **Пояснение:** в новых версиях Trino для Iceberg тип `metastore` часто задают явно, например `iceberg.catalog.type=hive_metastore`. Проверьте документацию версии.

Вывод авторов: новое озеро создавать не стоит, стройте `lakehouse`. Trino поддерживает все три формата. Существующее озеро на Hive тоже можно перенести, и это стоит рассмотреть.

## NoSQL

Для нереляционных источников (ключ-значение, колоночные, потоковые, документные) тоже есть `connector`. У некоторых свой SQL-подобный язык, как CQL у Cassandra, у других только API или другой язык, как Query DSL у Elasticsearch. Такие языки часто неполны и не стандартизированы. `Connector` даёт работать с ними как с реляционными: с BI-инструментами, `join` и подзапросами. Примеры (Elasticsearch, MongoDB, Kafka, Accumulo, Cassandra, Phoenix) — в [главе 7](/book-summaries/engineering/trino-the-definitive-guide/07-advanced-connector-examples/).

## JMX connector

`JMX connector` открывает метрики JVM, в которых работают `coordinator` и `worker`. Он полезен для мониторинга и поиска проблем. Настройка:

```properties
# etc/catalog/monitor.properties
connector.name=jmx
```

`Schema` у него три: `current` (актуальные значения), `history` (исторические агрегаты) и `information_schema`. Имена таблиц — это Java-пути классов, поэтому в SQL их берут в кавычки. Найти таблицу и прочитать из неё:

```sql
SHOW TABLES FROM jmx.current LIKE 'java.lang:type=runtime';
```

```text
         Table          
------------------------
 java.lang:type=runtime 
(1 row)
```

```sql
SELECT vmname FROM jmx.current."java.lang:type=runtime";
```

```text
          vmname          
--------------------------
 OpenJDK 64-Bit Server VM 
(1 row)
```

В установке с одним узлом вернётся одна строка. Таблицы с префиксом `trino` дают метрики самого Trino, например `trino.execution:name=querymanager`. Начните с `DESCRIBE` этих таблиц. Мониторингу посвящена [глава 12](/book-summaries/engineering/trino-the-definitive-guide/12-trino-in-production/).

## Black hole connector

`Black hole connector` — приёмник, как `/dev/null` в Unix: всё, что в него вставляют, исчезает. Поэтому он удобен для замера скорости чтения других `catalog`.

```properties
# etc/catalog/abyss.properties
connector.name=blackhole
```

```sql
-- не запускается: в нашем образе нет catalog blackhole
CREATE SCHEMA abyss.test;
CREATE TABLE abyss.test.orders AS SELECT * FROM tpch.tiny.orders;
INSERT INTO abyss.test.orders SELECT * FROM tpch.sf3.orders;
```

Последний запрос читает 4,5 млн заказов из `tpch.sf3` и отправляет их в `abyss`, то есть измеряет скорость чтения. Для большей нагрузки берите `sf100`. Так же можно проверять РСУБД или объектное хранилище.

## Memory connector

`Memory connector` (`connector.name=memory`) работает как временная база: данные лежат в памяти и пропадают при остановке Trino. Он удобен для тестов и временных данных, например вместо внешнего источника.

> **Предупреждение:** не используйте `memory connector` для больших данных и продакшена. Данные распределены по `worker`, и сбой одного потеряет часть данных.

## Другие connector

Если нужного `connector` нет, есть четыре пути. Сообщество Trino постоянно расширяет список. Есть `connector` вне проекта: от пользователей и от вендоров баз данных (спросите владельца системы). Starburst и другие компании поставляют Trino с поддержкой и дополнительными `connector`. Наконец, можно написать свой. Авторы советуют передать его проекту: так проще поддерживать, а сообщество поможет улучшить качество.

## Итоги главы

- `Connector` переводит запросы и типы источника в таблицы и строки Trino, поэтому один SQL работает с любым источником.
- Один файл `catalog` задаёт один источник, а один `connector` можно подключить несколько раз.
- РСУБД-`connector` проталкивают в источник фильтры и столбцы (`query pushdown`). Остальное считает Trino.
- Чтобы отдать базе больше работы, используйте `view` или `query pass-through`.
- `Connector` `tpch` и `tpcds` генерируют тестовые данные для учёбы и нагрузки.
- `Hive connector` берёт метаданные из `HMS`, читает файлы напрямую и не использует Hive runtime.
- `Managed table` принадлежит Trino, у `external table` при `DROP` файлы остаются.
- Для новых данных выбирайте `lakehouse` (Iceberg, Delta Lake, Hudi), а не озеро на Hive.

## Ключевые термины

| Термин | Значение |
|---|---|
| `connector` | Модуль, который подключает Trino к источнику данных |
| `query pushdown` | Часть запроса выполняет источник |
| `query pass-through` | `Table function`: запрос на языке источника внутри SQL Trino |
| `HMS` | Сервис с метаданными таблиц Hive |
| `external table` | Таблица на чужих данных: `DROP` не удаляет файлы |
| `partition` | Часть таблицы по значению столбца, в Hive — папка `col=value` |
| `lakehouse` | `Data lake` с табличным форматом: ACID, `time travel` |

## Что это значит на практике

- Заведите отдельный `catalog` на каждую систему и ограничьте права пользователя в источнике.
- Смотрите `EXPLAIN`: он покажет, что ушло в источник.
- Тяжёлую обработку в РСУБД выносите во `view` или в `query pass-through`.
- Для данных от Spark и `ETL` берите `external table`, для данных Trino — `managed table`.
- Столбцы `partition` ставьте последними в DDL, после внешней записи вызывайте `sync_partition_metadata`.
- Новые таблицы в объектном хранилище создавайте в Iceberg или Delta Lake.

## Практика в Trino

Нужен Trino в Docker. Запустите его и откройте CLI. Блоки идут по порядку.

```bash
# не запускается: нужен Docker
docker run -d --name trino -p 8086:8080 trinodb/trino:484
docker exec -it trino trino
```

### Шаг 1. Копируем данные в memory

`Memory` — временная база, поэтому копия `tpch.tiny.orders` не оставит следов после остановки контейнера:

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch06;
DROP TABLE IF EXISTS memory.ch06.orders_copy;
CREATE TABLE memory.ch06.orders_copy AS
SELECT orderkey, custkey, orderstatus, totalprice, orderdate
FROM tpch.tiny.orders;
SELECT count(*) AS rows_in_copy, sum(totalprice) AS total FROM memory.ch06.orders_copy;
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 15000 rows
 rows_in_copy |      total      
--------------+-----------------
        15000 | 2.12739683002E9 
(1 row)
```

### Шаг 2. Проверяем

Копия должна совпадать с источником: разница должна быть 0 строк.

```sql
SELECT count(*) AS only_in_source
FROM (
  SELECT orderkey, totalprice FROM tpch.tiny.orders
  EXCEPT
  SELECT orderkey, totalprice FROM memory.ch06.orders_copy
);
```

```text
 only_in_source 
----------------
              0 
(1 row)
```

### Задания

**Задание 1.** Найдите три самых крупных клиента по сумме заказов. Заказы берите из `memory`, имена из `tpch`.

<details>
<summary>Решение</summary>

```sql
SELECT c.name, round(sum(o.totalprice), 2) AS total
FROM memory.ch06.orders_copy AS o
JOIN tpch.tiny.customer AS c ON o.custkey = c.custkey
GROUP BY c.name
ORDER BY total DESC, c.name
LIMIT 3;
```

```text
        name        |   total    
--------------------+------------
 Customer#000001489 | 5408941.28 
 Customer#000000214 | 4674894.73 
 Customer#000001396 | 4644936.89 
(3 rows)
```

Один запрос соединил два `catalog`: это `federated query`.
</details>

**Задание 2.** Посчитайте строки в `tpch.tiny.customer`, `tpcds.tiny.customer` и в копии заказов одним запросом.

<details>
<summary>Решение</summary>

```sql
SELECT source, row_count
FROM (
  SELECT 'tpch.tiny.customer' AS source, count(*) AS row_count FROM tpch.tiny.customer
  UNION ALL
  SELECT 'tpcds.tiny.customer', count(*) FROM tpcds.tiny.customer
  UNION ALL
  SELECT 'memory.ch06.orders_copy', count(*) FROM memory.ch06.orders_copy
)
ORDER BY source;
```

```text
         source          | row_count 
-------------------------+-----------
 memory.ch06.orders_copy |     15000 
 tpcds.tiny.customer     |      1000 
 tpch.tiny.customer      |      1500 
(3 rows)
```

Один запрос читает три `catalog` сразу: все они доступны одновременно.
</details>

**Задание 3.** Выполните `EXPLAIN` для `SELECT count(*) FROM tpch.tiny.orders WHERE orderkey = 1`. Найдите, как показан фильтр по `orderkey`.

<details>
<summary>Решение</summary>

```sql
EXPLAIN
SELECT count(*) FROM tpch.tiny.orders WHERE orderkey = 1;
```

```text
     └─ ScanFilterProject[table = tpch:tiny:orders, filterPredicate = (orderkey = bigint '1')]
```

Этот фильтр показан как `filterPredicate` у сканирования, а не как ограничение значений в `TableScan`, как фильтр по `orderstatus` выше.
</details>

## Вопросы для самопроверки

1. Что делает свойство `connector.name` и зачем один `connector` подключать несколько раз?
2. Что РСУБД-`connector` отправляет в PostgreSQL, а что остаётся в Trino? Как заставить базу считать больше?
3. Сколько JDBC-соединений откроет `join` двух таблиц PostgreSQL?
4. Чем `managed table` отличается от `external table`? Что будет с файлами при `DROP TABLE`?
5. `External table` с `partitioned_by` вернула 0 строк, хотя файлы есть. Почему и что делать?
6. Почему авторы советуют строить `lakehouse`, а не новое озеро на Hive?

Предыдущая: [Развёртывание в продакшене](/book-summaries/engineering/trino-the-definitive-guide/05-production-deployment/). Следующая: [Сложные connector и query federation](/book-summaries/engineering/trino-the-definitive-guide/07-advanced-connector-examples/).
