---
title: "Practical Data Engineering with Apache Projects, глава 5: Оркестрация в Airflow"
head:
  - tag: title
    content: "Apache Airflow: как автоматизировать ETL | Инжиниринг Данных"
description: "Конспект главы 5 книги Practical Data Engineering with Apache Projects. Airflow: архитектура, DAG, operator, подключение к Trino, ежедневные сегменты клиентов."
sidebar:
  order: 5
  label: "5. Оркестрация в Airflow"
tags:
  - books
  - airflow
---

**Главная мысль:** ручной запуск скриптов отнимает время и приводит к ошибкам. Airflow описывает цепочку шагов кодом (`DAG`), запускает её по расписанию и следит за порядком шагов. В главе так автоматизируют ежедневный расчёт сегментов клиентов для маркетинга.

## О чём глава

Команда OneShop уже построила lakehouse ([глава 2](/book-summaries/engineering/practical-data-engineering-with-apache-projects/02-data-lakehouse/)) и работает на том же стенде, что в [главе 3](/book-summaries/engineering/practical-data-engineering-with-apache-projects/03-batch-etl-spark/). Теперь ей нужна автоматизация. В главе разобраны компоненты Airflow, запуск Airflow рядом с lakehouse, защита Trino паролем и HTTPS, `DAG` из четырёх `task` (SQL, экспорт в CSV, загрузка в MinIO, письмо) и проверка результата.

![Весь DAG: silver-таблицы, четыре task, таблица gold, файл в bucket и письмо команде маркетинга](/assets/practical-data-engineering-with-apache-projects/ch05-segments-dag.png)

Пунктирные стрелки ведут от `task` к тому, что она создаёт: к таблице gold, к CSV-файлу в MinIO и к письму.

## Проблема OneShop

Маркетинг просит свежие сегменты клиентов перед каждой кампанией. Инженер вручную считает метрики вовлечённости SQL-запросом, выгружает CSV, кладёт файл в `bucket` MinIO и пишет маркетингу. Это долго и чревато ошибками, поэтому команда хочет запускать процесс каждый день автоматически: посчитать сегменты, выгрузить их в CSV, положить файл в `bucket` и отправить письмо.

## Что такое Airflow

Apache Airflow — это платформа с открытым кодом, где workflow пишут, запускают по расписанию и отслеживают. Её создали в Airbnb в 2014 году, а в 2019 году она стала проектом верхнего уровня Apache. Идея — «workflows as code»: pipeline лежит в git и тестируется как код.

### Архитектура и компоненты

| Компонент | Что делает |
|---|---|
| `scheduler` | Сердце системы. Запускает `DAG` по расписанию и отдаёт `task` в `executor`, когда готовы их зависимости |
| `executor` | Решает, как выполнять `task`: `LocalExecutor` на той же машине, `CeleryExecutor` на разных узлах-`worker`, `KubernetesExecutor` в pod-ах Kubernetes |
| `webserver` | Интерфейс: показывает `DAG`, статусы `task` и логи |
| `worker` | Выполняет `task`. При `CeleryExecutor` работает на отдельных машинах |
| база метаданных | Хранит состояние `DAG` и `task` и историю запусков: Postgres, MySQL или SQLite |

![Компоненты Airflow: папка dags, scheduler, executor, workers, база метаданных, webserver и инженер в браузере](/assets/practical-data-engineering-with-apache-projects/ch05-airflow-architecture.png)

`Scheduler` читает файлы `DAG`, отдаёт готовые `task` через `executor` на `worker` и пишет состояние в базу метаданных. `Webserver` только показывает это состояние в интерфейсе.

### DAG и основные понятия

`DAG` (Directed Acyclic Graph) — это граф задач с направленными зависимостями и без циклов. Он задаёт порядок выполнения. Вот ключевые понятия:

- `task` — отдельная единица работы. Каждая `task` — экземпляр `operator`.
- `operator` — шаблон задачи. Примеры: `PythonOperator` запускает функцию, `BashOperator` — команду, `EmailOperator` — письмо, SQL-варианты — запрос в базу.
- зависимости между `task` задают операторы `>>` и `<<` или методы `set_upstream()` и `set_downstream()`;
- `sensor` — особый `operator`, который ждёт условие, например появление файла или обновление таблицы;
- `XCom` — способ передать между `task` небольшой результат.

![DAG как граф: operator создаёт task, зависимости задаёт >>, sensor ждёт условие, XCom передаёт результат](/assets/practical-data-engineering-with-apache-projects/ch05-dag-concepts.png)

`TrinoOperator` не входит в ядро Airflow. Он живёт в `provider package` `apache-airflow-providers-trino`, и Dockerfile книги ставит его при сборке образа.

> **Пояснение:** книга использует Airflow 2.8.4. В нашем стенде работает Airflow 3.4.0. Там параметр `schedule_interval` называется `schedule`, `PythonOperator` лежит в provider `standard`, а `provide_context=True` больше не нужен. Trino, MinIO и MailHog у нас нет, поэтому `task` работают с DuckDB, папками и файлом-письмом.

## Поднимаем стенд

Сначала команда запускает lakehouse через `docker-compose up -d --build`. К стеку из главы 3 добавлен MailHog, поддельный SMTP-сервер. Затем `lakehouse-preparer.sh` наполняет слои до `gold`.

Airflow описан в отдельном файле `airflow.yaml`. Общие настройки (база, переменные окружения, папка `dags` с хоста) вынесены в YAML-якорь. Сервисы такие:

- `airflow-db` — Postgres 15 как база метаданных;
- `airflow-webserver` — интерфейс на порту 8080;
- `airflow-scheduler` — расписание и раздача `task`;
- `airflow-init` — одноразовая инициализация.

Все сервисы стоят в сети `iceberg_net`, поэтому Airflow видит Trino. Здесь стоит простой `LocalExecutor`. Для production авторы советуют `CeleryExecutor` или `KubernetesExecutor`: они лучше масштабируются.

Порядок такой: собрать образ, выполнить `airflow-init`, поднять сервисы. Инициализация создаёт схему базы метаданных, пользователя `admin` с паролем `admin`, стандартные `connection` и проверяет настройки. После старта Airflow сам находит `user_engagement_segments_dag` в папке `/opt/airflow/dags`.

## Защищённое подключение к Trino

По умолчанию Trino работает без защиты. Но `TrinoOperator` всегда ходит по HTTPS, поэтому Trino надо настроить. Авторы уже сделали это в `./trino/etc`. Главные файлы такие:

| Файл | Зачем |
|---|---|
| `config.properties` | Основные настройки сервера, в том числе TLS |
| `keystore.jks` | Java keystore с закрытым ключом и сертификатом |
| `password-authenticator.properties` | Включает вход по паролю |
| `password.db` | Пользователи и хеши паролей (bcrypt или PBKDF2) |

В `config.properties` включены HTTPS на порту 8443 и аутентификация `PASSWORD` (это basic authentication по HTTP). Сертификат самоподписанный (команда `keytool`), пользователя в `password.db` создаёт `htpasswd`. Параметр `allow-insecure-over-http=true` оставлен только для разработки. В production его ставят в `false`, иначе пароли пойдут по открытому HTTP.

Для связи узлов задан `shared secret`: длинная случайная строка (`openssl rand 512 | base64`). Её держат в секрете, потому что владелец строки может выдать себя за узел кластера. Ещё `discovery.uri` с HTTPS и `internal-communication.https.required=true` шифруют общение узлов. Это хорошая практика даже для одного узла, а для кластера из нескольких узлов это обязательно.

Затем в интерфейсе Airflow (меню Admin, раздел Connections) создают `connection` `trino_default`:

| Поле | Значение |
|---|---|
| Host, Port | `trino`, `8443` |
| Login, Password | `test`, `password` |
| Schema | `iceberg` |
| Extra | `{"verify": false, "protocol": "https"}` |

`verify: false` отключает проверку сертификата. Это допустимо только для самоподписанного сертификата в разработке. В production ставят `true` и настоящие сертификаты.

## Разбор DAG

### Определение DAG

`DAG` получает идентификатор, `start_date` и расписание `@daily`: он выполняется раз в день. Полный файл книги лежит в `./airflow/dags/`.

### segment_users: SQL через TrinoOperator

Первая `task` использует `TrinoOperator`. Она берёт SQL из файла `sql/trino.sql` и выполняет его через `connection` `trino_default`. Запрос делает `CREATE OR REPLACE TABLE` в таблице `gold.user_engagement_segments`. Он соединяет `silver`-таблицы `users` и `pageviews_by_items` и считает число просмотров, число активных дней и дни с последней активности. Учитываются только пользователи с корректным email. По метрикам запрос делит их на три сегмента:

| Сегмент | Условие |
|---|---|
| `high_engagement` | 50 и больше просмотров и активность за последние 3 дня |
| `medium_engagement` | от 10 до 49 просмотров и активность за последние 7 дней |
| `low_engagement` | все остальные |

`CREATE OR REPLACE` полностью пересобирает таблицу при каждом запуске, и метрики за всю историю считаются заново. Для небольших данных это нормально. Когда данных станет много, помогут инкрементальная обработка (только новые строки), `partition` по дате или `MERGE INTO`. Но здесь полная пересборка оправданна: сегмент зависит от недавней активности и должен быть свежим.

### export_to_csv и upload_to_minio

Эти две `task` — `PythonOperator`. Первая функция сохраняет таблицу сегментов в CSV, вторая кладёт файл в `bucket`. В имя файла добавлена дата запуска.

### notify_success: письмо

Последняя `task`, `EmailOperator`, пишет команде маркетинга, что сегменты обновлены. Настройки SMTP берутся из переменных окружения `airflow.yaml`, а письма ловит MailHog. В production нужен настоящий SMTP-сервер.

### Зависимости

`Task` выстроены в цепочку: `segment_users >> export_csv >> upload_to_minio >> notify_success`. Здесь `export_csv` — имя переменной в коде, а `task_id` этой задачи — `export_to_csv`. Каждая ждёт успеха предыдущей. Если одна падает, остальные не запускаются, и неполные данные не уходят дальше.

![Упавший task останавливает следующие: письмо не уходит, пока файл не загружен](/assets/practical-data-engineering-with-apache-projects/ch05-failure-stops.png)

## Запуск и проверка

В разработке `DAG` запускают вручную: в списке `DAG` нажимают кнопку ▶, выбирают Trigger DAG и при желании задают дату или параметры. Каждая `task` проходит состояния queued, running и success (или failed). В production `DAG` запускает `scheduler`.

Проверяют результат в четырёх местах:

- в виде Grid все `task` зелёные, логи каждой доступны по клику;
- в Trino запрос `SELECT engagement_segment, COUNT(*) ... GROUP BY` показывает число пользователей по сегментам;
- в `bucket` MinIO лежит файл `segmented_users_YYYY-MM-DD.csv`;
- в MailHog (порт 8025) пришло письмо «[Airflow] User Engagement Segments Exported».

Скрипт `cleanup.sh` останавливает контейнеры и удаляет тома и сети.

## Итоги главы

- Airflow превращает ручной процесс в автоматический pipeline, который работает по расписанию.
- `Scheduler`, `executor`, `webserver`, `worker` и база метаданных работают вместе; для production нужен не `LocalExecutor`, а `CeleryExecutor` или `KubernetesExecutor`.
- `DAG` — это код, `operator` — шаблон, а `task` — его экземпляр; порядок задают `>>` и `<<`.
- `TrinoOperator` приходит из `provider package` и работает с Trino через `connection`.
- Trino с TLS и паролем требует keystore, `password.db` и `shared secret`. Настройки `allow-insecure-over-http` и `verify: false` годятся только для разработки.
- `CREATE OR REPLACE` проще всего, но пересчитывает всё. Для больших данных нужны инкрементальные запуски, `partition` или `MERGE INTO`.
- Если `task` упала, следующие не запускаются: так неполные данные не доходят до людей.
- Авторы называют итог: время до результата упало с дней до часов, ручные ошибки исчезли. Дальше можно добавить `DAG` для проверок качества и обучения моделей, ветвление, `sensor`, повторные попытки и CI/CD.

## Ключевые термины

| Термин | Значение |
|---|---|
| оркестрация (`orchestration`) | Запуск шагов pipeline в нужном порядке и по расписанию |
| `DAG` | Граф задач с направленными зависимостями без циклов |
| `task` | Один шаг `DAG`, экземпляр `operator` |
| `operator` | Шаблон `task`: Python, Bash, email, SQL |
| `sensor` | `Operator`, который ждёт условие |
| `XCom` | Передача небольшого результата между `task` |
| `scheduler` | Запускает `DAG` по расписанию и отдаёт `task` в `executor` |
| `executor` | Решает, как запускать `task` |
| `worker` | Процесс, который выполняет `task` |
| `connection` | Адрес и учётные данные внешней системы в Airflow |

## Что это значит на практике

- Если вы регулярно запускаете скрипт руками, оформите его как `DAG`: расписание, порядок и логи уже есть.
- Разбивайте работу на маленькие `task`: упавший шаг легче найти.
- Не берите «сегодня» из `CURRENT_DATE` внутри запроса. Передавайте дату запуска, тогда повторный запуск даст тот же результат.
- Пароли и адреса храните в `connection`, а не в коде `DAG`.
- Перед production замените `LocalExecutor`, `verify: false`, пароль `admin` и MailHog.

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку. Trino у нас нет, поэтому запрос сегментов работает в DuckDB. Он оформлен как макрос: дата «сегодня» приходит в него параметром.

### Шаг 1. Создаём данные и запрос

```sql
CREATE OR REPLACE TABLE silver_users AS
SELECT i AS id, 'user' || i || '@example.com' AS email, 'User ' || i AS full_name,
       i % 10 <> 0 AS valid_email
FROM range(1, 201) t(i);

CREATE OR REPLACE TABLE silver_pageviews_by_items AS
SELECT u.id AS user_id, 'item' || (v % 5) AS page,
       CAST(DATE '2025-01-10' - CAST((v + u.id) % 12 AS INTEGER) AS TIMESTAMP) AS received_at
FROM silver_users u, range(1, 61) t(v)
WHERE v <= (u.id * 7) % 60;

-- запрос книги как функция даты: "сегодня" приходит параметром
CREATE OR REPLACE MACRO segments(today) AS TABLE
SELECT
    u.id AS user_id,
    COUNT(p.page) AS total_pageviews,
    MAX(DATE(p.received_at)) AS last_active_date,
    DATE_DIFF('day', MAX(DATE(p.received_at)), today) AS days_since_last_active,
    CASE
        WHEN COUNT(p.page) >= 50 AND DATE_DIFF('day', MAX(DATE(p.received_at)), today) <= 3
            THEN 'high_engagement'
        WHEN COUNT(p.page) BETWEEN 10 AND 49 AND DATE_DIFF('day', MAX(DATE(p.received_at)), today) <= 7
            THEN 'medium_engagement'
        ELSE 'low_engagement'
    END AS engagement_segment
FROM silver_users u
LEFT JOIN silver_pageviews_by_items p ON u.id = p.user_id
WHERE u.valid_email
GROUP BY u.id;
```

### Шаг 2. Проверяем

У каждого десятого пользователя плохой email, поэтому в сегменты попадают 180 из 200.

```sql
SELECT (SELECT COUNT(*) FROM silver_users) AS users,
       (SELECT COUNT(*) FROM silver_pageviews_by_items) AS pageviews,
       (SELECT COUNT(*) FROM segments(DATE '2025-01-10')) AS segmented_users;
```

```text
┌───────┬───────────┬─────────────────┐
│ users │ pageviews │ segmented_users │
│ int64 │   int64   │      int64      │
├───────┼───────────┼─────────────────┤
│   200 │      5880 │             180 │
└───────┴───────────┴─────────────────┘
```

### Шаг 3. Пересобираем таблицу gold

Это то же, что делает первая `task` `DAG`: `CREATE OR REPLACE` и счёт по сегментам.

```sql
CREATE OR REPLACE TABLE gold_segments AS SELECT * FROM segments(DATE '2025-01-10');

SELECT engagement_segment, COUNT(*) AS user_count
FROM gold_segments
GROUP BY engagement_segment
ORDER BY engagement_segment;
```

```text
┌────────────────────┬────────────┐
│ engagement_segment │ user_count │
│      varchar       │   int64    │
├────────────────────┼────────────┤
│ high_engagement    │         30 │
│ low_engagement     │         30 │
│ medium_engagement  │        120 │
└────────────────────┴────────────┘
```

### Тот же запрос внутри DAG на Airflow 3

Файл [ch05_segments_dag.py](https://github.com/surfalytics/dataengineer_ru/blob/main/scripts/practical-de-apache-code/ch05_segments_dag.py) собирает те же четыре `task`: `@task` с DuckDB вместо `TrinoOperator`, папка вместо MinIO, файл вместо письма. Главное в нём:

```python
# не запускается: фрагмент DAG, полный файл ch05_segments_dag.py
@dag(dag_id="ch05_user_engagement_segments", schedule="@daily",
     start_date=pendulum.datetime(2025, 1, 1, tz="UTC"), catchup=False)
def user_engagement_segments():
    @task
    def segment_users(ds=None):  # ds: дата запуска, а не CURRENT_DATE
        ...

    segmented = segment_users()
    exported = export_to_csv()
    segmented >> exported                        # порядок задан явно
    notify_success(upload_to_bucket(exported))   # порядок следует из передачи имени файла
```

Скрипт `ch05_check.py` запускает `DAG` без сервера через `dag.test()` на три даты. Третья дата повторяет первую: так проверяется повторный запуск.

```bash
scripts/practical-de-apache-code/practical-python -I scripts/practical-de-apache-code/ch05_check.py
```

```text
ошибки импорта: нет
запуск 2025-01-10:
  segment_users: success
  export_to_csv: success
  upload_to_bucket: success
  notify_success: success
  сегменты: high_engagement=30, low_engagement=30, medium_engagement=120
запуск 2025-01-15:
  segment_users: success
  export_to_csv: success
  upload_to_bucket: success
  notify_success: success
  сегменты: low_engagement=60, medium_engagement=120
запуск 2025-01-10:
  segment_users: success
  export_to_csv: success
  upload_to_bucket: success
  notify_success: success
  сегменты: high_engagement=30, low_engagement=30, medium_engagement=120
файлы в bucket: segmented_users_2025-01-10.csv segmented_users_2025-01-15.csv
письма: 2025-01-10.txt 2025-01-15.txt
строк в CSV за 2025-01-10: 180
```

На 15 января сегмента `high_engagement` уже нет: последний просмотр был 10 января. Повторный запуск 10 января дал тот же результат.

### Задания

1. Покажите, что повторная пересборка за ту же дату ничего не меняет.
2. Узнайте, как пользователи перешли между сегментами с 10 на 15 января.

<details><summary>Решение 1</summary>

```sql
SELECT COUNT(*) AS different_rows
FROM (SELECT * FROM segments(DATE '2025-01-10') EXCEPT SELECT * FROM gold_segments);
```

```text
┌────────────────┐
│ different_rows │
│     int64      │
├────────────────┤
│              0 │
└────────────────┘
```

Различий нет: запрос зависит только от данных и даты, поэтому `DAG` можно перезапускать.
</details>

<details><summary>Решение 2</summary>

```sql
SELECT a.engagement_segment AS on_jan_10, b.engagement_segment AS on_jan_15, COUNT(*) AS users
FROM segments(DATE '2025-01-10') a
JOIN segments(DATE '2025-01-15') b USING (user_id)
GROUP BY ALL
ORDER BY ALL;
```

```text
┌───────────────────┬───────────────────┬───────┐
│     on_jan_10     │     on_jan_15     │ users │
│      varchar      │      varchar      │ int64 │
├───────────────────┼───────────────────┼───────┤
│ high_engagement   │ low_engagement    │    30 │
│ low_engagement    │ low_engagement    │    30 │
│ medium_engagement │ medium_engagement │   120 │
└───────────────────┴───────────────────┴───────┘
```

Все 30 активных пользователей за пять дней молчания стали `low_engagement`: условие «активность за 3 дня» перестало выполняться.
</details>

## Вопросы для самопроверки

1. Какие части Airflow нужны, чтобы `DAG` запустился по расписанию, и что делает каждая?
2. Чем `operator` отличается от `task`? Приведите пример из DAG этой главы.
3. Почему `TrinoOperator` требует настройки TLS в Trino? Какие две настройки допустимы только в разработке?
4. Когда `CREATE OR REPLACE TABLE` в ежедневном `DAG` оправдан, а когда пора перейти на инкрементальный запуск?
5. Что произойдёт с `notify_success`, если упадёт `upload_to_minio`? Почему это хорошо?
6. Почему в нашей версии «сегодня» приходит параметром, а не из `CURRENT_DATE`? Что это даёт при повторном запуске?

Предыдущая: [Визуализация в Superset](/book-summaries/engineering/practical-data-engineering-with-apache-projects/04-superset/). Следующая: [CDC на Kafka и Debezium](/book-summaries/engineering/practical-data-engineering-with-apache-projects/06-cdc-kafka-debezium/).
