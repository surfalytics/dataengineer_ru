---
title: "Trino: The Definitive Guide, глава 1: Введение в Trino"
head:
  - tag: title
    content: "Что такое Trino и зачем он нужен | Инжиниринг Данных"
description: "Конспект главы 1 Trino: The Definitive Guide на русском. SQL-on-Anything, federated query, разделение хранения и вычислений, сценарии, история Presto и Trino."
sidebar:
  order: 1
  label: "1. Введение в Trino"
tags:
  - books
  - trino
---

**Главная мысль:** Trino — это распределённый движок SQL-запросов (`query engine`). Он читает данные там, где они лежат: в объектном хранилище, в реляционных базах, в NoSQL. Свои данные он не хранит, поэтому один стандартный SQL открывает доступ ко всем источникам сразу.

## О чём глава

Это первая глава книги, поэтому она отвечает на вопрос «зачем нужен Trino». Авторы описывают проблему больших данных, свойства Trino, сценарии использования, ресурсы проекта, учебные наборы данных и историю от Presto до Trino. Глава 2 покажет, как установить Trino и выполнить первый запрос.

![Trino принимает SQL от клиентов и читает данные из разных источников на месте](/assets/trino-the-definitive-guide/ch01-sql-on-anything.png)

Схема показывает главную идею: клиенты говорят с Trino на одном SQL, а Trino сам ходит в каждый источник.

## Проблемы больших данных

Данных становится всё больше. Авторы выделяют четыре проблемы.

- **Разнообразие хранилищ.** Реляционные, NoSQL, документные базы, `key-value` и объектное хранение нужны организации одновременно. 
- **Разные языки запросов.** У нишевых систем свои языки, а аналитики и BI-инструменты работают на SQL.
- **Силосы.** Данные разбросаны по системам, часть из них медленная или не масштабируется горизонтально. Поэтому данные годятся для меньшего числа задач и людей, и польза от них падает.
- **Дорогие решения.** Большое `data warehouse` дорого и медленно. `Data lake` часто становится свалкой. `Lakehouse` тоже не станет единственным решением: данные всё равно останутся в разных системах.

Отсюда вывод авторов: нужна система, которая позволит извлечь пользу из всех этих данных.

## Trino как ответ

Trino — это открытый распределённый движок SQL-запросов. Его написали с нуля для запросов к разнородным источникам от гигабайтов до петабайтов. Он снимает ложный выбор между быстрой аналитикой на дорогом коммерческом продукте и медленным «бесплатным» решением, которому нужно много железа.

### Производительность и масштаб

Trino выполняет запросы распределённо. Если вы запрашиваете терабайты или петабайты в `HDFS` или `S3` через инструменты вроде `Hive`, Trino задуман как более быстрая замена им: время ответа от миллисекунд до минут. Trino говорит на SQL и подходит для `OLAP` (`online analytical processing`): агрегации и отчёты.

Но Trino — не база данных, потому что у него нет своего хранилища. Он не заменяет PostgreSQL или Oracle и не рассчитан на `OLTP` (`online transaction processing`).

Внутри Trino использует параллельную обработку в памяти, потоковую передачу данных между узлами и генерацию байткода Java. Для пользователя итог такой: быстрые ответы за малую долю стоимости других решений.

### SQL-on-Anything

Trino задумывали для HDFS, но он умеет больше: читает объектные хранилища, реляционные базы (`RDBMS`), NoSQL и другие системы. Он запрашивает данные там, где они лежат, и не требует переносить их в одно место. Поэтому он может заменить тяжёлые процессы `ETL` или хотя бы ускорить их вместе с `dbt`.

Список источников длинный:

| Тип | Примеры |
|---|---|
| Объектное хранилище | Amazon S3, Azure Blob Storage, Google Cloud Storage, MinIO, Ceph (форматы Hive, Delta Lake, Iceberg) |
| Реляционные базы | SQL Server, PostgreSQL, MySQL, Oracle, Teradata, Redshift |
| NoSQL и потоки | Cassandra, Kafka, MongoDB, Elasticsearch |

Пользователь не учит новые языки: хватает SQL и привычных BI-инструментов.

### Разделение хранения и вычислений

Trino не хранит данные, поэтому вычисления и хранение масштабируются отдельно. Вычислительный слой — это Trino, слой хранения — источники. Число узлов меняют по спросу, а данные не двигаются. Так железо подбирают под реальную нагрузку и снижают стоимость.

![Worker добавляют по нагрузке, а данные остаются на месте в своих системах](/assets/trino-the-definitive-guide/ch01-compute-storage.png)

`Worker` — это узел Trino, который выполняет работу над запросом. Устройство узлов разбирает [глава 4](/book-summaries/engineering/trino-the-definitive-guide/04-architecture/).

## Сценарии использования

Большинство команд начинают с одного небольшого сценария, а потом их число растёт.

### Единая точка доступа к SQL-аналитике

В организации обычно работает много реляционных баз. Аналитик не знает, где лежат данные; для каждой базы нужны своё подключение и диалект SQL; без хранилища данные разных систем в одном запросе не объединить. Trino подключает все базы в одном месте. Запросы идут на стандартном SQL, а BI-инструменты указывают на одну систему.

### Доступ к хранилищу и к исходным системам

Данные из многих баз проходят `ETL` и попадают в большое `data warehouse`. Но у инструментов и запросов появляется ещё одна точка входа, кроме самих баз, а нужных данных в хранилище может не быть: добавлять их долго и дорого. Trino подключает `data warehouse` как обычный источник. Вы работаете с ним и с исходными базами в одной системе, в том числе в одном запросе.

### SQL-доступ к чему угодно

Данные лежат в объектных хранилищах, `key-value`, документных и графовых базах, потоках событий, и у каждой системы свои инструменты. Поэтому вы изучаете данные лишь поверхностно и не видите полной картины. Trino подключает все эти системы и открывает их через ANSI SQL.

### Federated queries

Часто нужно объединить данные из нескольких силосов. Для этого есть `federated query` — запрос, который в одном выражении использует базы и `schema` из разных систем. Например, можно связать поведение пользователей из объектного хранилища с клиентами из РСУБД и добавить данные из `key-value`.

![Один запрос читает три разные системы и соединяет их в Trino](/assets/trino-the-definitive-guide/ch01-federated-query.png)

### `Semantic layer` и виртуальное `data warehouse`

У `data warehouse` есть цена: дорогой проект, отдельные команды для хранилища и ETL, бюрократия при загрузке. Trino можно использовать как виртуальное `data warehouse`: подключить базы как источники и задать `semantic layer` одним инструментом на SQL. Данные не копируют заранее. Так можно усилить имеющееся хранилище или вовсе не строить новое.

### Движок запросов к `data lake`

`Data lake` — это большое HDFS или другое объектное хранилище, куда сбрасывают данные без мысли о доступе. Trino делает его полезным. Он родился в Facebook как способ запрашивать огромное Hadoop-хранилище быстрее, чем `Hive`. Сегодня его `Hive connector` работает с любым объектным хранилищем, не только с HDFS. Форматы Delta Lake и Iceberg сделали озёра удобнее, и возник термин `lakehouse`. Для них у Trino есть свои `connector`.

### Конвертация SQL и ETL

Trino умеет переносить данные: прочитать, преобразовать функциями SQL и записать в тот же или другой источник. Часто данные из рабочей РСУБД или Kafka переносят в `data lake`, чтобы разгрузить базу. С `fault-tolerant execution` на современных `lakehouse` Trino — хороший выбор для этого.

Пример: `CTAS` читает `tpch`, считает заказы по годам и сохраняет результат в `memory`.

```sql
DROP TABLE IF EXISTS memory.ch01.orders_by_year;
CREATE TABLE memory.ch01.orders_by_year AS
SELECT year(orderdate) AS order_year,
       count(*) AS orders_count,
       round(avg(totalprice)) AS avg_price
FROM tpch.tiny.orders
GROUP BY year(orderdate);

SELECT * FROM memory.ch01.orders_by_year ORDER BY order_year;
```

```text
 order_year | orders_count | avg_price 
------------+--------------+-----------
       1992 |         2256 |  142289.0 
       1993 |         2307 |  142725.0 
       1994 |         2303 |  142854.0 
       1995 |         2204 |  143415.0 
       1996 |         2297 |  141264.0 
       1997 |         2287 |  140021.0 
       1998 |         1346 |  139177.0 
(7 rows)
```

### Быстрые ответы и лучшие выводы

Копировать данные дорого, а тяжёлый расчёт может идти днями. Trino по своему устройству не копирует данные, а параллельность и оптимизации ускоряют анализ. Запрос, который шёл три дня, а теперь идёт 15 минут, стоит запускать.

### Большие данные, ML и AI

Trino открывает данные SQL-инструментам и масштабируется на огромные наборы, поэтому он подходит для статистики, ML и AI, в том числе с поддержкой R.

### Другие сценарии

Примеры известных компаний авторы вынесли в главу 13.

## Ресурсы Trino

- **Сайт** [trino.io](https://trino.io): документация, блог, записи Trino Community Broadcast. Проектом управляет Trino Software Foundation.
- **Документация** [trino.io/docs](https://trino.io/docs): обзоры, справочник SQL, `connector`, настройка, заметки о релизах.
- **Чат** [trinodb.slack.com](https://trinodb.slack.com): помощь новичкам, баги, релизы, разработка. Авторы бывают там почти каждый день.
- **Код** [github.com/trinodb/trino](https://github.com/trinodb/trino) под лицензией Apache 2.0. Релизы частые. Книга использует версию 392, на новых версиях всё должно работать так же, но смотрите заметки о релизах.
- **Вклад в проект.** Developer Guide, тикеты с меткой `good first issue`, подпись `CLA`. Пригодятся и статьи, доклады, свои плагины.
- **Репозиторий книги** [trinodb/trino-the-definitive-guide](https://github.com/trinodb/trino-the-definitive-guide): конфигурации, запросы, данные.

> **Пояснение:** в книге все примеры идут на версии 392. Код в этом конспекте выполнен на Trino 484. Для новых версий нужна более свежая Java, чем Java 17 из книги, поэтому смотрите требования в документации.

### Набор данных Iris

В следующих главах встречается учебный набор Iris: одна таблица из 150 строк (размеры чашелистика и лепестка, вид цветка). На нём удобно пробовать запросы. CSV и SQL-файл лежат в репозитории книги. Скопируйте `etc/catalog/brain.properties` в свою установку и перезапустите Trino. Файл задаёт `catalog` `brain` на основе `memory` `connector`:

```properties
connector.name=memory
```

Затем загрузите данные и проверьте их:

```bash
trino -f iris-data-set/iris-data-set.sql
trino --execute 'SELECT * FROM brain.default.iris;'
```

Запросы к набору есть в главах 8 и 9.

### Набор данных о полётах

Второй набор сложнее: справочники перевозчиков и аэропортов и данные о рейсах из FAA. Он нужен для `join` и `federated query`. Инструкции по импорту в разные базы лежат в папке `flight-data-set` репозитория книги.

## Краткая история Trino

- **2008–2012:** Facebook открыл `Hive`, но к 2012 году хранилище в 250 ПБ и десятки тысяч запросов в день упёрлись в его предел. Hive не годился для интерактивных запросов и не читал другие источники. Четверо инженеров начали Presto.
- **Идея Presto:** читать данные там, где они лежат, через подключаемые `connector`. Один из первых — `Hive connector`.
- **2013:** запуск в Facebook, осенью открытый код. Подключились Netflix, LinkedIn, Treasure Data.
- **2015–2017:** Teradata выделила 20 инженеров, Amazon добавил Presto в EMR и выпустил Athena, появилась Starburst.
- **Конец 2018:** создатели ушли из Facebook и основали Presto Software Foundation. Проект стал PrestoSQL.
- **Конец 2020:** чтобы убрать путаницу с PrestoDB, проект переименовали в Trino. Последний релиз PrestoSQL — 350, с 351 релизы называются Trino. Талисман — Commander Bun Bun.

Сегодня проект развивают разработчики многих компаний.

## Итоги главы

- Trino — открытый распределённый движок SQL-запросов для данных от гигабайтов до петабайтов.
- Это не база данных: хранилища нет, `OLTP` не поддерживается.
- Trino запрашивает данные на месте, поэтому заменяет или сокращает тяжёлые процессы `ETL`.
- Он подключает объектные хранилища, реляционные базы и NoSQL: у аналитиков один SQL для всего.
- Хранение и вычисления разделены и масштабируются независимо.
- `Federated query` объединяет данные разных систем одним запросом.
- Trino служит виртуальным `data warehouse` и движком запросов для `data lake` и `lakehouse`.
- Он вырос из Presto в Facebook, а в конце 2020 года получил имя Trino.

## Ключевые термины

| Термин | Значение |
|---|---|
| `query engine` | Распределённый движок SQL-запросов. Читает и считает, но данные не хранит |
| `SQL-on-Anything` | Один SQL поверх объектных хранилищ, РСУБД, NoSQL и других систем |
| `federated query` | Запрос, который в одном выражении читает несколько разных источников |
| `catalog` | Настроенный `connector` с именем, первый уровень имени `catalog.schema.table` |
| `OLAP` / `OLTP` | Аналитические запросы по большим данным / частые мелкие транзакции |
| `lakehouse` | Данные в объектном хранилище плюс табличный формат (Iceberg, Delta Lake) |
| `semantic layer` | Единый слой понятных таблиц поверх источников |

## Что это значит на практике

- Прежде чем копировать данные в `data warehouse`, проверьте: может быть, хватит запроса через Trino прямо к источнику.
- Не ждите от Trino поведения базы: для `OLTP` и хранения нужна другая система.
- Подключайте BI-инструменты к Trino, а не к каждой базе: так у аналитиков один диалект SQL.
- Для учебных запросов берите `catalog` `tpch` и `memory`: ничего скачивать не нужно.

## Практика в Trino

Запустите Trino в Docker и откройте CLI: `docker run --name trino -d -p 8080:8080 trinodb/trino`, затем `docker exec -it trino trino`. Подробности в [главе 2](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/). Блоки идут по порядку в одной сессии.

### Шаг 1. Смотрим, какие источники есть

В Trino есть тестовые `catalog`: `tpch` и `tpcds` генерируют данные сами, `memory` хранит таблицы в памяти.

```sql
SHOW CATALOGS;
SHOW TABLES FROM tpch.tiny;
SELECT count(*) AS orders_count FROM tpch.tiny.orders;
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
  Table   
----------
 customer 
 lineitem 
 nation   
 orders   
 part     
 partsupp 
 region   
 supplier 
(8 rows)
 orders_count 
--------------
        15000 
(1 row)
```

### Шаг 2. Federated query из двух `catalog`

Создадим в `memory` маленькую таблицу менеджеров по регионам и соединим её с таблицами из `tpch`. Это один запрос к двум источникам.

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch01;
DROP TABLE IF EXISTS memory.ch01.region_manager;
CREATE TABLE memory.ch01.region_manager AS
SELECT * FROM (VALUES
  ('AFRICA', 'Anna'), ('AMERICA', 'Boris'), ('ASIA', 'Clara'),
  ('EUROPE', 'Dmitry'), ('MIDDLE EAST', 'Elena')
) AS t (region, manager);

SELECT m.manager, r.name AS region,
       count(*) AS orders_count,
       CAST(round(sum(o.totalprice)) AS bigint) AS total_price
FROM tpch.tiny.orders AS o
JOIN tpch.tiny.customer AS c ON o.custkey = c.custkey
JOIN tpch.tiny.nation AS n ON c.nationkey = n.nationkey
JOIN tpch.tiny.region AS r ON n.regionkey = r.regionkey
JOIN memory.ch01.region_manager AS m ON r.name = m.region
GROUP BY m.manager, r.name
ORDER BY total_price DESC;
```

```text
 manager |   region    | orders_count | total_price 
---------+-------------+--------------+-------------
 Elena   | MIDDLE EAST |         3281 |   469338227 
 Anna    | AFRICA      |         3115 |   445136670 
 Boris   | AMERICA     |         2922 |   413738046 
 Clara   | ASIA        |         2959 |   413017665 
 Dmitry  | EUROPE      |         2723 |   386166222 
(5 rows)
```

Тот же источник доступен из Python через пакет `trino`:

```python
import trino

conn = trino.dbapi.connect(host="localhost", port=8086, user="demo")
cur = conn.cursor()
cur.execute("""
    SELECT m.manager, count(*) AS customers
    FROM tpch.tiny.customer AS c
    JOIN tpch.tiny.nation AS n ON c.nationkey = n.nationkey
    JOIN tpch.tiny.region AS r ON n.regionkey = r.regionkey
    JOIN memory.ch01.region_manager AS m ON r.name = m.region
    GROUP BY m.manager
    ORDER BY customers DESC, m.manager
""")
for manager, customers in cur.fetchall():
    print(manager, customers)
```

```text
Elena 317
Clara 309
Anna 302
Boris 300
Dmitry 272
```

> **Пояснение:** порт 8086 нужен только в нашем окружении Docker. В обычной установке порт 8080.

### Шаг 3. Проверяем

Размеры таблиц должны совпасть с этими числами: 1500 клиентов и 15000 заказов.

```sql
DESCRIBE tpch.tiny.orders;
SELECT (SELECT count(*) FROM tpch.tiny.customer) AS customers,
       (SELECT count(*) FROM tpch.tiny.orders) AS orders;
```

```text
    Column     |    Type     | Extra | Comment 
---------------+-------------+-------+---------
 orderkey      | bigint      |       |         
 custkey       | bigint      |       |         
 orderstatus   | varchar(1)  |       |         
 totalprice    | double      |       |         
 orderdate     | date        |       |         
 orderpriority | varchar(15) |       |         
 clerk         | varchar(15) |       |         
 shippriority  | integer     |       |         
 comment       | varchar(79) |       |         
(9 rows)
 customers | orders 
-----------+--------
      1500 |  15000 
(1 row)
```

Скрипты лежат в `scripts/trino-code/`: `ch01_catalogs.sql`, `ch01_federated.sql`, `ch01_etl.sql`, `ch01_client.py`.

### Задания

**Задание 1.** Сколько клиентов в каждом регионе? Отсортируйте по числу клиентов по убыванию.

<details>
<summary>Решение</summary>

```sql
SELECT r.name AS region, count(*) AS customers
FROM tpch.tiny.customer AS c
JOIN tpch.tiny.nation AS n ON c.nationkey = n.nationkey
JOIN tpch.tiny.region AS r ON n.regionkey = r.regionkey
GROUP BY r.name
ORDER BY customers DESC, region;
```

```text
   region    | customers 
-------------+-----------
 MIDDLE EAST |       317 
 ASIA        |       309 
 AFRICA      |       302 
 AMERICA     |       300 
 EUROPE      |       272 
(5 rows)
```

Регион берётся через цепочку таблиц `customer`, `nation`, `region`. Всё это внутри одного `catalog`.

</details>

**Задание 2.** Посчитайте число заказов и общую сумму по каждому приоритету заказа (`orderpriority`).

<details>
<summary>Решение</summary>

```sql
SELECT orderpriority, count(*) AS orders_count, CAST(round(sum(totalprice)) AS bigint) AS total_price
FROM tpch.tiny.orders
GROUP BY orderpriority
ORDER BY orderpriority;
```

```text
  orderpriority  | orders_count | total_price 
-----------------+--------------+-------------
 1-URGENT        |         3020 |   426348806 
 2-HIGH          |         3065 |   434187712 
 3-MEDIUM        |         2941 |   415502467 
 4-NOT SPECIFIED |         3024 |   428175171 
 5-LOW           |         2950 |   423182675 
(5 rows)
```

Суммы почти равны: данные `tpch` синтетические.

</details>

**Задание 3.** Сохраните в `memory.ch01.top_customers` пять клиентов с наибольшей суммой заказов, затем покажите их имена из `tpch`.

<details>
<summary>Решение</summary>

```sql
DROP TABLE IF EXISTS memory.ch01.top_customers;
CREATE TABLE memory.ch01.top_customers AS
SELECT custkey, CAST(round(sum(totalprice)) AS bigint) AS total_price
FROM tpch.tiny.orders
GROUP BY custkey
ORDER BY total_price DESC, custkey
LIMIT 5;

SELECT c.name, t.total_price
FROM memory.ch01.top_customers AS t
JOIN tpch.tiny.customer AS c ON t.custkey = c.custkey
ORDER BY t.total_price DESC, c.name;
```

```text
        name        | total_price 
--------------------+-------------
 Customer#000001489 |     5408941 
 Customer#000000214 |     4674895 
 Customer#000001396 |     4644937 
 Customer#000001246 |     4642942 
 Customer#000000073 |     4638819 
(5 rows)
```

`CTAS` записывает результат в другой `catalog`, а второй запрос снова соединяет две системы.

</details>

## Вопросы для самопроверки

1. Почему Trino не база данных и когда его не стоит использовать?
2. Как разделение хранения и вычислений снижает стоимость?
3. Чем `federated query` отличается от запроса к `data warehouse`, куда данные сначала загрузили?
4. Когда Trino может заменить `ETL`, а когда только ускоряет его?
5. Почему в Facebook создали Presto, а не ускорили `Hive`?

Предыдущая: [обзор книги](/book-summaries/engineering/trino-the-definitive-guide/). Следующая: [Установка и настройка Trino](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/).
