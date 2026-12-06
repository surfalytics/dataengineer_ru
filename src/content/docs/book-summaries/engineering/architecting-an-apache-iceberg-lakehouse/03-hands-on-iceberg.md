---
title: "Architecting an Apache Iceberg Lakehouse, глава 3: Практика с Apache Iceberg"
head:
  - tag: title
    content: "Iceberg на практике: Spark, Dremio, Superset | Инжиниринг Данных"
description: "Конспект главы 3 Architecting an Apache Iceberg Lakehouse на русском. Docker Compose, Spark, Nessie, MinIO, Dremio, Superset, snapshot и time travel."
sidebar:
  order: 3
  label: "3. Практика с Apache Iceberg"
tags:
  - books
  - iceberg
  - lakehouse
---

**Главная мысль:** лучший способ понять `lakehouse` — собрать его целиком на ноутбуке. Данные идут из PostgreSQL через Spark в таблицы Iceberg, Dremio читает их, а Superset рисует дашборд. Каждый инструмент занимает свой слой, и на примере видно, как слои работают вместе.

## О чём глава

[Глава 2](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/02-iceberg-and-lakehouse/) описала устройство Iceberg и пять слоёв lakehouse. Здесь автор переходит от теории к практике: мы поднимаем весь стек в Docker и проходим путь одной таблицы от операционной базы до графика.

- пример и стек: какие сервисы поднимаем и зачем;
- запись в Iceberg из Spark: пространство имён, таблица, файлы в хранилище;
- чтение через Dremio: подключение к каталогу, отсечение, snapshot, time travel;
- дашборд в Superset.

![Схема пути данных: PostgreSQL, Spark, таблицы Iceberg, Dremio, Superset и слои lakehouse, которые они занимают](/assets/architecting-an-apache-iceberg-lakehouse/ch03-stack.png)

Схема читается слева направо. Верхний ряд показывает инструменты, нижний — слой lakehouse, который занимает каждый из них.

## Наш пример и стек

Автор берёт Dremio и Nessie, потому что с ними проще начать и он хорошо их знает. А в реальных проектах чаще встречаются Spark, Flink и Trino: их мы разберём в следующих главах.

Данные — продажи сети магазинов одежды: товары и категории, магазины, возрастные группы покупателей, маркетинговые кампании. Такие данные есть почти в любой компании. В жизни они могут попадать в PostgreSQL напрямую или идти через Kafka, но для примера автор берёт простой источник — PostgreSQL. Spark переносит данные в Iceberg, Dremio готовит представления (`views`) по регионам, сегментам покупателей и кампаниям, а Superset строит дашборды для маркетинга и продаж. Код главы лежит в репозитории автора на GitHub.

### Что поднимает Docker Compose

Сервисы описаны в одном файле `docker-compose.yml`. Все они живут в общей сети `lakehouse-net` и видят друг друга по имени контейнера.

| Сервис | Роль | Слой | Порты на хосте |
|---|---|---|---|
| PostgreSQL | операционная база, источник | — | 5435 |
| MinIO | S3-совместимое хранилище, файлы данных и метаданных | слой хранения | 9000 (API), 9001 (консоль) |
| Apache Spark (с Jupyter) | читает Postgres, пишет Iceberg | слой `ingestion` | 8888 (Jupyter), 8080, 7077 |
| Nessie | каталог таблиц | слой каталога | 19120 |
| Dremio | SQL-движок, представления | слой `federation` | 9047 (UI), 31010, 32010 |
| Apache Superset | BI-дашборды | слой потребления | 8088 |

Nessie в примере хранит всё в памяти. Этого хватает для обучения, но после перезапуска каталог пустеет. MinIO стартует с тестовыми ключами `admin` и `password`.

Нужен только Docker Desktop (проверка: `docker --version`). Дальше достаточно одной команды `docker-compose up -d` и проверки через `docker ps`: должны работать шесть контейнеров.

### Как контейнеры работают вместе

Задание на загрузку запускает Python-скрипт со Spark: он читает Postgres, а в настройках сессии указаны Nessie как каталог и MinIO как место для файлов. Файлы данных и метаданных уходят в MinIO, а Nessie получает новое состояние таблицы. Dremio использует те же Nessie и MinIO, поэтому видит те же таблицы без копирования. Наконец, к Dremio подключается Superset.

После запуска проверяем сервисы в браузере: MinIO на порту 9001, Dremio на 9047 (там создаём учётную запись администратора), Jupyter на 8888, Superset на 8088 (вход `admin` / `admin`). Postgres доступен любому клиенту на `localhost:5435`.

## Таблицы Iceberg в Spark

Так часто работают команды в реальных lakehouse: берут данные из транзакционной системы и кладут их в открытый, управляемый формат. Автор просит заранее подумать, как часто меняются данные и что нужно: `batch`, `micro-batch` или `streaming`. От этого зависит архитектура `ingestion`, к которой мы вернёмся в [главе 6](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/06-ingestion-layer/).

### Данные в PostgreSQL

Заходим в оболочку Postgres командой `docker exec -it postgres psql -U myuser mydb`. Создаём таблицу `fashion_sales` и вставляем в неё пять строк. В таблице восемь столбцов: `id`, название товара, категория, сумма, дата, магазин, возрастная группа покупателя и кампания. Дальше выходим командой `\q`.

### Spark и настройка Iceberg

Сначала готовим хранилище. В консоли MinIO создаём bucket `warehouse`: туда Spark будет писать таблицы. Потом открываем Jupyter и создаём ноутбук.

Ещё нужен IP-адрес контейнера MinIO: его даёт `docker network inspect <имя сети>`. Обычно хватает имени контейнера, но автор предупреждает: Docker DNS в этом упражнении иногда не находит MinIO по имени, поэтому надёжнее взять IP.

В ноутбуке сначала задаём три переменные: адрес Nessie (`http://nessie:19120/api/v1`), путь `s3://warehouse/` и адрес MinIO (`http://<minio_ip>:9000`). Потом собираем конфигурацию Spark:

| Что настраиваем | Зачем |
|---|---|
| `spark.jars.packages` | подключает драйвер PostgreSQL, Iceberg runtime для Spark 3.5, расширения Nessie и AWS SDK для S3 |
| `spark.sql.extensions` | включает SQL-расширения Iceberg и Nessie |
| `spark.sql.catalog.nessie` | регистрирует каталог `nessie` с классом `SparkCatalog` и реализацией Nessie |
| `uri`, `ref` | адрес сервера Nessie и ветка `main` |
| `s3.endpoint`, `warehouse`, `io-impl` | где лежат файлы и как к ним обращаться (`S3FileIO`) |
| `authentication.type` | `NONE`: для простоты без авторизации |

Эти настройки позволяют Spark писать в таблицы, которые ведёт Nessie, и хранить файлы в MinIO. Сессия создаётся вызовом `SparkSession.builder.config(conf=conf).getOrCreate()`.

### Загрузка данных из PostgreSQL в Iceberg

Spark читает таблицу по JDBC в DataFrame, но перед записью нужно создать пространство имён (`namespace`). Это логическая группа таблиц в каталоге, вроде схемы в хранилище данных. Физической папки она при этом не создаёт.

```python
# не запускается: нужен Spark с Iceberg
spark.sql("CREATE NAMESPACE IF NOT EXISTS nessie.sales")
sales_df = spark.read.jdbc(url=jdbc_url, table="fashion_sales", properties=properties)
sales_df.writeTo("nessie.sales.fashion_sales").createOrReplace()
spark.read.table("nessie.sales.fashion_sales").show()
```

Первая строка создаёт пространство имён, вторая читает Postgres, третья пишет таблицу Iceberg, четвёртая проверяет результат. Запись кладёт файлы данных в MinIO и регистрирует таблицу в Nessie: каталог узнаёт её имя, схему и место файла метаданных. Поэтому другие инструменты находят таблицу без дополнительной интеграции.

![Что делает запись Spark: файлы в MinIO, запись о таблице в Nessie, чтение в Dremio](/assets/architecting-an-apache-iceberg-lakehouse/ch03-write-result.png)

Схема показывает два следа одной записи: файлы уходят в хранилище, а ссылка на текущее состояние — в каталог.

### Проверка в MinIO

Открываем bucket `warehouse` и папку таблицы. Там три вида файлов:

- Parquet — сами данные;
- JSON — файлы метаданных верхнего уровня структуры Iceberg из главы 2;
- Avro — манифесты и списки манифестов.

То есть Spark записал данные как Parquet в объектное хранилище, а рядом с ними появилась иерархия метаданных.

## Чтение таблиц через Dremio

Dremio — это движок, который выполняет SQL прямо по данным в озере. Для него таблица Iceberg выглядит как таблица в обычном хранилище, хотя данные никто не копировал. Позже в книге появятся другие движки, в том числе Trino и DuckDB.

### Подключение к Nessie

Dremio надо подключить к каталогу. В интерфейсе выбираем Add Source, тип Nessie и заполняем три группы настроек:

- General: имя источника `Nessie`, адрес `http://nessie:19120/api/v2` (у Dremio версия API v2, у Spark выше была v1), без аутентификации;
- Storage: корень `warehouse`, ключи `admin` и `password`, шифрование отключено (нет SSL);
- свойства подключения `fs.s3a.path.style.access = true`, `fs.s3a.endpoint = minio:9000`, `dremio.s3.compat = true`: они нужны, чтобы Dremio работал с S3-совместимым MinIO.

После сохранения Dremio сам находит таблицы, которые зарегистрированы в Nessie. При этом в боевой среде каталог нужно защищать: управление доступом — тема [главы 7](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/07-catalog-layer/).

### Запросы, отсечение и метаданные

Теперь работает обычный SQL: `SELECT * FROM nessie.sales.fashion_sales;` возвращает те же пять строк, что пришли из Postgres.

Главное преимущество Iceberg здесь — отсечение (`pruning`) по метаданным. Таблица хранит статистику по каждому файлу, поэтому движок может не читать файлы, где нужных значений быть не может. Пример автора: ищем `sales_amount` равное 35, а в файле значения лежат от 38 до 40. Такой файл можно пропустить. В итоге запросы остаются быстрыми, даже когда таблица растёт.

Схема отсечения по статистике min и max есть в [главе 2](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/02-iceberg-and-lakehouse/): там запрос пропускает файл, диапазон значений которого не подходит под условие.

Таблицы метаданных (`metadata tables`) показывают историю таблицы. В Dremio snapshot'ы показывает функция `table_snapshot` (синтаксис зависит от движка, другие варианты есть в приложении A книги):

```sql
-- не запускается: нужен Dremio
SELECT * FROM TABLE( table_snapshot( 'nessie.sales.fashion_sales' ) );
```

### Time travel

`Snapshot` — это состояние таблицы после одной фиксации изменения. Зная его ID или время, можно прочитать старую версию таблицы (`time travel`):

```sql
-- не запускается: нужен Dremio
SELECT * FROM nessie.sales.fashion_sales AT SNAPSHOT '<snapshot_id>';
SELECT * FROM nessie.sales.fashion_sales AT TIMESTAMP '<timestamp>';
```

Так проще найти ошибку в данных: сравнить таблицу до и после изменения. Time travel нужен и для аудита и compliance, потому что прошлые данные остаются доступными для проверки. Автор в тексте называет таблицу то `fashion_sales`, то `sales_data`: правильное имя в нашем примере — `fashion_sales`.

Новый snapshot ссылается на старые файлы и добавляет новые, поэтому старая версия никуда не пропадает. Схему snapshot и `time travel` смотрите в [главе 2](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/02-iceberg-and-lakehouse/).

## Дашборд в Superset

Superset — открытый BI-инструмент для дашбордов по SQL-источникам. Запускаем его командой `docker-compose up -d superset` и инициализируем (`docker exec -it superset superset init`): создаются пользователи, служебные таблицы и роли.

Дальше шаги такие:

1. Подключаем Dremio: Settings, Database Connections, тип Other, URI `dremio+flight://USER:PASSWORD@dremio:32010/?UseEncryption=false`. Это протокол Arrow Flight, подробнее о протоколах — в [главе 8](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/08-federation-layer/). В боевой среде нужно `UseEncryption=true`.
2. Создаём датасет из таблицы `nessie.sales.fashion_sales`.
3. Делаем линейный график `Sales by Day`: ось X `sales_date`, метрика `SUM(sales_amount)`.
4. Делаем круговую диаграмму `Sales by Category`: измерение `category`, метрика `SUM(sales_amount)`.
5. Собираем оба графика в дашборд `Sales Analytics` и публикуем.

Автор подчёркивает, что для Superset таблица Iceberg ничем не отличается от таблицы в базе или хранилище. В этом смысл открытого формата: потребители не меняют привычную работу, а любой инструмент на любом шаге можно заменить. В конце окружение выключаем: `docker compose down -v` (флаг `-v` удаляет тома с данными).

## Итоги главы

- Весь lakehouse поднимается локально через Docker Compose из шести сервисов: MinIO, Spark, Nessie, Dremio, Superset и PostgreSQL.
- MinIO играет роль слоя хранения: в нём лежат файлы данных и метаданных Iceberg.
- Nessie — каталог, который следит за таблицами, поэтому Spark и Dremio видят одни и те же таблицы.
- Spark забирает данные из PostgreSQL и записывает их в таблицу Iceberg внутри пространства имён.
- В хранилище после записи лежат Parquet с данными, JSON с метаданными верхнего уровня и Avro с манифестами.
- Dremio читает таблицы прямо из объектного хранилища, а статистика файлов позволяет пропускать ненужные файлы.
- Snapshot'ы дают time travel: старое состояние таблицы доступно для отладки и аудита.
- Superset подключается к Dremio и работает с таблицами Iceberg как с обычными, поэтому инструменты в стеке заменяемы.

## Ключевые термины

| Термин | Значение |
|---|---|
| `lakehouse` | Архитектура: возможности хранилища данных поверх файлов в объектном хранилище |
| слой `ingestion` | Слой, который переносит данные в таблицы Iceberg (в примере Spark) |
| слой каталога | Слой, где каталог хранит состояние таблиц (в примере Nessie) |
| слой `federation` | Слой единого доступа к данным из разных систем (в примере Dremio) |
| слой потребления | Слой BI и приложений, которые читают таблицы (в примере Superset) |
| пространство имён | Логическая группа таблиц в каталоге, вроде схемы |
| файл метаданных таблицы | Корневой JSON-файл: схема, настройки разбиения, список snapshot |
| файл манифеста | Avro-файл со списком файлов данных и статистикой по столбцам |
| отсечение | Пропуск файлов, которые не нужны запросу, по статистике из метаданных |
| snapshot | Состояние таблицы после одной фиксации изменения |
| `time travel` | Чтение таблицы на момент времени или по ID snapshot |
| таблицы метаданных (`metadata tables`) | Служебные таблицы Iceberg: snapshot'ы, файлы, манифесты, история |

## Что это значит на практике

- Начинайте знакомство с Iceberg с локального стека: он дёшев и показывает, как слои связаны между собой.
- Проверяйте результат записи в хранилище: рядом с Parquet должны лежать JSON и Avro с метаданными.
- Не берите Nessie в памяти и отключённую аутентификацию в production: это только для обучения.
- Если контейнер не находит MinIO по имени, подставьте его IP-адрес в `STORAGE_URI`: так в коде книги названа переменная с адресом MinIO.
- Смотрите snapshot'ы после каждой загрузки. По ним легко найти момент, когда в данных появилась ошибка.
- Ожидайте, что синтаксис таблиц метаданных и time travel отличается в Dremio, Trino, Spark и DuckDB.
- Для дашбордов подключайте BI к SQL-движку, а не к файлам: для BI таблица Iceberg выглядит обычной.

## Практика с PyIceberg

В книге всё идёт через Docker, Spark и Dremio. Мы повторим главные шаги без Docker: PyIceberg заменяет Spark, SQLite держит каталог, обычная папка заменяет MinIO, а DuckDB читает таблицу вместо Dremio. Версии указаны в `scripts/iceberg-lakehouse-code/requirements.txt`.

> **Пояснение:** в таком окружении нет Nessie, поэтому каталог — `SqlCatalog` на SQLite. Идея та же: каталог помнит, где лежит текущий файл метаданных.

### Таблица, файлы и запрос

```python
# Глава 3: таблица Iceberg без Docker. PyIceberg + SQLite-каталог + локальная папка вместо MinIO
import collections, pathlib, tempfile
from datetime import date
from decimal import Decimal
import duckdb
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

tmp = tempfile.mkdtemp()  # каждый запуск начинается с чистой папки
catalog = SqlCatalog("lake", uri=f"sqlite:///{tmp}/catalog.db", warehouse=f"file://{tmp}/warehouse")
catalog.create_namespace("sales")

# «Postgres»: те же 5 строк, что в книге
rows = [
    ("Slim Fit Jeans", "Denim", "89.99", date(2024, 3, 1), "New York", "Spring Launch"),
    ("Leather Jacket", "Outerwear", "249.99", date(2024, 3, 1), "Los Angeles", "Spring Launch"),
    ("Graphic T-Shirt", "Tops", "39.99", date(2024, 3, 2), "Chicago", "March Madness"),
    ("Summer Dress", "Dresses", "129.99", date(2024, 3, 3), "New York", "March Madness"),
    ("Casual Sneakers", "Footwear", "99.99", date(2024, 3, 3), "Los Angeles", "Spring Launch"),
]
cols = ["product_name", "category", "sales_amount", "sales_date", "store_location", "campaign_name"]
data = {c: [r[i] if c != "sales_amount" else Decimal(r[i]) for r in rows] for i, c in enumerate(cols)}
schema = pa.schema([("product_name", pa.string()), ("category", pa.string()),
                    ("sales_amount", pa.decimal128(10, 2)), ("sales_date", pa.date32()),
                    ("store_location", pa.string()), ("campaign_name", pa.string())])
sales_df = pa.table(data, schema=schema)

table = catalog.create_table("sales.fashion_sales", schema=sales_df.schema)
table.append(sales_df)  # аналог writeTo(...).createOrReplace() в Spark

# что лежит в «хранилище»: Parquet, JSON и Avro
kinds = collections.Counter(p.suffix for p in pathlib.Path(tmp, "warehouse").rglob("*") if p.is_file())
print("файлы в warehouse:", dict(sorted(kinds.items())))

# читаем через DuckDB, как BI читает через Dremio
fashion_sales = table.scan().to_arrow()
duckdb.sql("""
    SELECT category, SUM(sales_amount) AS total
    FROM fashion_sales GROUP BY category ORDER BY total DESC
""").show()
```

```text
файлы в warehouse: {'.avro': 2, '.json': 2, '.parquet': 1}
┌───────────┬───────────────┐
│ category  │     total     │
│  varchar  │ decimal(38,2) │
├───────────┼───────────────┤
│ Outerwear │        249.99 │
│ Dresses   │        129.99 │
│ Footwear  │         99.99 │
│ Denim     │         89.99 │
│ Tops      │         39.99 │
└───────────┴───────────────┘
```

В «хранилище» лежит один файл Parquet, два файла метаданных JSON (создание таблицы и запись) и два Avro (манифест и список манифестов). Это та же картина, что в консоли MinIO.

### Snapshot, time travel, отсечение и schema evolution

```python
# Глава 3: snapshot, time travel и отсечение файлов по статистике
import tempfile
from datetime import date
from decimal import Decimal
import pyarrow as pa
from pyiceberg.catalog.sql import SqlCatalog

tmp = tempfile.mkdtemp()
catalog = SqlCatalog("lake", uri=f"sqlite:///{tmp}/catalog.db", warehouse=f"file://{tmp}/warehouse")
catalog.create_namespace("sales")
schema = pa.schema([("product_name", pa.string()), ("sales_amount", pa.decimal128(10, 2)),
                    ("sales_date", pa.date32())])

def batch(items):
    return pa.table({"product_name": [i[0] for i in items],
                     "sales_amount": [Decimal(i[1]) for i in items],
                     "sales_date": [i[2] for i in items]}, schema=schema)

table = catalog.create_table("sales.fashion_sales", schema=schema)
table.append(batch([("Leather Jacket", "249.99", date(2024, 3, 1)), ("Summer Dress", "129.99", date(2024, 3, 3))]))
first = table.current_snapshot().snapshot_id
table.append(batch([("Graphic T-Shirt", "39.99", date(2024, 3, 4)), ("Socks", "9.99", date(2024, 3, 4))]))

print("snapshot:", table.inspect.snapshots().num_rows)
print("сейчас строк:", len(table.scan().to_arrow()))
print("на первом snapshot:", len(table.scan(snapshot_id=first).to_arrow()))  # time travel

# метаданные файлов позволяют пропустить файл, не открывая его
all_files = list(table.scan().plan_files())
need = list(table.scan(row_filter="sales_amount > 200").plan_files())
print("файлов всего:", len(all_files), "| нужно для sales_amount > 200:", len(need))

# schema evolution: старые файлы не переписываются
from pyiceberg.types import DoubleType
with table.update_schema() as update:
    update.add_column("discount", DoubleType())
print("новые столбцы:", [f.name for f in table.schema().fields][-1:], "| discount у старых строк:",
      table.scan().to_arrow()["discount"].to_pylist()[0])
```

```text
snapshot: 2
сейчас строк: 4
на первом snapshot: 2
файлов всего: 2 | нужно для sales_amount > 200: 1
новые столбцы: ['discount'] | discount у старых строк: None
```

Две записи дали два snapshot'а, и чтение на первом из них вернуло две строки вместо четырёх. Для фильтра `sales_amount > 200` планировщик оставил один файл из двух: так работает отсечение. Столбец `discount` добавлен без перезаписи файлов, поэтому у старых строк в нём `None`. Подробнее о `schema evolution` будет в [главе 4](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/04-preparing-move/) и дальше.

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку.

### Шаг 1. Создаём таблицу продаж

```sql
CREATE TABLE fashion_sales AS
SELECT * FROM (VALUES
  ('Slim Fit Jeans',  'Denim',     89.99,  DATE '2024-03-01', 'New York',    'Spring Launch'),
  ('Leather Jacket',  'Outerwear', 249.99, DATE '2024-03-01', 'Los Angeles', 'Spring Launch'),
  ('Graphic T-Shirt', 'Tops',      39.99,  DATE '2024-03-02', 'Chicago',     'March Madness'),
  ('Summer Dress',    'Dresses',   129.99, DATE '2024-03-03', 'New York',    'March Madness'),
  ('Casual Sneakers', 'Footwear',  99.99,  DATE '2024-03-03', 'Los Angeles', 'Spring Launch')
) AS t(product_name, category, sales_amount, sales_date, store_location, campaign_name);
```

### Шаг 2. Проверяем

```sql
SELECT count(*) AS строк, round(sum(sales_amount), 2) AS всего FROM fashion_sales;
```

```text
┌───────┬───────────────┐
│ строк │     всего     │
│ int64 │ decimal(38,2) │
├───────┼───────────────┤
│     5 │        609.95 │
└───────┴───────────────┘
```

### Задания

1. Повторите линейный график `Sales by Day`: сумма продаж по дням.
2. Повторите круговую диаграмму `Sales by Category`: доля каждой категории в процентах.
3. У каждого из двух файлов таблицы есть минимум и максимум `sales_amount`. Файл A: 129,99 и 249,99. Файл B: 9,99 и 39,99. Выберите файлы, которые надо прочитать для `sales_amount > 200`.

<details><summary>Решение</summary>

```sql
SELECT sales_date, round(sum(sales_amount), 2) AS total
FROM fashion_sales GROUP BY sales_date ORDER BY sales_date;
```

```text
┌────────────┬───────────────┐
│ sales_date │     total     │
│    date    │ decimal(38,2) │
├────────────┼───────────────┤
│ 2024-03-01 │        339.98 │
│ 2024-03-02 │         39.99 │
│ 2024-03-03 │        229.98 │
└────────────┴───────────────┘
```

Это запрос линейного графика: Superset строит такой же `GROUP BY` через Dremio.

```sql
SELECT category,
       round(100 * sum(sales_amount) / sum(sum(sales_amount)) OVER (), 1) AS percent
FROM fashion_sales GROUP BY category ORDER BY percent DESC;
```

```text
┌───────────┬─────────┐
│ category  │ percent │
│  varchar  │ double  │
├───────────┼─────────┤
│ Outerwear │    41.0 │
│ Dresses   │    21.3 │
│ Footwear  │    16.4 │
│ Denim     │    14.8 │
│ Tops      │     6.6 │
└───────────┴─────────┘
```

Оконная функция делит сумму категории на общую сумму. Верхняя категория — `Outerwear`.

```sql
SELECT file, max_amount > 200 AS read_it
FROM (VALUES ('A', 129.99, 249.99), ('B', 9.99, 39.99)) AS f(file, min_amount, max_amount);
```

```text
┌─────────┬─────────┐
│  file   │ read_it │
│ varchar │ boolean │
├─────────┼─────────┤
│ A       │ true    │
│ B       │ false   │
└─────────┴─────────┘
```

Файл читаем, только если его максимум больше 200. У файла B максимум 39,99, поэтому его можно пропустить.

</details>

## Вопросы для самопроверки

1. Какую роль в стеке этой главы играют MinIO и Nessie и что произойдёт с таблицей, если каталог потерять?
2. Почему после записи Spark в хранилище лежат файлы трёх видов и за что отвечает каждый?
3. Чем пространство имён отличается от папки в хранилище?
4. Как статистика файлов помогает Dremio ускорить запрос и когда она не поможет?
5. Для чего нужен time travel и чем он полезен при поиске ошибки в данных?
6. Что изменится в стеке, если заменить Dremio на другой движок, а Superset оставить?

Предыдущая: [Apache Iceberg и lakehouse](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/02-iceberg-and-lakehouse/). Следующая: [Подготовка к переходу на Iceberg](/book-summaries/engineering/architecting-an-apache-iceberg-lakehouse/04-preparing-move/).
