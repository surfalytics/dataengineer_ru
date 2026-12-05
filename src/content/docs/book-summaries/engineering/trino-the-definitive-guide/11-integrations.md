---
title: "Trino: The Definitive Guide, глава 11: Интеграция Trino с другими инструментами"
head:
  - tag: title
    content: "Trino с Superset, Airflow и Athena: интеграции | Инжиниринг Данных"
description: "Конспект главы 11 Trino: The Definitive Guide на русском. Superset, кэш хранилища, Airflow, Amazon Athena, Starburst, свои интеграции."
sidebar:
  order: 11
  label: "11. Интеграция с инструментами"
tags:
  - books
  - trino
---

**Главная мысль:** Trino редко работает один. Вокруг него стоят BI-инструменты, оркестраторы и облачные сервисы, а многие продукты используют Trino внутри как движок. Свои программы подключаются через `JDBC`, CLI или HTTP.

## О чём глава

После [главы 10](/book-summaries/engineering/trino-the-definitive-guide/10-security/) авторы показывают, что делают с готовым `cluster` на практике: Superset, кэш хранилища, Airflow, Amazon Athena, Starburst и свои интеграции. Эксплуатация своего `cluster` — в [главе 12](/book-summaries/engineering/trino-the-definitive-guide/12-trino-in-production/).

![Клиенты, пайплайны и свои программы ходят в Trino, а он читает данные из источников](/assets/trino-the-definitive-guide/ch11-integrations-map.png)

На схеме слева — те, кто шлёт запросы, в центре — Trino, справа — источники.

## Apache Superset: запросы и визуализации

Superset — это BI-приложение (`business intelligence`), которое открывают в браузере. Оно работает в вашей инфраструктуре, поэтому аналитикам не нужно ничего ставить. Для запросов есть редактор SQL Lab с вкладками и просмотром метаданных, а для результатов — графики (от линейных до 3D и карт) и дашборды для всей организации.

Superset ходит в Trino через Python-клиент `trino` и `SQLAlchemy`. Чтобы подключиться, добавьте Trino в Superset как базу данных:

```text
trino://demo@trino.example.com:8080/tpch
```

Авторы советуют открывать доступ постепенно: в Superset легко написать тяжёлый запрос к большим данным, и такие запросы сильно нагружают `cluster`. Если подключать пользователей по шагам, видно, как растёт нагрузка, и его можно вовремя расширить.

## Кэш хранилища: RubiX

Между Trino и большим хранилищем остаётся узкое место: сеть. `RubiX` — лёгкий кэш между `worker` и источником, на диске и в памяти. Он убирает повторные передачи данных, поэтому запросы быстрее и дешевле. В `Hive connector` он встроен как кэш хранилища (`storage caching`) и прозрачен для пользователя: администратор задаёт папку для кэша на `worker` и даёт под неё быстрые диски.

> **Пояснение:** `RubiX` убрали из Trino, но тот же принцип даёт файловый кэш на основе Alluxio. Включите его в свойствах `catalog`:

```properties
# etc/catalog/hive.properties
connector.name=hive
fs.cache.enabled=true
fs.cache.directories=/mnt/trino-cache
fs.cache.max-disk-usage-percentages=80
```

## Apache Airflow: оркестрация

Airflow описывает, запускает по расписанию и отслеживает `workflow` в коде Python. С Trino он работает через `hook` или через вызов CLI. При этом цель обычно одна: из сырых данных получить качественный набор для приложений и моделей.

![Airflow запускает шаги, Trino их выполняет, Superset показывает результат](/assets/trino-the-definitive-guide/ch11-pipeline.png)

Airflow только запускает шаги, а работу делает Trino. Вместо Airflow то же можно сделать в `dbt` или Apache Flink: оба хорошо работают с Trino. Готовые данные затем отдают в отчёты, например в Superset.

Вот шаг такого `pipeline`: он пересоздаёт таблицу через `CTAS` и читает её.

```python
import trino

conn = trino.dbapi.connect(host="localhost", port=8086, user="demo")
cur = conn.cursor()


def run(sql):
    cur.execute(sql)
    return cur.fetchall()


run("CREATE SCHEMA IF NOT EXISTS memory.ch11")
run("DROP TABLE IF EXISTS memory.ch11.segment_stats")
run("""
    CREATE TABLE memory.ch11.segment_stats AS
    SELECT mktsegment, count(*) AS customers, round(avg(acctbal), 2) AS avg_balance
    FROM tpch.tiny.customer
    GROUP BY mktsegment
""")
for row in run("SELECT * FROM memory.ch11.segment_stats ORDER BY mktsegment"):
    print(row)
```

```text
['AUTOMOBILE', 302, 4621.51]
['BUILDING', 337, 4286.61]
['FURNITURE', 279, 4535.06]
['HOUSEHOLD', 294, 4351.5]
['MACHINERY', 288, 4503.33]
```

> **Пояснение:** порт 8086 нужен только в нашем окружении Docker. В обычной установке порт 8080.

## Встроенный Trino: Amazon Athena

Amazon Athena запускает SQL по файлам в Amazon S3. Внутри работают Trino и `Hive connector`, а роль `Hive Metastore` играет AWS Glue.

> **Пояснение:** сегодня Athena работает на версии движка 3, тоже основанной на Trino.

![Клиенты ходят в REST API Athena, Trino читает метаданные в Glue и данные в S3](/assets/trino-the-definitive-guide/ch11-athena.png)

Клиент шлёт запрос в REST API, Trino берёт метаданные в Glue Data Catalog и читает данные в S3. Athena — это `serverless`: серверов и ПО у вас нет, доступность гарантирует Amazon. Оплата тоже другая: свой Trino на EC2 стоит денег каждый час, а Athena берёт плату за объём данных, прочитанных из S3 при запросе.

### Чего Athena не даёт

Но для пользователя Athena — вовсе не управляемый Trino. Главные отличия:

- нельзя читать другие источники;
- нет Web UI Trino;
- нет контроля над версией, настройками и инфраструктурой.

### Пример с AWS CLI

Команда `start-query-execution` берёт текст запроса и JSON с базой в Glue и местом для результата в S3.

```bash
aws athena start-query-execution \
  --cli-input-json file://athena-input.json \
  --query-string 'SELECT species, avg(petal_length_cm) FROM iris GROUP BY species'
```

Athena асинхронна: команда возвращает `QueryExecutionId`, по нему смотрят статус и забирают CSV из S3. Тот же по форме запрос в локальном Trino:

```sql
SELECT mktsegment,
       round(avg(acctbal), 2) AS avg_balance,
       max(acctbal) AS max_balance,
       min(acctbal) AS min_balance
FROM tpch.tiny.customer
GROUP BY mktsegment
ORDER BY mktsegment;
```

```text
 mktsegment | avg_balance | max_balance | min_balance 
------------+-------------+-------------+-------------
 AUTOMOBILE |     4621.51 |     9983.38 |     -932.96 
 BUILDING   |     4286.61 |      9967.6 |     -994.79 
 FURNITURE  |     4535.06 |     9889.89 |     -982.32 
 HOUSEHOLD  |      4351.5 |     9987.71 |     -986.96 
 MACHINERY  |     4503.33 |     9963.15 |     -976.25 
(5 rows)
```

Итог: Athena вместе с Glue даёт обычный SQL по файлам в S3 без своей инфраструктуры, а выполняет этот SQL Trino.

### Цена и ограничения

У Athena есть лимиты на большие и долгие запросы. Оплата за объём данных может быть и ниже, и выше цены своего `cluster`. Чтобы платить меньше, данные заранее переводят в `Parquet` или `ORC` со сжатием, но подготовка тоже стоит денег, поэтому считают общую цену. Если нужен контроль, лучше взять свой Trino.

## Starburst Enterprise и Starburst Galaxy

Starburst — компания, которая стоит за Trino. В 2019 году к ней пришли создатели проекта из Facebook.

- **Starburst Enterprise** — поддержка расширенного Trino: больше `connector`, консоль, редактор запросов, `data products`, усиленная безопасность. Работает на bare metal, VM и Kubernetes.
- **Starburst Galaxy** — Trino как `SaaS`: подключаете источники и запрашиваете за минуты. Есть `catalog`, несколько `cluster`, мониторинг и роли с нужными правами: от только чтения до полной записи.

## Другие интеграции

С Trino работают десятки BI-инструментов (Tableau, Power BI, Looker, Metabase, DBeaver, DataGrip, Jupyter, `dbt`) и платформ (Amazon EMR, EKS, GKE, AKS, OpenShift, Qlik).

## Собственные интеграции

Простые интеграции берут CLI или `JDBC`. Сложные используют HTTP-протокол `coordinator`, а `JDBC` — это обёртка над ним. Есть и обёртки для R и Python. А протокол можно вызвать и без библиотек: `POST /v1/statement` возвращает порцию данных и `nextUri`, по нему клиент берёт следующую порцию.

```python
import json
import urllib.request

BASE = "http://localhost:8086"
HEADERS = {"X-Trino-User": "demo"}


def call(url, data=None):
    req = urllib.request.Request(url, data=data, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


reply = call(BASE + "/v1/statement", b"SELECT name, regionkey FROM tpch.tiny.nation WHERE regionkey = 3 ORDER BY name")
rows = []
while True:
    rows += reply.get("data", [])
    if "nextUri" not in reply:
        break
    reply = call(reply["nextUri"])
print(reply["stats"]["state"])
for row in rows:
    print(row)
```

```text
FINISHED
['FRANCE', 3]
['GERMANY', 3]
['ROMANIA', 3]
['RUSSIA', 3]
['UNITED KINGDOM', 3]
```

Самый сложный путь — свои плагины. Они добавляют в Trino новые возможности: `connector`, `event listener`, `access control`, свои типы и функции.

## Итоги главы

- Superset даёт SQL Lab, графики и дашборды поверх Trino через Python-клиент и `SQLAlchemy`.
- Кэш хранилища на `worker` ускоряет чтение объектного хранилища и снижает стоимость.
- Airflow оркестрирует шаги, Trino их выполняет; похожее делают `dbt` и Flink.
- Athena — это `serverless` Trino с Glue: платят за прочитанные данные, но нет других источников и контроля.
- Starburst продаёт поддержку (Enterprise) и Trino как сервис (Galaxy).
- Свои интеграции строят на CLI, `JDBC`, HTTP или плагинах.

## Ключевые термины

| Термин | Значение |
|---|---|
| `BI` | Инструменты отчётов и дашбордов |
| кэш хранилища | Кэш данных объектного хранилища на `worker` |
| `serverless` | Серверов под вашим управлением нет |
| Amazon Athena | SQL над S3 на основе Trino |
| `event listener` | Плагин, который получает события о запросах |

## Что это значит на практике

- Подключайте BI к Trino по группам пользователей и смотрите нагрузку.
- Для Athena храните данные в `Parquet` со сжатием.
- Перед Athena оцените три ограничения: источники, Web UI, версия.

## Практика в Trino

Запустите Trino в Docker, как в [главе 2](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/). Блоки идут по порядку в одной сессии.

### Шаг 1. Готовим таблицу для отчёта

Соберём итоги заказов по приоритету: шаг `pipeline`, после которого отчёт читает готовую таблицу.

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch11;
DROP TABLE IF EXISTS memory.ch11.orders_summary;
CREATE TABLE memory.ch11.orders_summary AS
SELECT orderpriority,
       count(*) AS orders_count,
       CAST(round(sum(totalprice)) AS bigint) AS total_price
FROM tpch.tiny.orders
GROUP BY orderpriority;
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 5 rows
```

### Шаг 2. Проверяем

Должно быть 5 приоритетов и 15000 заказов.

```sql
SELECT count(*) AS priorities, sum(orders_count) AS orders_total
FROM memory.ch11.orders_summary;
```

```text
 priorities | orders_total 
------------+--------------
          5 |        15000 
(1 row)
```

### Задания

1. Покажите долю приоритета в сумме заказов (`share_pct`, один знак).

<details><summary>Решение</summary>

```sql
SELECT orderpriority,
       orders_count,
       CAST(round(100.0 * total_price / sum(total_price) OVER (), 1) AS double) AS share_pct
FROM memory.ch11.orders_summary
ORDER BY share_pct DESC, orderpriority;
```

```text
  orderpriority  | orders_count | share_pct 
-----------------+--------------+-----------
 2-HIGH          |         3065 |      20.4 
 4-NOT SPECIFIED |         3024 |      20.1 
 1-URGENT        |         3020 |      20.0 
 5-LOW           |         2950 |      19.9 
 3-MEDIUM        |         2941 |      19.5 
(5 rows)
```

`sum() OVER ()` считает общую сумму и не сжимает строки.

</details>

2. Прочитайте число заказов `1-URGENT` из Python, приоритет передайте параметром `?`.

<details><summary>Решение</summary>

```python
import trino

conn = trino.dbapi.connect(host="localhost", port=8086, user="demo")
cur = conn.cursor()
cur.execute(
    "SELECT orders_count FROM memory.ch11.orders_summary WHERE orderpriority = ?",
    ("1-URGENT",),
)
print(cur.fetchone()[0])
```

```text
3020
```

Параметр `?` защищает от подстановки текста в SQL.

</details>

3. Найдите заказы без клиента. Должно быть 0 строк.

<details><summary>Решение</summary>

```sql
SELECT o.orderkey
FROM tpch.tiny.orders AS o
LEFT JOIN tpch.tiny.customer AS c ON o.custkey = c.custkey
WHERE c.custkey IS NULL;
```

```text
 orderkey 
----------
(0 rows)
```

`LEFT JOIN` оставляет все заказы, `IS NULL` выбирает заказы без клиента.

</details>

## Вопросы для самопроверки

1. Почему авторы советуют открывать Superset постепенно?
2. Какие три ограничения отличают Athena от своего Trino?
3. Когда Athena выгоднее своего `cluster`?
4. Как Airflow и Trino делят работу в одном `pipeline`?

Предыдущая: [Безопасность](/book-summaries/engineering/trino-the-definitive-guide/10-security/). Следующая: [Trino в продакшене](/book-summaries/engineering/trino-the-definitive-guide/12-trino-in-production/).
