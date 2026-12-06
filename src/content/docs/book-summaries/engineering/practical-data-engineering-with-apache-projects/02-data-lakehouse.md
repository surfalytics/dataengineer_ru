---
title: "Practical Data Engineering with Apache Projects, глава 2: Строим lakehouse"
head:
  - tag: title
    content: "Строим lakehouse на Apache Iceberg: Spark и MinIO | Инжиниринг Данных"
description: "Конспект главы 2 Practical Data Engineering with Apache Projects на русском. Lakehouse, формат таблиц Iceberg, Spark, MinIO, REST catalog, hidden partitioning и PyIceberg."
sidebar:
  order: 2
  label: "2. Строим lakehouse"
tags:
  - books
  - iceberg
  - lakehouse
---

**Главная мысль:** `lakehouse` соединяет дешёвое хранение файлов, как в `data lake`, с транзакциями и схемой, как в `data warehouse`. Это работает благодаря формату таблиц Apache Iceberg: он добавляет слой метаданных поверх обычных файлов. Автор поднимает минимальный `lakehouse` в Docker и пробует Iceberg руками.

## О чём глава

В [первой главе](/book-summaries/engineering/practical-data-engineering-with-apache-projects/01-foundational-concepts/) автор разобрал основы и представил вымышленный магазин OneShop. Теперь данных у магазина много: пользователи и покупки лежат в MySQL, а события с сайта приходят полуструктурированными. Поэтому команда выбирает `lakehouse` и строит его только на открытых компонентах. Нужны единая платформа для разных источников, масштабирование с контролем стоимости и основа для `real-time` дашбордов, ML и Generative AI.

В главе:

- почему `data warehouse` и `data lake` по отдельности не справляются;
- что такое `lakehouse` и формат таблиц;
- как устроен стенд из Spark, MinIO и `REST catalog`;
- как создать таблицу Iceberg, записать и прочитать данные.

![Две отдельные системы и один lakehouse](/assets/practical-data-engineering-with-apache-projects/ch02-lakehouse-vs-two-systems.png)

Сверху показана схема «озеро плюс хранилище»: между ними нужен `ETL`. Снизу `lakehouse` обслуживает отчёты и модели с одной копии данных.

## Проблемы data warehouse и data lake

`Data warehouse` даёт `ACID`-транзакции, согласованные данные, быстрые запросы и защиту. Но у него есть слабые места: плохая масштабируемость, дорогое проприетарное хранение, жёсткие схемы и неумение работать с неструктурированными данными. Из-за этого компании держат несколько систем, строят сложные `ETL` и создают изолированные массивы данных (data silos). Хранить исторические данные становится слишком дорого.

Тогда появились `data lake`. Они дёшево хранят любые данные: потоки с IoT-устройств, соцсети, события приложений. Однако у озёр свои проблемы:

- Нет проверки схемы: работает подход `schema on read` (структуру применяют при чтении), поэтому качество данных страдает.
- Мало управления метаданными, индексов и оптимизации запросов, поэтому запросы медленные.
- Главное: нет транзакций, и при одновременных операциях нельзя гарантировать целостность данных.

В итоге организации держали обе системы: озеро для сырых данных и data science, хранилище для структурированных данных и BI. Данные между ними переносили `ETL pipeline`. Автор перечисляет цену такого подхода: `pipeline` нужно постоянно планировать и мониторить, хранение дублируется, между загрузкой и анализом появляется задержка, а согласованность систем трудно удержать.

## Что такое lakehouse

`Lakehouse` объединяет сильные стороны обоих подходов. Главная идея, по словам автора: задать данным структуру и схему и при этом сохранить дешёвое и масштабируемое объектное хранилище. Для этого нужны специальные форматы таблиц и система метаданных: они дают `ACID`, проверку схемы и оптимизацию запросов прямо поверх файлов. Одна платформа обслуживает data science, ML и BI, а структурированные и неструктурированные данные лежат вместе.

### Формат таблиц

Формат таблиц — это спецификация, которая описывает, как набор файлов превращается в логическую таблицу. Файловые форматы, такие как Parquet и ORC, кодируют данные внутри одного файла. Формат таблиц стоит выше: он управляет множеством файлов и добавляет `schema evolution`, `partition` и транзакции. Именно слой метаданных даёт эти возможности на простом объектном хранилище.

Форматов несколько: Apache Hudi, Delta Lake и Apache Iceberg. Автор выбирает Iceberg: его создали в Netflix и передали Apache Software Foundation. Он поддерживает `schema evolution`, hidden partitioning (скрытое разбиение, см. ниже), `time travel` и `ACID`, поэтому подходит для больших озёр.

![Слои Iceberg: каталог, метаданные, snapshot и файлы](/assets/practical-data-engineering-with-apache-projects/ch02-table-format-layers.png)

Запрос идёт сверху вниз: каталог указывает на текущий файл метаданных, тот хранит схему и ссылку на `snapshot`, а `snapshot` перечисляет файлы Parquet.

## Стенд для работы

Код главы лежит в репозитории книги, в папке `chapter-02`. Там `docker-compose.yaml` поднимает четыре сервиса:

| Сервис | Что делает |
|---|---|
| `spark-iceberg` | Свой образ: Python 3, Spark с поддержкой Iceberg, Jupyter и PyIceberg. Spark работает в локальном режиме |
| `rest` | `REST catalog` Iceberg. Управляет метаданными, а в роли хранилища использует MinIO |
| `minio` | Объектное хранилище с S3 API |
| `mc` | Клиент MinIO: при старте создаёт `bucket` `warehouse` |

![Архитектура стенда: Jupyter, Spark, REST catalog и MinIO](/assets/practical-data-engineering-with-apache-projects/ch02-lab-architecture.png)

Spark читает и пишет файлы данных прямо в MinIO. Каталог отвечает только за метаданные, а их файлы тоже лежат в MinIO.

### Dockerfile образа spark-iceberg

Образ собирают на Python 3.10 с Java 11 для Spark. В него ставят Jupyter, PyIceberg 0.7.1 и JupySQL, скачивают Spark 3.5.2 и кладут jar Iceberg 1.6.0 в папку `jars`. Если Spark уже установлен, Iceberg подключают флагом `--packages` или копированием jar.

Два конфигурационных файла связывают части стенда:

- `spark-defaults.conf` описывает каталог `demo`: тип `rest`, адрес `http://rest:8181`, реализация `S3FileIO` и склад `s3://warehouse/wh/`. Так Spark узнаёт, где каталог и где данные.
- `.pyiceberg.yaml` настраивает PyIceberg на тот же `REST catalog` и MinIO.

### Запуск

Команды `docker-compose build` и `docker-compose up -d` собирают образ и поднимают все контейнеры. Автор оговаривается: это площадка для изучения Iceberg, а не боевое хранилище. Адреса сервисов: Jupyter `localhost:8888`, Spark UI `localhost:8080`, MinIO `localhost:9001`, `REST catalog` `localhost:8181`.

В консоли MinIO входят с логином `admin` и паролем `password`. Их задают переменные окружения в compose-файле, и их можно менять. Там же виден `bucket` `warehouse` (контейнер объектов). Его создаёт сервис `mc`: он очищает старый `bucket`, создаёт новый и делает его публичным. Публичный доступ годится только для локальной учёбы.

## Первая таблица Iceberg

Работа идёт в блокноте Jupyter по адресу `localhost:8888/lab`. Блокнот удобен тем, что код запускается сразу, а пояснения к нему можно писать рядом. Магия `%%sql` из JupySQL позволяет писать SQL прямо в ячейке.

Сначала создаём базу `accounts` и таблицу `users`:

```sql
-- не запускается: Spark SQL, он выполняется в скрипте ch02_lakehouse.py
CREATE TABLE IF NOT EXISTS accounts.users (
    id INT, first_name VARCHAR(25), last_name VARCHAR(25), email VARCHAR(50)
)
USING iceberg
PARTITIONED BY (truncate(1, last_name))
```

Выражение `truncate(1, last_name)` показывает hidden partitioning. Таблица делится на `partition` по первой букве фамилии, но отдельной колонки для этого не появляется, и запросы остаются простыми. Запрос фильтрует по `last_name`, а движок сам находит нужную папку.

![Hidden partitioning: truncate по первой букве фамилии](/assets/practical-data-engineering-with-apache-projects/ch02-hidden-partitioning.png)

Сразу после `CREATE TABLE` в MinIO появляется один файл метаданных, данных ещё нет. Путь к нему содержит имя базы и таблицы. Начать заново можно через `DROP TABLE`.

Затем автор вставляет 10 пользователей. В папке `data` появляются каталоги по значению `partition`. Здесь фамилии дали 8 папок: A, F, G, H, J, M, S и W.

### Чтение через PyIceberg

Обычный `SELECT` работает, но автор показывает PyIceberg: интерфейс к Iceberg на чистом Python без Spark и JVM. Код загружает каталог `default` из `.pyiceberg.yaml`, открывает таблицу `accounts.users`, строит `scan` с фильтром `last_name LIKE 'M%'` и превращает результат в Arrow, а затем в Pandas. Остаются Middleton и Mackenzie. Запрос читает только `partition` M.

```python
# не запускается: PyIceberg в нашем стенде нет, замена в скрипте ch02_lakehouse.py (Spark SQL)
from pyiceberg.catalog import load_catalog

tbl = load_catalog('default').load_table('accounts.users')
df = tbl.scan(row_filter="last_name LIKE 'M%'").to_arrow().to_pandas()
```

### Команды PyIceberg CLI

CLI ставится вместе с PyIceberg и позволяет проверять таблицы без кода. `pyiceberg list` показывает базы, `pyiceberg list accounts` показывает таблицы базы, а `pyiceberg describe --entity=table accounts.users` описывает таблицу. В выводе нужно искать три вещи: спецификацию `partition`, текущую схему и указатель на текущий `snapshot`.

## Что мы запустили у себя

> **Пояснение:** в нашей лаборатории нет MinIO, `REST catalog` и Jupyter. Таблица Iceberg лежит в каталоге Hadoop во временной папке, Spark 4.1.4 запускается в Docker с Iceberg 1.12.0. Идеи те же. Скрипт [ch02_lakehouse.py](https://github.com/surfalytics/dataengineer_ru/blob/main/scripts/practical-de-apache-code/ch02_lakehouse.py) повторяет шаги книги и добавляет `snapshot`, `time travel` и `schema evolution`.

Скрипт создаёт ту же таблицу `accounts.users` и вставляет те же 10 строк. Затем он показывает файлы и фильтр `M%`, делает второй `append`, читает первый `snapshot` через `VERSION AS OF` и добавляет колонку `country`.

```text
-- файлы метаданных после CREATE TABLE
   v1.metadata.json
   version-hint.text
-- файлы метаданных после INSERT
   v1.metadata.json
   v2.metadata.json
   version-hint.text
-- папки data по partition
   last_name_trunc=A: 1 файл
   last_name_trunc=F: 1 файл
   last_name_trunc=G: 1 файл
   last_name_trunc=H: 1 файл
   last_name_trunc=J: 1 файл
   last_name_trunc=M: 1 файл
   last_name_trunc=S: 1 файл
   last_name_trunc=W: 1 файл
-- last_name LIKE 'M%'
   (6, 'Middleton')
   (8, 'Mackenzie')
-- строк сейчас
   12
-- строк в первом snapshot (time travel)
   10
-- файлов до и после ADD COLUMN
   10
   10
-- старая строка с новой колонкой
   (1, 'Ashford', None)
```

Каждая запись создаёт новый файл метаданных. `Time travel` по первому `snapshot` вернул прежние 10 строк. Колонка `country` появилась без перезаписи файлов: их по-прежнему 10, а у старой строки в ней `None`.

## Итоги главы

- `Data warehouse` надёжен, но дорог и жёсток, а `data lake` дёшев и гибок, но без схемы и транзакций.
- Две системы вместе требуют постоянных `ETL pipeline`, дублируют хранение и дают задержки.
- `Lakehouse` берёт файлы в объектном хранилище и добавляет транзакции, схему и оптимизацию запросов через формат таблиц.
- Формат таблиц управляет файлами как таблицей, а Parquet только кодирует данные внутри файла.
- Iceberg даёт `schema evolution`, hidden partitioning, `time travel` и `ACID`.
- Стенд из Spark, MinIO и `REST catalog` в Docker подходит для учёбы, но не для продакшена.
- Для продакшена автор советует распределённое облачное развёртывание: операции из главы остаются теми же.

## Ключевые термины

| Термин | Значение |
|---|---|
| `lakehouse` | Хранилище с таблицами поверх файлов в объектном хранилище |
| `data warehouse` | Хранилище для структурированных данных с `ACID` и быстрыми запросами |
| формат таблиц | Спецификация, которая превращает набор файлов в таблицу |
| `schema on read` | Структуру данных применяют только при чтении |
| каталог Iceberg | Хранит указатель на текущие метаданные таблицы |
| hidden partitioning | `Partition` по преобразованию колонки без отдельной колонки |
| `snapshot` | Версия таблицы Iceberg после коммита |

## Что это значит на практике

- Прежде чем строить второй `ETL` между озером и хранилищем, проверьте, не хватит ли формата таблиц поверх озера.
- Учебные пароли `admin` и публичный `bucket` оставляйте только на локальной машине.

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку. DuckDB не читает Iceberg в нашем уроке, поэтому мы моделируем идею: таблицу `files_meta` со списком файлов и их `partition`. Такой список ведёт слой метаданных Iceberg.

### Шаг 1. Создаём таблицу и список файлов

```sql
CREATE OR REPLACE TABLE users AS
SELECT * FROM (VALUES
  (1, 'Anna', 'Ashford', 1), (2, 'Benjamin', 'Harper', 1), (3, 'Cora', 'Whitmore', 1),
  (4, 'Daniel', 'Johannsson', 1), (5, 'Elena', 'Jackson', 1), (6, 'Frances', 'Middleton', 1),
  (7, 'Gus', 'Garner', 1), (8, 'Hugo', 'Mackenzie', 1), (9, 'Irene', 'Fenwick', 1),
  (10, 'Jasmine', 'Sutton', 1), (11, 'Ira', 'Moreau', 2), (12, 'Sam', 'Arden', 2)
) t(id, first_name, last_name, snap);

-- один «файл» на пару (snapshot, partition)
CREATE OR REPLACE TABLE files_meta AS
SELECT snap, left(last_name, 1) AS part, count(*) AS records
FROM users GROUP BY snap, part;
```

### Шаг 2. Проверяем

Метаданные должны совпадать с данными: сумма записей по всем файлам равна числу строк в таблице, то есть 12.

```sql
SELECT count(*) AS files_meta_rows, sum(records) AS records_in_meta, (SELECT count(*) FROM users) AS rows_in_users
FROM files_meta;
```

```text
┌─────────────────┬─────────────────┬───────────────┐
│ files_meta_rows │ records_in_meta │ rows_in_users │
│      int64      │     int128      │     int64     │
├─────────────────┼─────────────────┼───────────────┤
│              10 │              12 │            12 │
└─────────────────┴─────────────────┴───────────────┘
```

### Задания

1. Какие файлы нужно прочитать для запроса `last_name LIKE 'M%'`?
2. Сколько строк было в первом `snapshot`?
3. Добавьте колонку `country`. Изменится ли список файлов?

<details><summary>Решение</summary>

Задание 1. Движку нужны только файлы с `part = 'M'`: 2 из 10.

```sql
SELECT snap, part, records FROM files_meta WHERE part = 'M' ORDER BY snap;
```

```text
┌───────┬─────────┬─────────┐
│ snap  │  part   │ records │
│ int32 │ varchar │  int64  │
├───────┼─────────┼─────────┤
│     1 │ M       │       2 │
│     2 │ M       │       1 │
└───────┴─────────┴─────────┘
```

Задание 2. `Time travel` читает только файлы с `snap <= 1`.

```sql
SELECT count(*) AS rows_in_snapshot_1 FROM users WHERE snap <= 1;
```

```text
┌────────────────────┐
│ rows_in_snapshot_1 │
│       int64        │
├────────────────────┤
│                 10 │
└────────────────────┘
```

Задание 3. Список файлов не меняется: старые файлы остаются как есть, у старых строк в новой колонке `NULL`.

```sql
ALTER TABLE users ADD COLUMN country VARCHAR;

SELECT id, last_name, country FROM users WHERE id = 1;
```

```text
┌───────┬───────────┬─────────┐
│  id   │ last_name │ country │
│ int32 │  varchar  │ varchar │
├───────┼───────────┼─────────┤
│     1 │ Ashford   │ NULL    │
└───────┴───────────┴─────────┘
```

</details>

## Вопросы для самопроверки

1. Почему `data lake` без формата таблиц не может гарантировать целостность при одновременной записи?
2. Чем формат таблиц отличается от файлового формата вроде Parquet?
3. Зачем в `lakehouse` отдельный каталог и что он хранит?
4. Чем hidden partitioning удобнее обычного `partition` по отдельной колонке?
5. Когда стенд из этой главы нельзя использовать, и что нужно заменить при переходе в продакшен?

Предыдущая: [Основы data engineering](/book-summaries/engineering/practical-data-engineering-with-apache-projects/01-foundational-concepts/). Следующая: [Пакетный ETL на Spark](/book-summaries/engineering/practical-data-engineering-with-apache-projects/03-batch-etl-spark/).
