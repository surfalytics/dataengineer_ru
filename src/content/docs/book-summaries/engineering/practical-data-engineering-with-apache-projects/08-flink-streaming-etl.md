---
title: "Practical Data Engineering with Apache Projects, глава 8: Потоковый ETL и аномалии на Flink"
head:
  - tag: title
    content: "Потоковый ETL и поиск аномалий на Flink | Инжиниринг Данных"
description: "Конспект главы 8 Practical Data Engineering with Apache Projects на русском. Flink SQL, обработка с состоянием, обогащение событий, поиск подозрительных входов через Kafka."
sidebar:
  order: 8
  label: "8. Потоковый ETL и аномалии на Flink"
tags:
  - books
  - flink
  - kafka
  - streaming
---

**Главная мысль:** поток событий входа можно обрабатывать в Flink обычным SQL. Первый запрос добавляет к событию страну и тип устройства. Второй сравнивает страну входа с тем, что система помнит о пользователе, и для этого ему нужно состояние.

## О чём глава

Главы [6](/book-summaries/engineering/practical-data-engineering-with-apache-projects/06-cdc-kafka-debezium/) и [7](/book-summaries/engineering/practical-data-engineering-with-apache-projects/07-clickhouse-dashboard/) показали, как данные попадают в Kafka и ClickHouse. Здесь третий потоковый проект: как за секунды заметить подозрительный вход в аккаунт. Темы: обработка с состоянием, устройство Flink, стенд из Kafka и Flink, таблицы и запросы `Flink SQL`, проверка симулятором и вопросы к production.

![Pipeline поиска аномалий: события входа идут в Kafka, две задачи Flink обогащают их и ищут новую страну, аномалии попадают в отдельный topic](/assets/practical-data-engineering-with-apache-projects/ch08-login-pipeline.png)

## Задача OneShop

В поддержку OneShop часто пишут клиенты: они думают, что чужой человек вошёл в их аккаунт и сделал покупки. ИТ-отдел просит у инженеров данных систему поиска аномалий входа. Сайт и приложение пишут события входа в Kafka, а Flink дополняет их, ищет необычные входы и запускает оповещение.

## Обработка с состоянием и Flink

Обработка с состоянием (`stateful`) помнит прошлые события, а обработка без состояния (`stateless`) смотрит на каждое событие отдельно. Память нужна для окон, агрегаций и поиска шаблонов, поэтому обработка с состоянием подходит для поиска мошенничества и для пользовательских сессий.

![Сравнение: без состояния событие даёт результат сразу, с состоянием обработка читает и обновляет состояние оператора, а его копия хранится в checkpoint](/assets/practical-data-engineering-with-apache-projects/ch08-stateless-stateful.png)

Состояние создаёт трудности: его надо согласовывать между узлами, восстанавливать после сбоя, масштабировать и обрабатывать каждое событие ровно один раз (`exactly-once`). Flink создан под эти задачи: он вырос из проекта Stratosphere в Берлине (2010) и с 2014 года входит в Apache как top-level проект.

Основные понятия Flink: потоки, состояние оператора, время (`event time`, `processing time`, время загрузки) и преобразования потоков. Один движок выполняет и потоковые, и пакетные задачи: пакет здесь — особый случай потока с конечными данными.

## Стенд: Kafka и Flink

Стенд книги из `docker-compose.yml` держит четыре сервиса: Zookeeper координирует `broker` Kafka, Kafka принимает события, `JobManager` планирует задачи и управляет `checkpoint`, а `TaskManager` выполняет их на 20 `task slots`.

![Кластер Flink из docker-compose: SQL client отправляет запросы в JobManager, тот запускает работу на TaskManager, а TaskManager читает и пишет Kafka](/assets/practical-data-engineering-with-apache-projects/ch08-flink-cluster.png)

Нужны три `topic`: `login-events` (сырые входы), `login-events-enriched` (обогащённые) и `login-anomalies` (аномалии). У каждого одна `partition` и одна реплика, потому что `broker` один. В production берут больше `partition` и выше replication factor, чтобы система пережила отказ одного `broker`.

## Таблицы и запросы Flink SQL

`Flink SQL` описывает, что нужно получить, а как это сделать на кластере, решает Flink. Поэтому низкоуровневый код потоковой обработки вручную писать не нужно. Команды при этом выполняются в `sql-client.sh` по одной.

Таблиц четыре:

| Таблица | Роль |
|---|---|
| `login_events` | Сырые события из Kafka. Задаёт `watermark` в 5 секунд: событие может опоздать не больше чем на это время |
| `login_events_enriched` | Обогащённые события: `device_type`, `country`, `city` |
| `ip_geo` | Статичная таблица `GeoIP` из CSV: префикс IP, страна, город |
| `login_anomalies` | Приёмник аномалий: пользователь, время, причина, страна |

Каждый запрос `INSERT INTO ... SELECT` запускается как постоянная задача: она работает без остановки, и её видно в Web UI.

```sql
-- не запускается: нужен кластер Flink SQL (в нашем стенде его нет). Сокращённый запрос обогащения
INSERT INTO login_events_enriched
SELECT user_id, `timestamp`, ip, platform,
       CASE WHEN LOWER(device) LIKE '%iphone%' OR LOWER(device) LIKE '%android%'
            THEN 'mobile' ELSE 'desktop' END AS device_type,
       g.country, g.city
FROM login_events
LEFT JOIN ip_geo AS g ON ip LIKE CONCAT(g.ip_prefix, '%');
```

Первый запрос определяет тип устройства по подстроке в названии, а страну берёт через `LEFT JOIN` по префиксу IP. Второй запрос ищет аномалии: подзапрос собирает пары «пользователь, страна» за 7 дней, и событие соединяется с ним по обоим полям. Если подзапрос не нашёл такой пары, значит, пользователь не входил из этой страны последнюю неделю, и событие получает причину `Login from new country`.

![Правило новой страны: система смотрит, был ли вход пользователя из этой страны за 7 дней; если нет, пишет аномалию в topic](/assets/practical-data-engineering-with-apache-projects/ch08-new-country-rule.png)

> **Пояснение:** подзапрос книги читает ту же таблицу, поэтому текущее событие может найти в ней само себя. В нашей практике ниже каждый вход сравнивается только с более ранними входами.

## Проверка симулятором

Скрипт `generate_load.py` каждые 2 секунды отправляет в `login-events` случайный вход: пять пользователей, три IP, четыре устройства, а аномалии читает `kafka-console-consumer`. Сначала аномалий много, потому что для каждого пользователя все страны новые. Чтобы получить новую аномалию, добавьте новый IP и в симулятор, и в `ip_geo.csv`.

## Production и итог

Главное в production — высокая доступность (`high availability`). Для Flink нужно несколько `JobManager` с выбором лидера через ZooKeeper, для Kafka — несколько `broker` и replication factor 3. Потом идут мониторинг, безопасность и план восстановления. В итоге проект даёт меньше обращений в поддержку и больше доверия к OneShop.

## Итоги главы

- Обработка с состоянием помнит прошлые события и находит шаблоны, невидимые в одном событии.
- Состояние требует согласованности, восстановления и `exactly-once`: Flink решает эти задачи.
- `Flink SQL` описывает результат, а `INSERT INTO ... SELECT` становится постоянной задачей.
- Обогащение добавляет тип устройства и страну по префиксу IP через `LEFT JOIN`.
- Аномалия здесь — вход из страны, из которой пользователь не входил последние 7 дней.
- Для production нужны несколько `JobManager`, Kafka с replication factor 3 и мониторинг.

## Ключевые термины

| Термин | Значение |
|---|---|
| обработка с состоянием (`stateful`) | Обработка помнит прошлые события |
| состояние | Данные, которые оператор Flink помнит между событиями |
| `checkpoint` | Сохранённое состояние Flink для восстановления |
| `watermark` | Отметка, до какого времени данные считаются пришедшими |
| `JobManager` / `TaskManager` | Координатор задач и рабочий узел Flink |
| обогащение (`enrichment`) | Добавление к событию новых полей |

## Что это значит на практике

- Храните в состоянии только нужное: у нас это время последнего входа для каждой пары «пользователь, страна», а не все входы.
- Проверяйте правило на малом наборе с известным ответом. Страна по IP — грубая оценка: при VPN она будет неверной.

## Практика

Полный код: `scripts/practical-de-apache-code/ch08_login_stream.py`. Это мини-версия на Python и Kafka вместо Flink: скрипт обогащает 10 событий, держит состояние в словаре и пишет аномалии в `ch08-login-anomalies`. Окно в 7 дней здесь считается по времени события, а не по текущему времени, как в запросе книги.

```text
событий на входе: 10, обогащено: 10
записей в состоянии (пользователь, страна): 5
2025-06-01T09:00:00 user_1 UK - Login from new country
2025-06-01T09:05:00 user_2 US - Login from new country
2025-06-03T11:00:00 user_1 DE - Login from new country
2025-06-12T12:00:00 user_1 DE - Login from new country
2025-06-12T13:00:00 user_2 UK - Login from new country
2025-06-12T14:00:00 user_3 US - Login from new country
```

Второй вход `user_1` из DE пришёл через 9 дней после первого: окно в 7 дней закрылось, и это снова аномалия.

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку. Вместо потока здесь таблица, но логика та же.

### Шаг 1. Создаём события и обогащаем их

```sql
CREATE OR REPLACE TABLE login_events AS
SELECT * FROM (VALUES
  ('user_1', TIMESTAMP '2025-06-01 09:00', '192.168.1.10', 'iPhone 15'),
  ('user_2', TIMESTAMP '2025-06-01 09:05', '203.0.113.22', 'MacBook Pro'),
  ('user_1', TIMESTAMP '2025-06-02 10:00', '192.168.1.11', 'Samsung Galaxy'),
  ('user_1', TIMESTAMP '2025-06-03 11:00', '10.0.0.99',    'Windows Laptop'),
  ('user_2', TIMESTAMP '2025-06-04 08:00', '203.0.113.22', 'MacBook Pro'),
  ('user_1', TIMESTAMP '2025-06-05 12:00', '192.168.1.10', 'iPhone 15'),
  ('user_2', TIMESTAMP '2025-06-09 08:00', '203.0.113.22', 'MacBook Pro'),
  ('user_1', TIMESTAMP '2025-06-12 12:00', '10.0.0.99',    'Windows Laptop'),
  ('user_2', TIMESTAMP '2025-06-12 13:00', '192.168.1.50', 'iPhone 15'),
  ('user_3', TIMESTAMP '2025-06-12 14:00', '203.0.113.22', 'Samsung Galaxy'),
  ('user_3', TIMESTAMP '2025-06-12 15:00', '172.16.0.5',   'Windows Laptop')
) AS t(user_id, ts, ip, device);

CREATE OR REPLACE TABLE ip_geo AS
SELECT * FROM (VALUES
  ('192.168.1.', 'UK', 'London'),
  ('203.0.113.', 'US', 'New York'),
  ('10.0.0.',    'DE', 'Berlin')
) AS t(ip_prefix, country, city);

-- Обогащение, как INSERT INTO login_events_enriched в книге
CREATE OR REPLACE TABLE login_events_enriched AS
SELECT
  e.user_id, e.ts, e.ip,
  CASE WHEN lower(e.device) LIKE '%iphone%' OR lower(e.device) LIKE '%android%'
         OR lower(e.device) LIKE '%galaxy%' THEN 'mobile' ELSE 'desktop' END AS device_type,
  g.country, g.city
FROM login_events AS e
LEFT JOIN ip_geo AS g ON e.ip LIKE g.ip_prefix || '%';

SELECT device_type, count(*) AS logins, count(country) AS with_country
FROM login_events_enriched
GROUP BY device_type ORDER BY device_type;
```

```text
┌─────────────┬────────┬──────────────┐
│ device_type │ logins │ with_country │
│   varchar   │ int64  │    int64     │
├─────────────┼────────┼──────────────┤
│ desktop     │      6 │            5 │
│ mobile      │      5 │            5 │
└─────────────┴────────┴──────────────┘
```

Для адреса `172.16.0.5` в `ip_geo` нет страны: `LEFT JOIN` оставил поле пустым.

### Шаг 2. Ищем аномалии

```sql
-- Аномалия: в этой стране у пользователя не было входа за последние 7 дней
SELECT user_id, ts, country,
       'Login from new country' AS reason
FROM (
  SELECT *, lag(ts) OVER (PARTITION BY user_id, country ORDER BY ts) AS prev_ts
  FROM login_events_enriched
  WHERE country IS NOT NULL
)
WHERE prev_ts IS NULL OR ts - prev_ts > INTERVAL 7 DAY
ORDER BY ts, user_id;
```

```text
┌─────────┬─────────────────────┬─────────┬────────────────────────┐
│ user_id │         ts          │ country │         reason         │
│ varchar │      timestamp      │ varchar │        varchar         │
├─────────┼─────────────────────┼─────────┼────────────────────────┤
│ user_1  │ 2025-06-01 09:00:00 │ UK      │ Login from new country │
│ user_2  │ 2025-06-01 09:05:00 │ US      │ Login from new country │
│ user_1  │ 2025-06-03 11:00:00 │ DE      │ Login from new country │
│ user_1  │ 2025-06-12 12:00:00 │ DE      │ Login from new country │
│ user_2  │ 2025-06-12 13:00:00 │ UK      │ Login from new country │
│ user_3  │ 2025-06-12 14:00:00 │ US      │ Login from new country │
└─────────┴─────────────────────┴─────────┴────────────────────────┘
```

Получились те же шесть строк, что дал скрипт. Функция `lag` заменяет состояние: она берёт предыдущий вход той же пары «пользователь, страна».

### Задания

1. Покажите входы, для которых страна не найдена.
2. Сколько аномалий будет, если окно станет 14 дней?

<details>
<summary>Решение</summary>

```sql
SELECT user_id, ts, ip FROM login_events_enriched WHERE country IS NULL;
```

```text
┌─────────┬─────────────────────┬────────────┐
│ user_id │         ts          │     ip     │
│ varchar │      timestamp      │  varchar   │
├─────────┼─────────────────────┼────────────┤
│ user_3  │ 2025-06-12 15:00:00 │ 172.16.0.5 │
└─────────┴─────────────────────┴────────────┘
```

```sql
SELECT count(*) AS anomalies_14_days
FROM (
  SELECT ts, lag(ts) OVER (PARTITION BY user_id, country ORDER BY ts) AS prev_ts
  FROM login_events_enriched
  WHERE country IS NOT NULL
)
WHERE prev_ts IS NULL OR ts - prev_ts > INTERVAL 14 DAY;
```

```text
┌───────────────────┐
│ anomalies_14_days │
│       int64       │
├───────────────────┤
│                 5 │
└───────────────────┘
```

Вход `user_1` из DE приходит через 9 дней после предыдущего, в окне 14 дней он обычный.

</details>

## Вопросы для самопроверки

1. Почему поиск входа из новой страны нельзя сделать обработкой без состояния?
2. Зачем Flink хранит `checkpoint` и что случится без него после сбоя?
3. Чем `INSERT INTO ... SELECT` во Flink отличается от такого же запроса в обычной базе?
4. Какие две части системы нужно сделать отказоустойчивыми в production и как?

Предыдущая: [Дашборд реального времени на ClickHouse](/book-summaries/engineering/practical-data-engineering-with-apache-projects/07-clickhouse-dashboard/). Следующая: [Рекомендации на Spark MLlib](/book-summaries/engineering/practical-data-engineering-with-apache-projects/09-spark-mllib-recommendations/).
