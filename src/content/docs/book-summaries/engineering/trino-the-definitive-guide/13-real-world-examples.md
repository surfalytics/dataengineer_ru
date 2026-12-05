---
title: "Trino: The Definitive Guide, глава 13: Примеры из практики"
head:
  - tag: title
    content: "Как компании используют Trino: масштаб и cluster | Инжиниринг Данных"
description: "Конспект главы 13 Trino: The Definitive Guide на русском. Платформы запуска, несколько cluster, размеры, миграция с Hive, источники, пользователи и запросы."
sidebar:
  order: 13
  label: "13. Примеры из практики"
tags:
  - books
  - trino
---

**Главная мысль:** Trino работает в продакшене у крупных компаний, от сотни с лишним до более чем десяти тысяч узлов. При этом все они начинали с небольшого `cluster`.

## О чём глава

После [Trino в продакшене](/book-summaries/engineering/trino-the-definitive-guide/12-trino-in-production/) авторы показывают цифры реальных компаний. Правда, они взяты из открытых источников и могли устареть.

![Три платформы запуска Trino: bare-metal, виртуальные машины и контейнеры](/assets/trino-the-definitive-guide/ch13-platforms.png)

## Платформы запуска

Серверы bare-metal редки, виртуальные машины самые частые, а контейнеры и Kubernetes становятся стандартом. Trino работает в частном облаке, в AWS, Google Cloud, Azure и в смешанных схемах. Например, Lyft и Pinterest работают в AWS, а Twitter — в смешанной схеме: своё частное облако плюс Google Cloud.

## Размеры и число cluster

Большие установки почти всегда состоят из нескольких `cluster`: одинаковых, разных или смешанных.

![Одинаковые cluster за load balancer и разные cluster под разные сценарии](/assets/trino-the-definitive-guide/ch13-multi-clusters.png)

Одинаковые `cluster` за `load balancer` позволяют обновлять систему без простоя для пользователей, а отказ одного `coordinator` не останавливает систему. Разные `cluster` разделяют сценарии: у каждого свои источники, своё место рядом с данными, свои пользователи и права, свои настройки. Например, один настроен на `ad hoc` запросы, другой — на долгие пакетные запросы. Известно, что несколько `cluster` работают у Comcast, Facebook, Goldman Sachs, Lyft, Pinterest и Twitter.

Узлов (`node`): Facebook больше 10 000 (в нескольких `cluster`), Twitter больше 2 000, Yahoo! Japan больше 600, LinkedIn больше 500, Lyft больше 400 (по 100–150 на `cluster`), Netflix и Wayfair около 300, FINRA больше 120.

## Миграция с Hadoop и Hive

Чаще всего Trino внедряют вместо `Hive`: нужен быстрый SQL к данным в HDFS и S3. Потом Trino часто берут и для других сценариев. Так Trino используют Comcast, Facebook, LinkedIn, Twitter, Netflix и Pinterest. Объёмы данных: Facebook 300 PB, Netflix больше 100 PB, Lyft больше 20 PB, FINRA больше 4 PB.

![Миграция с Hive: Trino читает те же данные, потом подключает новые источники](/assets/trino-the-definitive-guide/ch13-hive-migration.png)

## Другие источники данных

Trino читает и другие системы. Например, Comcast подключает Cassandra, MongoDB, Oracle и Teradata, Goldman Sachs — Elasticsearch и MongoDB, а Insight — Kafka и Snowflake.

## Пользователи и трафик

Запросы бывают разные: от мелких и простых до тяжёлой аналитики и `ETL`, поэтому их число показывает масштаб лишь отчасти.

- Пользователей: Arm Treasure Data около 3 500, Lyft около 1 500, LinkedIn около 1 000, Facebook больше 1 000 сотрудников в день, FINRA больше 200.
- Запросов в день: Arm Treasure Data около 600 000, LinkedIn больше 200 000, Lyft больше 100 000, Facebook больше 30 000, Slack и Twitter больше 20 000.
- В месяц: Pinterest больше 400 000 запросов, Wayfair до 180 000.

## Итоги главы

- Большие установки состоят из нескольких `cluster`.
- Одинаковые `cluster` дают обновление без простоя.
- Разные `cluster` разделяют источники, права и настройки.
- Масштаб разный: от 120 узлов до более 10 000.
- Trino чаще всего начинают с замены `Hive`.

## Ключевые термины

| Термин | Значение |
|---|---|
| `cluster` | Один `coordinator` и много `worker`. |
| `load balancer` | Распределяет запросы между одинаковыми `cluster`. |

## Что это значит на практике

- Для обновления без простоя ставьте одинаковые `cluster` за `load balancer`.
- Тяжёлые пакетные запросы выносите в отдельный `cluster`.

## Практика в Trino

Запустите Trino в Docker, как в [главе 2](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/). Блоки идут по порядку.

### Шаг 1. Создаём таблицу

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch13;
DROP TABLE IF EXISTS memory.ch13.deployments;
CREATE TABLE memory.ch13.deployments AS
SELECT * FROM (VALUES
  ('Facebook',           1000,  30000, 10000, 300),
  ('LinkedIn',           1000, 200000,   500, NULL),
  ('Lyft',               1500, 100000,   400,   20),
  ('Netflix',            NULL,   NULL,   300,  100),
  ('FINRA',               200,   NULL,   120,    4),
  ('Arm Treasure Data',  3500, 600000,  NULL, NULL),
  ('Twitter',            NULL,  20000,  2000, NULL)
) AS t (company, users, queries_per_day, nodes, data_pb);
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 7 rows
```

### Шаг 2. Проверяем

```sql
SELECT count(*) AS companies, sum(nodes) AS total_nodes FROM memory.ch13.deployments;
```

```text
 companies | total_nodes 
-----------+-------------
         7 |       13320 
(1 row)
```

### Задания

1. Сколько запросов в день приходится на одного пользователя?

<details><summary>Решение</summary>

```sql
SELECT company,
       round(CAST(queries_per_day AS double) / users, 1) AS queries_per_user
FROM memory.ch13.deployments
WHERE users IS NOT NULL AND queries_per_day IS NOT NULL
ORDER BY queries_per_user DESC;
```

```text
      company      | queries_per_user 
-------------------+------------------
 LinkedIn          |            200.0 
 Arm Treasure Data |            171.4 
 Lyft              |             66.7 
 Facebook          |             30.0 
(4 rows)
```

Больше всего запросов на человека у LinkedIn и Arm Treasure Data.

</details>

2. Сколько данных (в TB) приходится на один узел?

<details><summary>Решение</summary>

```sql
SELECT company,
       data_pb,
       nodes,
       round(CAST(data_pb AS double) * 1000 / nodes, 1) AS tb_per_node
FROM memory.ch13.deployments
WHERE data_pb IS NOT NULL AND nodes IS NOT NULL
ORDER BY tb_per_node DESC;
```

```text
 company  | data_pb | nodes | tb_per_node 
----------+---------+-------+-------------
 Netflix  |     100 |   300 |       333.3 
 Lyft     |      20 |   400 |        50.0 
 FINRA    |       4 |   120 |        33.3 
 Facebook |     300 | 10000 |        30.0 
(4 rows)
```

Эти TB не лежат на дисках узлов. Trino не хранит данные: он читает их из внешнего хранилища.

</details>

3. Сколько узлов в вашем локальном `cluster`?

<details><summary>Решение</summary>

```sql
SELECT coordinator, state, count(*) AS nodes
FROM system.runtime.nodes
GROUP BY coordinator, state;
```

```text
 coordinator | state  | nodes 
-------------+--------+-------
 true        | active |     1 
(1 row)
```

В Docker один узел: он и `coordinator`, и `worker`.

</details>

Код лежит в `scripts/trino-code/ch13_*.sql`.

## Вопросы для самопроверки

1. Когда нужны одинаковые `cluster`, а когда разные?
2. Почему замена `Hive` часто становится первым сценарием?
3. Почему число запросов плохо показывает нагрузку?

Предыдущая: [Trino в продакшене](/book-summaries/engineering/trino-the-definitive-guide/12-trino-in-production/). Следующая: нет, это последняя глава.
