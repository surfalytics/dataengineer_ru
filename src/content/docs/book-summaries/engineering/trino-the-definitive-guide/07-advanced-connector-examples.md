---
title: "Trino: The Definitive Guide, глава 7: Сложные connector и query federation"
head:
  - tag: title
    content: "Trino: сложные connector и federation | Инжиниринг Данных"
description: "Конспект главы 7 Trino: The Definitive Guide на русском. Accumulo, Cassandra, Kafka, Elasticsearch, federated query, predicate pushdown и ETL."
sidebar:
  order: 7
  label: "7. Сложные connector"
tags:
  - books
  - trino
---

**Главная мысль:** Многие системы хранят данные не в таблицах: это key-value хранилища, потоки сообщений и документы. `Connector` для такой системы сам переводит её модель в таблицы и строки. Поэтому один SQL-запрос может соединить данные из любых источников. Это и есть `query federation`.

## О чём глава

[Глава 6](/book-summaries/engineering/trino-the-definitive-guide/06-connectors/) показала, что делает `connector`. Здесь разобраны случаи, где модель источника плохо ложится на реляционную: HBase и Accumulo, Cassandra, Kafka и Elasticsearch. Потом идут `federated query`, `predicate pushdown` и ETL.

![Connector превращает пары ключ-значение в строки таблицы](/assets/trino-the-definitive-guide/ch07-accumulo-mapping.png)

Схема показывает главное дело `connector`: источник хранит данные по-своему, а SQL нужны строки.

## HBase и Phoenix

HBase — распределённое хранилище на HDFS. Проект Apache Phoenix добавляет к нему слой SQL, а Phoenix connector открывает этот слой для Trino.

> **Пояснение:** в образе Trino 484 нет connector для Phoenix и Accumulo. Их настройки ниже взяты из книги и в 484 не заработают. Cassandra, Kafka, Elasticsearch и MongoDB в образе есть.

Нужен файл `catalog`, например `etc/catalog/bigtables.properties`:

```properties
connector.name=phoenix5
phoenix.connection-url=jdbc:phoenix:zookeeper1,zookeeper2:2181:/hbase
```

Адрес — это строка `JDBC` с узлами ZooKeeper, по которым находят узлы HBase. Схемы и таблицы Phoenix становятся `schema` и таблицами Trino (`SHOW SCHEMAS`, `SHOW TABLES`).

## Key-value хранилище: Accumulo

`Key-value store` — это система, где запись хранят и достают по уникальному ключу, как в хеш-таблице. Авторы разбирают Apache Accumulo, потому что он хорошо показывает, что должен уметь такой `connector`.

### Как Accumulo хранит данные

Accumulo — отсортированное распределённое хранилище, созданное по образцу BigTable от Google. Данные лежат на HDFS по порядку ключей. Ключ — это тройка: `row ID`, столбец и время. Первые два идут по возрастанию, время — по убыванию, поэтому новая версия стоит первой.

Логически таблица `flights` обычная: `rowid`, `flightdate`, `flightnum`, `origin`, `dest`. Но на диске каждая ячейка — отдельная пара: `rowid`, `flightdate:flightdate`, значение. Одна строка превращается в несколько пар. Чтобы получить строку, пары нужно собрать вместе. Эту работу делает `connector`: он собирает пары обратно в строки.

Метаданные таблиц Accumulo держит в ZooKeeper, и `connector` берёт их оттуда. Данные обслуживают `tablet server`: каждый хранит `tablet`, то есть горизонтальную часть таблицы. Клиент читает её прямо с него.

### Как Trino читает Accumulo

В Accumulo данные читает `Scanner`: от одного ключа до другого, и только нужные столбцы. Для нескольких диапазонов есть `BatchScanner`: он быстрее, потому что с Accumulo работают сразу много `worker`.

1. `Coordinator` получает запрос и ищет нужные диапазоны в индексе Accumulo.
2. Accumulo отдаёт `row ID`, а Trino кладёт диапазоны в `split`. Если индекс использовать нельзя, на все диапазоны одного `tablet` делается один `split`.
3. `Worker` подключаются к `tablet server` и параллельно читают данные через `BatchScanner`.
4. Данные переводятся в реляционный формат, дальше считает Trino.

![coordinator готовит split, worker читают tablet server параллельно](/assets/trino-the-definitive-guide/ch07-accumulo-parallel.png)

Схема показывает путь запроса: индекс берут из ZooKeeper, а данные тянут `worker` напрямую с `tablet server`.

Отправить SQL в Accumulo нельзя. Поэтому вместо `SQL pushdown` этот `connector` отсекает лишние столбцы иначе: через API Accumulo он указывает, какие столбцы читать.

### Connector для Accumulo

В файле `etc/catalog/accumulo.properties` задают экземпляр Accumulo и ZooKeeper:

```properties
connector.name=accumulo
accumulo.instance=accumulo
accumulo.zookeepers=zookeeper.example.com:2181
accumulo.username=user
accumulo.password=password
```

Обычный `CREATE TABLE` в Trino создаёт таблицу в Accumulo и метаданные в ZooKeeper. Свойство `column_mapping` задаёт `column family`: так столбцы, которые читают вместе, лежат на диске рядом. Без него Trino называет `column family` так же, как столбец. Это видно в `DESCRIBE`.

Таблицы бывают двух видов. Для `managed table` команда `DROP` удаляет данные, а для `external table` только метаданные. Таблица второго вида подключает уже существующие данные, поэтому ей нужны `external = true` и `column_mapping`. Чтобы добавить столбец, `external table` удаляют и создают заново: данные не теряются, потому что у строк Accumulo может быть разный набор столбцов.

```sql
-- не запускается: нужен Accumulo
CREATE TABLE accumulo.ontime.flights (
    rowid VARCHAR,
    flightdate VARCHAR,
    flightnum INTEGER,
    origin VARCHAR,
    dest VARCHAR
)
WITH (
    external = true,
    column_mapping = 'origin:location:origin,dest:location:dest'
);
```

Здесь `column family` называется `location`. `INSERT` работает, но пишет медленно: для скорости нужны родные API Accumulo.

### Predicate pushdown в Accumulo

Trino умеет использовать вторичные индексы Accumulo. Для этого на каждый `tablet server` копируют JAR с собственным iterator в `$ACCUMULO_HOME/lib/ext`. Индекс хранит `row ID`, по которым потом читают значения. Возьмём запрос:

```sql
-- не запускается: нужен Accumulo
SELECT flightnum, origin
FROM flights
WHERE flightdate BETWEEN DATE '2019-10-01' AND DATE '2019-11-05'
AND origin = 'BOS';
```

Без индекса Trino читает весь `tablet` и фильтрует сам. С индексом `coordinator` ищет `row ID` по `flightdate` и по `origin`, берёт пересечение и кладёт в `split`. `Worker` читает только эти строки: в примере книги остаются 1234 и 5678. Индексы включает свойство таблицы: `WITH (index_columns = 'flightdate,origin')`.

## Cassandra

Apache Cassandra — распределённое wide column хранилище с отказоустойчивостью и линейным масштабированием. Работают с ним на языке CQL. Он похож на SQL, но в нём нет, например, `join`, поэтому стандартные SQL-инструменты не подходят. `Connector` даёт к Cassandra обычный SQL. Минимальный файл `etc/catalog/sitedata.properties`:

```properties
connector.name=cassandra
cassandra.contact-points=sitedata.example.com
```

`Keyspace`, например `cart`, становится `schema`, и таблицы читают обычным SQL: `SELECT * FROM sitedata.cart.users`.

## Kafka

Потоковые системы и `pub/sub` работают в реальном времени: издатели пишут сообщения, подписчики читают. Kafka создали в LinkedIn для высокой пропускной способности и малой задержки. `Connector` обычно читает из Kafka, но может и публиковать.

Главный сценарий — `ad hoc` запросы к живым `topic`. Аналитик смотрит, какие данные сейчас идут через систему, и ему хватает SQL. Реже данные переносят: `CTAS` или `INSERT SELECT` читает `topic`, преобразует и пишет в HDFS или S3. Содержимое `topic` постоянно меняется, а перенос сохраняет то, что через него прошло. Оттуда данные идут в BI-инструменты ([глава 11](/book-summaries/engineering/trino-the-definitive-guide/11-integrations/)).

Файл `etc/catalog/trafficstream.properties` указывает `cluster` Kafka и список `topic`:

```properties
connector.name=kafka
kafka.table-names=web.pages,web.users
kafka.nodes=trafficstream.example.com:9092
```

Каждый `topic` становится таблицей, каждое сообщение — строкой, и таблица всегда показывает весь `topic`. Перенос начинают с `CTAS`, а потом догружают `INSERT SELECT`:

```sql
-- не запускается: нужны Kafka и HDFS
CREATE TABLE hdfs.web.pages
WITH (format = 'ORC', partitioned_by = ARRAY['view_date'])
AS
SELECT * FROM trafficstream.web.pages;

INSERT INTO hdfs.web.pages
SELECT * FROM trafficstream.web.pages;
```

![Trino читает Kafka topic и пишет в постоянное хранилище](/assets/trino-the-definitive-guide/ch07-kafka-ctas.png)

Схема показывает перенос: Airflow по расписанию запускает `INSERT`, а Trino читает `topic` и пишет в хранилище.

Чтобы не копировать сообщение дважды, используют внутренние столбцы `_partition_id`, `_partition_offset`, `_segment_start`, `_segment_end` и `_segment_count`. Строение `topic` как таблицы описывает JSON-файл `etc/kafka/web.pages.json`. Есть декодеры Raw, JSON, CSV и Avro.

## Elasticsearch

Elasticsearch и MongoDB хранят JSON-подобные документы. Elasticsearch лучше подходит для индексации и поиска, MongoDB — хранилище общего назначения. Родного SQL у них нет, и `connector` его даёт.

В Elasticsearch часто лежат большие наборы логов и событий. Elasticsearch и Trino масштабируются горизонтально: Elasticsearch делит index на `shard` по узлам, а Trino делит запрос по `worker`.

### Настройка и использование

Нужен файл `etc/catalog/search.properties`:

```properties
connector.name=elasticsearch
elasticsearch.host=searchcluster.example.com
```

Порт и `schema` берутся по умолчанию. `Connector` сам анализирует каждый index и делает из него таблицу в `schema` по умолчанию, с вложенными структурами и типами `row`. Index `server` сразу доступен как таблица, а структуру показывает `DESCRIBE search.default.server`. Поля часто содержат массивы. Если Trino их не угадал, это задают в mapping index. Скрытое поле `_source` хранит исходный JSON: его разбирают JSON-функциями ([глава 9](/book-summaries/engineering/trino-the-definitive-guide/09-advanced-sql/)) и типами-коллекциями ([глава 8](/book-summaries/engineering/trino-the-definitive-guide/08-using-sql/)).

### Как выполняется запрос

Trino спрашивает у Elasticsearch список `shard` и строит по нему план. Запрос делится на `split`, каждый идёт на свой `shard`, все параллельно. Потом Trino собирает результат. Поэтому SQL через Trino может быть быстрее, чем сам Elasticsearch.

### Полнотекстовый поиск

Строку запроса Elasticsearch кладут прямо в имя таблицы. Пусть в index `blogs` лежат посты с несколькими полями. Такой запрос ищет `trino` по всем полям:

```sql
-- не запускается: нужен Elasticsearch
SELECT * FROM "blogs: +trino";
```

Синтаксис Elasticsearch позволяет, например, задавать вес терминам. `Connector` работает и с OpenSearch от Amazon, включая AWS IAM.

## Query federation в Trino

`Federated query` — это запрос, который трогает данные более чем в одном источнике. Например, можно соединить PostgreSQL и MySQL. Сильнее эффект, когда реляционные данные из `data warehouse` соединяют с `data lake`, `key-value` хранилищем или NoSQL.

### Пример: полёты и справочники

Набор данных о полётах описан в [главе 1](/book-summaries/engineering/trino-the-definitive-guide/01-introducing-trino/). Он лежит в S3, и Trino читает его через `Hive connector`. Запрос «10 перевозчиков с наибольшим числом рейсов» даёт лидеров WN (24 096 231 рейс), DL (21 598 986) и AA (18 942 178). Запрос по аэропортам даёт ATL (8 867 847 вылетов), ORD и DFW. Но это коды, и понятны они только знатокам.

Расшифровки есть в PostgreSQL: таблица `carrier` хранит `code` и `description`, таблица `airport` — `code`, `name` и `city`. Достаточно соединить их с данными в S3:

```sql
-- не запускается: нужны S3 с данными о полётах и PostgreSQL
SELECT f.uniquecarrier, c.description, count(*) AS ct
FROM datalake.ontime.flights_orc f,
    postgresql.airline.carrier c
WHERE c.code = f.uniquecarrier
GROUP BY f.uniquecarrier, c.description
ORDER BY count(*) DESC
LIMIT 10;
```

Теперь WN показан как Southwest Airlines Co., а ATL — как Hartsfield-Jackson Atlanta International. Один запрос соединил S3 и PostgreSQL.

Имена таблиц в таком запросе должны быть полными: `catalog.schema.table`. После `USE` короткое имя ищется в `catalog` и `schema` по умолчанию, а для другого `catalog` будет ошибка. Авторы советуют писать полные имена всегда, когда таблица вне области по умолчанию.

Тот же приём работает и у нас без S3 и PostgreSQL. У заказов в `tpch.tiny` есть код статуса `F`, `O` или `P`. Справочник положим в `memory`:

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch07;
DROP TABLE IF EXISTS memory.ch07.order_status;
CREATE TABLE memory.ch07.order_status AS
SELECT * FROM (VALUES
    ('F', 'Выполнен'),
    ('O', 'Открыт'),
    ('P', 'В обработке')
) AS t (code, description);

SELECT o.orderstatus, s.description, count(*) AS orders
FROM tpch.tiny.orders AS o, memory.ch07.order_status AS s
WHERE s.code = o.orderstatus
GROUP BY o.orderstatus, s.description
ORDER BY orders DESC;
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 3 rows
 orderstatus | description | orders
-------------+-------------+--------
 O           | Открыт      |   7333
 F           | Выполнен    |   7304
 P           | В обработке |    363
(3 rows)
```

Trino соединил два `catalog` в одном запросе.

### Как это устроено

Trino координирует гибридное выполнение. `Hive connector` читает файлы напрямую из HDFS, S3 или Azure. RDBMS `connector` перекладывает часть работы на саму базу. Возьмём запрос по аэропортам и добавим предикат `c.state = 'AK'`. Здесь буквой c обозначена таблица аэропортов в PostgreSQL, и нужны только аэропорты Аляски.

В логическом плане ([глава 4](/book-summaries/engineering/trino-the-definitive-guide/04-architecture/)) сканируются обе таблицы. К `airport` фильтр применяется до `join`. Потом идут агрегация и `TopN`, который делает `ORDER BY` и `LIMIT` вместе.

![Логический план federated query: фильтр применяется к airport до join](/assets/trino-the-definitive-guide/ch07-federated-plan.png)

Схема показывает порядок операторов.

В PostgreSQL Trino ходит по `JDBC`. Наивный запрос — `SELECT * FROM airline.airport`. Но оптимизатор уменьшает передачу данных: берёт только нужные столбцы и проталкивает предикат в базу, то есть отправляет `SELECT code, city, name FROM airline.airport WHERE state = 'AK'`. Остальное доделывает Trino. Это и есть `predicate pushdown`.

Что уходит в базу, а что остаётся в Trino, показывает схема в [главе 6](/book-summaries/engineering/trino-the-definitive-guide/06-connectors/).

Простые запросы вроде `SELECT * FROM public.airport` уходят в источник целиком, а Trino лишь передаёт результат. Можно ли протолкнуть более сложный SQL, зависит от `connector`. Например, PostgreSQL `connector` отправляет в базу `join`, если обе таблицы лежат в PostgreSQL: тогда данные вообще не идут в Trino. Многие агрегатные функции он тоже проталкивает. Другие так умеют не всегда.

`Pushdown` видно в `EXPLAIN`. Источник `tpch` берёт условие по `orderstatus` прямо в чтение, а остальное оставляет Trino:

```sql
EXPLAIN
SELECT orderkey, totalprice
FROM tpch.tiny.orders
WHERE orderstatus = 'F' AND totalprice > 400000;
```

```text
                                                                    Query Plan
--------------------------------------------------------------------------------------------------------------------------------------------------
 Trino version: 484
 Fragment 0 [tpch:orders:15000]
     Output layout: [orderkey, totalprice]
     Output partitioning: SINGLE []
     Output[columnNames = [orderkey, totalprice]]
     │   Layout: [orderkey:bigint, totalprice:double]
     │   Estimates: {rows: 150 (2.63kB), cpu: 0, memory: 0B, network: 0B}
     └─ ScanFilter[table = tpch:tiny:orders, filterPredicate = (double '400000.0' < totalprice)]
            Layout: [orderkey:bigint, totalprice:double]
            Estimates: {rows: 7304 (128.39kB), cpu: 128.39k, memory: 0B, network: 0B}/{rows: 150 (2.63kB), cpu: 128.39k, memory: 0B, network: 0B}
            totalprice := tpch:totalprice
            orderkey := tpch:orderkey
            tpch:orderstatus
                :: [[F]]


(1 row)
```

Условие `orderstatus = 'F'` ушло в чтение (`:: [[F]]`), а `totalprice` осталось в `filterPredicate`.

## ETL и federated query

`ETL` — это копирование данных из источников в другое хранилище, часто с преобразованием: убрать столбцы, посчитать, очистить, соединить, заранее агрегировать. Если преобразование идёт после загрузки, это `ELT`. Trino подходит для обоих.

Он не задуман как полная замена коммерческому ETL, но часто избавляет от ETL: данные читают там, где они лежат, и процесс проще. Иногда копировать всё же нужно, например ради заранее агрегированных данных или чтобы не нагружать источник. Тогда помогают `CTAS` и `INSERT SELECT`. Trino служит движком для ETL-задач, которыми управляют другие инструменты.

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch07;
DROP TABLE IF EXISTS memory.ch07.orders_copy;

-- Extract + Load: первая порция (CTAS)
CREATE TABLE memory.ch07.orders_copy AS
SELECT orderkey, orderdate, orderstatus, totalprice
FROM tpch.tiny.orders
WHERE orderdate < DATE '1995-01-01';

-- Следующая порция (INSERT SELECT)
INSERT INTO memory.ch07.orders_copy
SELECT orderkey, orderdate, orderstatus, totalprice
FROM tpch.tiny.orders
WHERE orderdate >= DATE '1995-01-01' AND orderdate < DATE '1996-01-01';

SELECT count(*) AS rows_loaded, min(orderdate) AS first_day, max(orderdate) AS last_day
FROM memory.ch07.orders_copy;
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 6866 rows
INSERT: 2204 rows
 rows_loaded | first_day  |  last_day
-------------+------------+------------
        9070 | 1992-01-01 | 1995-12-31
(1 row)
```

`CTAS` создал таблицу с заказами до 1995 года, `INSERT SELECT` добавил 1995 год. Чтобы повторный запуск не плодил дубли, как и с Kafka, хранят `watermark`: последнюю загруженную дату. Каждый запуск берёт только строки новее неё:

```python
"""Глава 7: инкрементальная загрузка с водяной меткой (watermark), как с offset в Kafka."""
import trino

conn = trino.dbapi.connect(host="localhost", port=8086, user="demo")
cur = conn.cursor()


def run(sql):
    cur.execute(sql)
    return cur.fetchall()


run("CREATE SCHEMA IF NOT EXISTS memory.ch07")
run("DROP TABLE IF EXISTS memory.ch07.orders_inc")
run("""CREATE TABLE memory.ch07.orders_inc AS
       SELECT orderkey, orderdate, totalprice FROM tpch.tiny.orders WHERE false""")


def load_new(source_cutoff):
    """Грузит только строки новее водяной метки. source_cutoff имитирует, сколько данных уже пришло."""
    mark = run("SELECT coalesce(max(orderdate), DATE '1900-01-01') FROM memory.ch07.orders_inc")[0][0]
    run(f"""INSERT INTO memory.ch07.orders_inc
            SELECT orderkey, orderdate, totalprice FROM tpch.tiny.orders
            WHERE orderdate > DATE '{mark}' AND orderdate < DATE '{source_cutoff}'""")
    total = run("SELECT count(*) FROM memory.ch07.orders_inc")[0][0]
    return mark, total


for cutoff in ["1995-01-01", "1997-01-01", "1997-01-01"]:
    mark, total = load_new(cutoff)
    print(f"источник до {cutoff}: метка была {mark}, строк в таблице {total}")
```

```text
источник до 1995-01-01: метка была 1900-01-01, строк в таблице 6866
источник до 1997-01-01: метка была 1994-12-31, строк в таблице 11367
источник до 1997-01-01: метка была 1996-12-31, строк в таблице 11367
```

Большое преимущество Trino — поддержка источников, которые не относятся к реляционным базам. `Fault-tolerant execution` (`FTE`) делает его полноценным движком ETL для `lakehouse`. Вместе с dbt, Flink и Airflow Trino становится основой платформ данных.

## Итоги главы

- Сложные `connector` переводят чужую модель (пары ключ-значение, сообщения, документы) в таблицы Trino.
- Accumulo читают через `BatchScanner`: `coordinator` кладёт диапазоны `row ID` в `split`, `worker` параллельно читают `tablet server`.
- Индексы Accumulo (`index_columns`) включают `predicate pushdown` и сокращают читаемые диапазоны.
- Cassandra открывается как SQL, Kafka `topic` становится таблицей, Elasticsearch читают по `shard` параллельно.
- `Federated query` соединяет разные системы, и таблицы вне `catalog` по умолчанию нужно называть полностью.
- Оптимизатор проталкивает в источник столбцы и фильтры, но глубину решает `connector`.
- Trino помогает обойтись без ETL, а когда ETL нужен, его делают `CTAS` и `INSERT SELECT`.

## Ключевые термины

| Термин | Значение |
|---|---|
| `federated query` | Запрос к нескольким источникам сразу |
| `key-value store` | Хранилище, где записи достают по уникальному ключу |
| `row ID` | Часть ключа Accumulo, по которой сортируют строки |
| `topic` | Поток сообщений Kafka, в Trino это таблица |
| `shard` | Часть index Elasticsearch на одном узле |
| `watermark` | Метка последней загруженной строки |

## Что это значит на практике

- Для Accumulo включайте `index_columns` на столбцах из `WHERE`: без индекса читается весь `tablet`.
- При загрузке из Kafka храните смещение или дату последней строки, иначе будут дубли.
- В `federated query` пишите полные имена `catalog.schema.table`.
- Проверяйте `pushdown` через `EXPLAIN`: фильтр в `filterPredicate` значит, что источник отдаёт лишние строки.

## Практика в Trino

Нужен запущенный Trino, скрипты лежат в `scripts/trino-code/`. SQL запускают так: `scripts/trino-code/trino-sql < файл.sql`. Данные берём из `tpch.tiny`, свои таблицы кладём в `memory.ch07`.

### Шаг 1. Создаём справочник команд

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch07;
DROP TABLE IF EXISTS memory.ch07.team;
CREATE TABLE memory.ch07.team AS
SELECT * FROM (VALUES
    ('1-URGENT', 'Команда A'),
    ('2-HIGH', 'Команда A'),
    ('3-MEDIUM', 'Команда B'),
    ('4-NOT SPECIFIED', 'Команда B'),
    ('5-LOW', 'Команда B')
) AS t (priority, team);
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 5 rows
```

### Шаг 2. Проверяем

Должно быть 5 строк и 5 приоритетов.

```sql
SELECT count(*) AS rows_in_team, count(DISTINCT priority) AS priorities FROM memory.ch07.team;
```

```text
 rows_in_team | priorities
--------------+------------
            5 |          5
(1 row)
```

### Задания

**Задание 1.** Соедините `tpch.tiny.orders` со справочником `team`. Для каждой команды выведите число заказов и выручку (`totalprice`), округлённую до целого.

<details><summary>Решение</summary>

```sql
SELECT t.team, count(*) AS orders, CAST(round(sum(o.totalprice)) AS bigint) AS revenue
FROM tpch.tiny.orders AS o
JOIN memory.ch07.team AS t ON o.orderpriority = t.priority
GROUP BY t.team
ORDER BY t.team;
```

```text
   team    | orders |  revenue
-----------+--------+------------
 Команда A |   6085 |  860536517
 Команда B |   8915 | 1266860313
(2 rows)
```

</details>

**Задание 2.** Выполните `EXPLAIN` для заказов со статусом `O` и приоритетом `1-URGENT`. Какое условие ушло в чтение таблицы, а какое осталось Trino?

<details><summary>Решение</summary>

```sql
EXPLAIN
SELECT orderkey
FROM tpch.tiny.orders
WHERE orderstatus = 'O' AND orderpriority = '1-URGENT';
```

```text
                                                                                       Query Plan
-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
 Trino version: 484
 Fragment 0 [tpch:orders:15000]
     Output layout: [orderkey]
     Output partitioning: SINGLE []
     Output[columnNames = [orderkey]]
     │   Layout: [orderkey:bigint]
     │   Estimates: {rows: ? (?), cpu: 0, memory: 0B, network: 0B}
     └─ ScanFilterProject[table = tpch:tiny:orders, filterPredicate = (orderpriority = varchar(15) '1-URGENT')]
            Layout: [orderkey:bigint]
            Estimates: {rows: 7333 (64.45kB), cpu: 100.30k, memory: 0B, network: 0B}/{rows: ? (?), cpu: 100.30k, memory: 0B, network: 0B}/{rows: ? (?), cpu: ?, memory: 0B, network: 0B}
            orderpriority := tpch:orderpriority
            orderkey := tpch:orderkey
            tpch:orderstatus
                :: [[O]]


(1 row)
```

Статус ушёл в чтение (`:: [[O]]`). Условие по `orderpriority` осталось в `filterPredicate`: его проверяет Trino.

</details>

**Задание 3.** Скопируйте в `memory.ch07.customers_copy` клиентов с `custkey` до 1000, потом дважды догрузите новых клиентов без дублей. Сравните число строк и число разных `custkey`.

<details><summary>Решение</summary>

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch07;
DROP TABLE IF EXISTS memory.ch07.customers_copy;
CREATE TABLE memory.ch07.customers_copy AS
SELECT custkey, name, nationkey FROM tpch.tiny.customer WHERE custkey <= 1000;

INSERT INTO memory.ch07.customers_copy
SELECT custkey, name, nationkey FROM tpch.tiny.customer
WHERE custkey > (SELECT max(custkey) FROM memory.ch07.customers_copy);

INSERT INTO memory.ch07.customers_copy
SELECT custkey, name, nationkey FROM tpch.tiny.customer
WHERE custkey > (SELECT max(custkey) FROM memory.ch07.customers_copy);

SELECT count(*) AS total, count(DISTINCT custkey) AS uniq FROM memory.ch07.customers_copy;
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 1000 rows
INSERT: 500 rows
INSERT: 0 rows
 total | uniq
-------+------
  1500 | 1500
(1 row)
```

Первая догрузка добавила 500 строк, вторая ничего: условие `custkey > max(custkey)` отсекает загруженное. Дублей нет.

</details>

## Вопросы для самопроверки

1. Почему Accumulo нельзя читать как обычную таблицу и что делает `connector`?
2. Как в чтении через `BatchScanner` участвуют `coordinator` и `worker`?
3. Когда индекс Accumulo помогает запросу и что происходит без него?
4. Почему Trino с Elasticsearch может быть быстрее, чем один Elasticsearch?
5. Как загрузить данные из Kafka `topic` без дублей?
6. Зачем нужны полные имена в `federated query` и что делает оптимизатор, чтобы передавать меньше данных?

Предыдущая: [Подключение источников через connector](/book-summaries/engineering/trino-the-definitive-guide/06-connectors/). Следующая: [SQL в Trino](/book-summaries/engineering/trino-the-definitive-guide/08-using-sql/).
