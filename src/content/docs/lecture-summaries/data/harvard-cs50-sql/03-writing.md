---
title: "CS50 SQL, лекция 3: Запись данных: INSERT, UPDATE, DELETE"
head:
  - tag: title
    content: "INSERT, UPDATE, DELETE в SQL: лекция CS50 SQL | Инжиниринг Данных"
description: "Конспект лекции 3 курса CS50 SQL (Harvard) на русском: INSERT, импорт из CSV, DELETE, внешние ключи и каскад, UPDATE, триггеры, мягкое удаление."
sidebar:
  order: 3
  label: "3. Запись данных: INSERT, UPDATE, DELETE"
tags:
  - lectures
  - sql
---

**Главная мысль:** запись данных держится на трёх командах. `INSERT` добавляет строки (`row`) в таблицу (`table`), `UPDATE` меняет их, `DELETE` удаляет. Ограничения (`constraint`) следят за тем, чтобы в базу не попал мусор и чтобы не оборвались связи (`relationship`) между таблицами. Много данных вставляют не по одной строке, а одним запросом (`query`) или импортом из файла.

🎬 [Видео лекции](https://www.youtube.com/watch?v=BD08USRd2M8) (1 ч 43 мин) · [Слайды](https://cs50.harvard.edu/sql/notes/3/) · Лектор: Carter Zenke

## О чём лекция

На прошлой лекции мы создавали схему (`schema`) и разбирали нормализацию (`normalization`): [Проектирование схемы и нормализация](/lecture-summaries/data/harvard-cs50-sql/02-designing/). Теперь в таблицы нужно положить данные, исправить в них ошибки и убрать лишнее. Все примеры лекции взяты из базы Музея изящных искусств в Бостоне (MFA): картины, художники и их связи.

В лекции семь тем:

- вставка строк: `INSERT INTO`, автоматические `id`, защита ограничениями, вставка нескольких строк сразу;
- импорт из CSV и промежуточная таблица;
- удаление: `DELETE FROM ... WHERE`;
- внешние ключи (`foreign key`) при удалении: что делать, если на строку есть ссылки;
- обновление: `UPDATE`, правка опечаток через `trim` и `LIKE`;
- триггеры (`trigger`): код, который база запускает сама;
- мягкое удаление: строку не стирают, а помечают.

Лектор работает в SQLite, а мы повторяем те же шаги в DuckDB: он запускается одной командой и умеет читать CSV. Где команды различаются, это отмечено в тексте. Главные отличия собраны в таблице ниже.

| Что | В SQLite (на лекции) | В DuckDB (у нас) |
|---|---|---|
| Автоматический `id` | `INTEGER PRIMARY KEY` сам берёт максимум плюс один | нужна последовательность (`sequence`): `DEFAULT nextval('...')` |
| Импорт CSV | команда оболочки `.import` | SQL: `COPY ... FROM` и `read_csv(...)` |
| Пустая ячейка в CSV | текст, а не `NULL` | `NULL` |
| `LIKE` | не различает регистр | различает регистр; без учёта регистра работает `ILIKE` |
| `ON DELETE CASCADE` | есть | нет: ошибка разбора |
| Триггеры | есть | нет |

![Карта лекции: три команды записи, ограничения как защита и триггеры как реакция](/assets/harvard-cs50-sql/lec03-write-map.png)

Схема показывает путь записи. `INSERT`, `UPDATE` и `DELETE` меняют таблицу, а `SELECT` только читает. Ограничения проверяют каждую запись. Триггер (если он есть) срабатывает после записи и делает ещё одно действие.

## Музей и четыре действия

▶ [00:17](https://youtu.be/BD08USRd2M8?t=17)

С данными можно делать четыре вещи. Их называют `CRUD` (создать, прочитать, изменить, удалить). В SQL каждому действию соответствует своя команда.

| Действие | Команда SQL |
|---|---|
| Create, создать | `INSERT` |
| Read, прочитать | `SELECT` |
| Update, изменить | `UPDATE` |
| Delete, удалить | `DELETE` |

Читать, менять и удалять нечего, пока в таблице пусто. Поэтому лектор начинает со вставки. Таблица `collections` описывает предметы музея. Первичный ключ (`primary key`) — это столбец (`column`) `id`. Остальные столбцы: `title` (название), `accession_number` и `acquired` (дата поступления). Учётный номер (`accession number`) — это внутренний уникальный номер предмета в музее. Название и номер обязательны (`NOT NULL`), а номер ещё и уникален (`UNIQUE`).

У лектора столбец `id` объявлен как `INTEGER PRIMARY KEY`, и SQLite нумерует строки сам. В DuckDB нумерацию берёт на себя последовательность (`sequence`): объект базы, который при каждом вызове `nextval` отдаёт следующее число. Подробнее о ней — в следующем разделе.

```sql
CREATE SEQUENCE collections_seq;

CREATE TABLE collections (
    id INTEGER PRIMARY KEY DEFAULT nextval('collections_seq'),
    title TEXT NOT NULL,
    accession_number TEXT NOT NULL UNIQUE,
    acquired DATE
);
```

## Вставка строк: INSERT

▶ [06:13](https://youtu.be/BD08USRd2M8?t=373)

`INSERT INTO` добавляет в таблицу строку. Команде нужны три вещи: имя таблицы, список столбцов и список значений. Первое значение идёт в первый столбец, второе — во второй, и так далее.

```sql
-- не запускается: шаблон команды
INSERT INTO таблица (столбец0, столбец1, ...)
VALUES (значение0, значение1, ...);
```

Вот первая картина музея.

```sql
INSERT INTO collections (title, accession_number, acquired)
VALUES ('Profusion of flowers', '56.257', '1956-04-12');

SELECT * FROM collections;
```

```text
┌───────┬──────────────────────┬──────────────────┬────────────┐
│  id   │        title         │ accession_number │  acquired  │
│ int32 │       varchar        │     varchar      │    date    │
├───────┼──────────────────────┼──────────────────┼────────────┤
│     1 │ Profusion of flowers │ 56.257           │ 1956-04-12 │
└───────┴──────────────────────┴──────────────────┴────────────┘
```

Если запрос удался, база молчит. Строку мы увидели только потому, что следом выполнили `SELECT`.

### Первичный ключ: пусть его выдаёт база

Лектор сначала вписывал `id` руками: 1, потом 2. Затем он спрашивает зал, что здесь может пойти не так. Ответ: можно случайно записать номер, который уже занят. Лучше не указывать `id` вообще и поручить это базе. В примере выше мы так и сделали: в списке столбцов нет `id`, но в таблице он есть.

В SQLite этим занимается ограничение `PRIMARY KEY` на столбце `INTEGER`. База смотрит на самый большой номер в таблице и прибавляет единицу. В DuckDB такого нет, поэтому мы создали последовательность `collections_seq` и сделали `nextval('collections_seq')` значением по умолчанию.

Если смешать оба способа, будет ошибка. Допустим, мы вставили строку с `id = 1` руками, а потом вставляем строку без `id`. Последовательность тоже выдаст 1. Ниже весь сценарий с ошибками. Скрипт ловит исключение и печатает первую строку сообщения, поэтому ошибки можно прочитать.

```python
# Ограничения защищают таблицу: смотрим на ошибки, которые показал лектор.
import duckdb

con = duckdb.connect()  # база в памяти
con.execute("CREATE SEQUENCE collections_seq")
con.execute("""
    CREATE TABLE collections (
        id INTEGER PRIMARY KEY DEFAULT nextval('collections_seq'),
        title TEXT NOT NULL,
        accession_number TEXT NOT NULL UNIQUE,
        acquired DATE
    )
""")
con.execute("INSERT INTO collections (title, accession_number) VALUES ('Spring outing', '14.76')")


def try_sql(label, sql):
    """Выполняем запрос и печатаем первую строку ошибки, если она есть."""
    try:
        con.execute(sql)
        print(f"{label}: ok")
    except duckdb.Error as e:
        print(f"{label}: {type(e).__name__}: {str(e).splitlines()[0]}")


# 1. Тот же accession_number второй раз
try_sql("UNIQUE", "INSERT INTO collections (title, accession_number) VALUES ('Spring outing', '14.76')")
# 2. Название картины без значения
try_sql("NOT NULL", "INSERT INTO collections (title, accession_number) VALUES (NULL, '00.001')")
# 3. Вставка нескольких строк: вторая строка нарушает UNIQUE
try_sql("многострочный INSERT", """
    INSERT INTO collections (title, accession_number)
    VALUES ('Tile Lunette', '06.2437'), ('Copy', '14.76')
""")
print("строк в таблице:", con.execute("SELECT count(*) FROM collections").fetchone()[0])

# 4. Свой id сталкивается с последовательностью: она тоже выдаст 1
con.execute("CREATE SEQUENCE items_seq")
con.execute("CREATE TABLE items (id INTEGER PRIMARY KEY DEFAULT nextval('items_seq'), title TEXT)")
con.execute("INSERT INTO items (id, title) VALUES (1, 'Свой id')")
try_sql("свой id", "INSERT INTO items (title) VALUES ('Следующая строка')")
```

```text
UNIQUE: ConstraintException: Constraint Error: Duplicate key "accession_number: 14.76" violates unique constraint.
NOT NULL: ConstraintException: Constraint Error: NOT NULL constraint failed: collections.title
многострочный INSERT: ConstraintException: Constraint Error: Duplicate key "accession_number: 14.76" violates unique constraint.
строк в таблице: 1
свой id: ConstraintException: Constraint Error: Duplicate key "id: 1" violates primary key constraint.
```

Последняя строка вывода показывает именно эту ошибку: `Duplicate key "id: 1" violates primary key constraint`.

**Вопрос из зала:** что будет с номерами, если удалить строку, а потом вставить новую? Ответ лектора: по умолчанию SQLite берёт самый большой номер в таблице и прибавляет единицу. Поэтому номер из середины, например 3 при наличии 4, повторно не выдаётся. Если удалить строку с самым большим номером, этот номер может выдаться снова. С `AUTOINCREMENT` (автоматическая нумерация) номер не используется дважды никогда. Последовательность DuckDB всегда работает как `AUTOINCREMENT`: она никогда не возвращается назад.

### Ограничения как защита

Ограничения (`constraint`) — это правила, которые база проверяет при каждой записи. Лектор нарочно нарушает два из них.

- `UNIQUE`: вставить ещё раз «Spring outing» с тем же учётным номером нельзя. Запрос падает, а таблица остаётся прежней.
- `NOT NULL`: вставить картину без названия тоже нельзя. `NULL` (значения нет) — это не ноль и не пустая строка, а отсутствие значения.

В выводе скрипта выше это строки `UNIQUE` и `NOT NULL`. Ограничения не пускают в таблицу ошибочные значения: и наши собственные, и значения других пользователей.

### Несколько строк за один запрос

Писать 100 запросов `INSERT` ради 100 картин никто не хочет. После слова `VALUES` можно перечислить сколько угодно наборов значений через запятую.

```text
INSERT INTO таблица (столбец0, ...)
VALUES
    (значение0, ...),
    (значение1, ...);
```

Это не только удобно, но и быстрее: одна команда на 100 строк работает быстрее, чем 100 команд по одной строке. Каждая отдельная команда требует лишней работы: разбор запроса, проверки, запись.

Лектор вставляет сразу две картины. У «Imaginative landscape» дата поступления неизвестна, и вместо даты стоит `NULL`. Мы вставим сразу четыре.

```sql
INSERT INTO collections (title, accession_number, acquired)
VALUES
    ('Farmers working at dawn', '11.6152', '1911-08-03'),
    ('Spring outing', '14.76', '1914-01-08'),
    ('Imaginative landscape', '56.496', NULL),
    ('Peonies and butterfly', '06.1899', '1906-01-01');

SELECT * FROM collections ORDER BY id;
```

```text
┌───────┬─────────────────────────┬──────────────────┬────────────┐
│  id   │          title          │ accession_number │  acquired  │
│ int32 │         varchar         │     varchar      │    date    │
├───────┼─────────────────────────┼──────────────────┼────────────┤
│     1 │ Profusion of flowers    │ 56.257           │ 1956-04-12 │
│     2 │ Farmers working at dawn │ 11.6152          │ 1911-08-03 │
│     3 │ Spring outing           │ 14.76            │ 1914-01-08 │
│     4 │ Imaginative landscape   │ 56.496           │ NULL       │
│     5 │ Peonies and butterfly   │ 06.1899          │ 1906-01-01 │
└───────┴─────────────────────────┴──────────────────┴────────────┘
```

**Вопрос из зала:** что будет, если одна из вставляемых строк нарушит ограничение? Ответ лектора: не вставится ни одна. Запрос выполняется внутри транзакции (`transaction`): это группа операций, которая выполняется целиком или никак. Подробно о ней будет в одной из следующих лекций. Скрипт выше показывает то же самое: вторая строка с уже занятым учётным номером провалилась, и в таблице осталась одна строка вместо трёх.

Ещё один вопрос: как исправить опечатку в названии, уже попавшем в таблицу? `INSERT` для этого не годится, нужен `UPDATE`. Он описан ниже.

## Импорт из CSV

▶ [21:00](https://youtu.be/BD08USRd2M8?t=1260)

Часто данные уже лежат в файле. Самый частый формат — `CSV` (значения, разделённые запятыми). Первая строка файла обычно содержит имена столбцов, а дальше идёт по одной строке таблицы. Значения разделены запятыми, и порядок значений совпадает с порядком столбцов.

В SQLite для этого есть команда `.import`. Это команда оболочки `sqlite3`, а не SQL. Поэтому в ней не нужны кавычки и точка с запятой.

```text
$ sqlite3 mfa.db
sqlite> .import --csv --skip 1 mfa.csv collections
```

Флаг `--csv` говорит, что значения разделены запятыми. Флаг `--skip 1` пропускает первую строку: в ней имена столбцов, а не данные.

В DuckDB импорт — обычный SQL: функция `read_csv` читает файл как таблицу, а `COPY ... FROM` загружает файл в таблицу. Заголовок и типы столбцов DuckDB определяет сам.

### Если в файле нет столбца id

Чаще всего в CSV нет первичных ключей, и это даже лучше: номера из файла могут совпасть с теми, что уже есть в таблице. Мы хотим, чтобы `id` выдавала база. Тогда в файле три столбца, а в таблице четыре, и прямой импорт не сработает.

Лектор решает это по шагам:

1. Импортирует файл в новую временную таблицу. Если таблицы нет, SQLite создаёт её сам и берёт имена столбцов из заголовка.
2. Копирует строки из временной таблицы в настоящую с помощью `INSERT INTO ... SELECT ...`. Это та же вставка, но значения не перечислены вручную, а берутся из результата запроса. Нужно только, чтобы столбцы в списке и в `SELECT` совпадали по порядку.
3. Удаляет временную таблицу командой `DROP TABLE`.

Такую таблицу называют промежуточной (`staging table`). Приём годится не только для CSV: так загружают данные из любого источника, когда структура источника не совпадает с целевой таблицей.

> **Пояснение:** это тот же шаблон, что слой `staging` в ELT-конвейере. Сырые данные лежат отдельно, а в основную таблицу попадают после `SELECT`, где их можно очистить, переименовать и привести к нужным типам.

![Импорт через промежуточную таблицу: файл, staging, настоящая таблица](/assets/harvard-cs50-sql/lec03-csv-staging.png)

Файл читается в `staging`, оттуда строки копируются в `collections`, а `staging` удаляется. `id` для новых строк выдаёт последовательность.

Повторим это в DuckDB. Сначала создадим файл с двумя новыми поступлениями (в музей пришли «Tile Lunette» и «Statuette of a shrew»). Так нам не нужен готовый файл на диске.

```sql
COPY (
    SELECT * FROM (VALUES
        ('Tile Lunette', '06.2437', '1906-11-08'),
        ('Statuette of a shrew', '01.105', '1901-02-11')
    ) AS t(title, accession_number, acquired)
) TO 'new_items.csv' (HEADER);
```

Посмотрим, что DuckDB делает с файлом по умолчанию.

```sql
SELECT * FROM read_csv('new_items.csv');
```

```text
┌──────────────────────┬──────────────────┬────────────┐
│        title         │ accession_number │  acquired  │
│       varchar        │     varchar      │    date    │
├──────────────────────┼──────────────────┼────────────┤
│ Tile Lunette         │ 06.2437          │ 1906-11-08 │
│ Statuette of a shrew │ 01.105           │ 1901-02-11 │
└──────────────────────┴──────────────────┴────────────┘
```

Здесь ловушка. В файле было `06.2437` и `01.105`, а DuckDB решил, что это числа, и отрезал ноль в начале. В SQLite такой беды нет: импорт кладёт всё в текст. Учётный номер — это идентификатор, а не число, поэтому тип нужно задать явно.

```sql
CREATE TABLE staging AS
SELECT * FROM read_csv('new_items.csv', types = {'accession_number': 'VARCHAR'});

DESCRIBE staging;
```

```text
┌──────────────────┬─────────────┬─────────┬─────────┬─────────┬─────────┐
│   column_name    │ column_type │  null   │   key   │ default │  extra  │
│     varchar      │   varchar   │ varchar │ varchar │ varchar │ varchar │
├──────────────────┼─────────────┼─────────┼─────────┼─────────┼─────────┤
│ title            │ VARCHAR     │ YES     │ NULL    │ NULL    │ NULL    │
│ accession_number │ VARCHAR     │ YES     │ NULL    │ NULL    │ NULL    │
│ acquired         │ DATE        │ YES     │ NULL    │ NULL    │ NULL    │
└──────────────────┴─────────────┴─────────┴─────────┴─────────┴─────────┘
```

Теперь копируем строки в основную таблицу. Столбец `id` мы не трогаем.

```sql
INSERT INTO collections (title, accession_number, acquired)
SELECT title, accession_number, acquired FROM staging;

DROP TABLE staging;

SELECT * FROM collections ORDER BY id;
```

```text
┌───────┬─────────────────────────┬──────────────────┬────────────┐
│  id   │          title          │ accession_number │  acquired  │
│ int32 │         varchar         │     varchar      │    date    │
├───────┼─────────────────────────┼──────────────────┼────────────┤
│     1 │ Profusion of flowers    │ 56.257           │ 1956-04-12 │
│     2 │ Farmers working at dawn │ 11.6152          │ 1911-08-03 │
│     3 │ Spring outing           │ 14.76            │ 1914-01-08 │
│     4 │ Imaginative landscape   │ 56.496           │ NULL       │
│     5 │ Peonies and butterfly   │ 06.1899          │ 1906-01-01 │
│     6 │ Tile Lunette            │ 06.2437          │ 1906-11-08 │
│     7 │ Statuette of a shrew    │ 01.105           │ 1901-02-11 │
└───────┴─────────────────────────┴──────────────────┴────────────┘
```

Новые строки получили номера 6 и 7: нумерация продолжилась.

**Пустая ячейка.** Лектор заметил, что у «Imaginative landscape» после импорта в дате стоит пустое место, а не слово `NULL`. Дело в том, что SQLite кладёт в таблицу всё как текст, и пустая ячейка превращается в пустую строку. Чтобы получить настоящий `NULL`, нужно сделать `UPDATE`. DuckDB превращает пустую ячейку в `NULL` сам. Но проверить это нужно в любом случае: пустая строка и отсутствие значения — разные вещи, и `COUNT` и `IS NULL` дают для них разные ответы.

**Порядок столбцов.** Слушатель спрашивает, можно ли при вставке указать, на какое место поставить столбец. Лектор отвечает: в команде вставки можно перечислить столбцы в любом порядке, и значения в `VALUES` пойдут в том же порядке. Порядок столбцов в самой таблице определяется только в `CREATE TABLE`.

## Удаление строк: DELETE

▶ [37:06](https://youtu.be/BD08USRd2M8?t=2226)

Музей может продать картину или потерять её. Тогда строку нужно удалить.

```text
DELETE FROM таблица WHERE условие;
```

**`WHERE` здесь очень важен.** Команда `DELETE FROM collections;` без условия удалит все строки таблицы. С условием `WHERE` удаляются только строки, для которых оно истинно.

Удалим «Spring outing».

```sql
DELETE FROM collections WHERE title = 'Spring outing';
```

Строка с `id = 3` исчезла, и этот номер больше не используется. Новая строка получит следующий за самым большим номер, то есть 8, а не 3. Этот факт мы проверим ниже.

Условие может быть любым. Например, удалим картину с неизвестной датой поступления. Для `NULL` нужен `IS NULL`: сравнение `= NULL` никогда не бывает истинным.

```sql
DELETE FROM collections WHERE acquired IS NULL;
```

### Удаляем сразу несколько строк

Условие может подходить и нескольким строкам. Лектор спрашивает зал: музей переехал в 1909 году, и всё, что поступило раньше, осталось в старом здании. Как выбрать эти три строки? Предлагают два варианта: `id >= 5` и сравнение по дате.

Лектор выбирает дату, и это верное решение. Условие должно описывать то, что нас действительно интересует. Если бы номера шли вперемешку (например, картина 1956 года получила бы `id = 6`), условие по `id` задело бы не те строки. Даты в формате `ГГГГ-ММ-ДД` сравниваются обычными операторами `<` и `>`.

```sql
DELETE FROM collections WHERE acquired < DATE '1909-01-01';

SELECT * FROM collections ORDER BY id;
```

```text
┌───────┬─────────────────────────┬──────────────────┬────────────┐
│  id   │          title          │ accession_number │  acquired  │
│ int32 │         varchar         │     varchar      │    date    │
├───────┼─────────────────────────┼──────────────────┼────────────┤
│     1 │ Profusion of flowers    │ 56.257           │ 1956-04-12 │
│     2 │ Farmers working at dawn │ 11.6152          │ 1911-08-03 │
└───────┴─────────────────────────┴──────────────────┴────────────┘
```

Осталось две картины, которые поступили после 1909 года. Теперь проверим, что новая строка получит номер 8, как мы обещали выше. `RETURNING` возвращает значения только что вставленной строки. Это расширение SQL: оно есть в DuckDB, SQLite и PostgreSQL.

```sql
INSERT INTO collections (title, accession_number)
VALUES ('Test item', '00.000')
RETURNING id;

DELETE FROM collections WHERE accession_number = '00.000';
```

```text
┌───────┐
│  id   │
│ int32 │
├───────┤
│     8 │
└───────┘
```

Номера с 3 по 7 пропущены, но новая строка получила 8. Последовательность не возвращается назад. Пропуски в номерах — это нормально: `id` нужен для связей, а не для подсчёта строк.

## Внешние ключи и удаление

▶ [45:41](https://youtu.be/BD08USRd2M8?t=2741)

Удалять можно не всегда. Если на строку ссылаются другие таблицы, удаление ломает связи.

Музей добавляет художников. Один художник создал много картин, а у одной картины бывает несколько авторов, поэтому нужна связь «многие ко многим» (`many-to-many`) и связующая таблица (`junction table`) `created`. В ней два столбца: `artist_id` и `collection_id`. Каждый из них — внешний ключ (`foreign key`): ссылка на первичный ключ другой таблицы.

```sql
INSERT INTO collections (title, accession_number, acquired)
VALUES
    ('Imaginative landscape', '56.496', NULL),
    ('Spring outing', '14.76', '1914-01-08');
```

Мы вернули в таблицу две картины, чтобы было на что ссылаться. Теперь создаём таблицы и связи.

```sql
CREATE TABLE artists (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE created (
    artist_id INTEGER REFERENCES artists (id),
    collection_id INTEGER REFERENCES collections (id),
    PRIMARY KEY (artist_id, collection_id)
);
```

Вставим данные. Номера картин мы не знаем наперёд, поэтому берём их через соединение таблиц (`JOIN`) по названию, а не вписываем руками.

```sql
INSERT INTO artists VALUES
    (1, 'Li Yin'), (2, 'Qian Weicheng'), (3, 'Unidentified artist'), (4, 'Zhou Chen');

INSERT INTO created
SELECT a.id, c.id
FROM (VALUES
        ('Li Yin', 'Imaginative landscape'),
        ('Qian Weicheng', 'Profusion of flowers'),
        ('Unidentified artist', 'Farmers working at dawn'),
        ('Zhou Chen', 'Spring outing')
     ) AS v (artist, title)
JOIN artists AS a ON a.name = v.artist
JOIN collections AS c ON c.title = v.title;

SELECT a.name, c.title
FROM created AS cr
JOIN artists AS a ON a.id = cr.artist_id
JOIN collections AS c ON c.id = cr.collection_id
ORDER BY a.id;
```

```text
┌─────────────────────┬─────────────────────────┐
│        name         │          title          │
│       varchar       │         varchar         │
├─────────────────────┼─────────────────────────┤
│ Li Yin              │ Imaginative landscape   │
│ Qian Weicheng       │ Profusion of flowers    │
│ Unidentified artist │ Farmers working at dawn │
│ Zhou Chen           │ Spring outing           │
└─────────────────────┴─────────────────────────┘
```

Что будет, если удалить художника, на которого указывают строки в `created`? Без защиты в `created` остался бы `artist_id`, которому нет пары. Ссылка повисла бы в пустоте, и мы не смогли бы сказать, кто нарисовал картину. Эту беду предотвращает ограничение внешнего ключа (`foreign key constraint`): база отказывается удалять строку, на которую кто-то ссылается.

Скрипт ниже показывает этот отказ. Он же показывает, что нельзя вставить ссылку на несуществующего художника, и что `ON DELETE CASCADE` в DuckDB не принимается.

```python
# Внешний ключ не даёт удалить родителя, на которого есть ссылки.
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE artists (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
con.execute("CREATE TABLE works (id INTEGER PRIMARY KEY, title TEXT NOT NULL)")
con.execute("""
    CREATE TABLE created (
        artist_id INTEGER REFERENCES artists (id),
        work_id INTEGER REFERENCES works (id)
    )
""")
con.execute("INSERT INTO artists VALUES (1, 'Li Yin'), (3, 'Unidentified artist')")
con.execute("INSERT INTO works VALUES (1, 'Farmers working at dawn')")
con.execute("INSERT INTO created VALUES (3, 1)")


def try_sql(label, sql):
    try:
        con.execute(sql)
        print(f"{label}: ok")
    except duckdb.Error as e:
        print(f"{label}: {type(e).__name__}: {str(e).splitlines()[0]}")


# 1. Ссылка на художника, которого нет
try_sql("вставка со ссылкой в пустоту", "INSERT INTO created VALUES (99, 1)")
# 2. Удаляем художника, на которого ссылается created
try_sql("удаление родителя", "DELETE FROM artists WHERE id = 3")
# 3. Каскад в DuckDB не поддержан
try_sql("ON DELETE CASCADE", """
    CREATE TABLE created2 (
        artist_id INTEGER REFERENCES artists (id) ON DELETE CASCADE
    )
""")
```

```text
вставка со ссылкой в пустоту: ConstraintException: Constraint Error: Violates foreign key constraint because key "id: 99" does not exist in the referenced table
удаление родителя: ConstraintException: Constraint Error: Violates foreign key constraint because key "artist_id: 3" is still referenced by a foreign key in a different table. If this is an unexpected constraint violation, please refer to our foreign key limitations in the documentation
ON DELETE CASCADE: ParserException: Parser Error: FOREIGN KEY constraints cannot use CASCADE, SET NULL or SET DEFAULT
```

### Первый путь: удалить в два шага

Зал подсказывает решение: сначала удалить связь, потом самого художника. Лектор показывает это и по пути улучшает запрос. Вместо `artist_id = 4` можно использовать подзапрос (`subquery`): это запрос в скобках внутри другого запроса. Он сам найдёт номер по имени. Ошибка, которую сделал лектор вживую: он написал `DELETE FROM artists`, а нужно `DELETE FROM created`. Удалять надо ссылающуюся таблицу, а не ту, на которую ссылаются.

```sql
DELETE FROM created
WHERE artist_id = (SELECT id FROM artists WHERE name = 'Zhou Chen');

DELETE FROM artists WHERE name = 'Zhou Chen';

SELECT * FROM artists ORDER BY id;
```

```text
┌───────┬─────────────────────┐
│  id   │        name         │
│ int32 │       varchar       │
├───────┼─────────────────────┤
│     1 │ Li Yin              │
│     2 │ Qian Weicheng       │
│     3 │ Unidentified artist │
└───────┴─────────────────────┘
```

![Удаление художника со ссылками: два шага, сначала created, потом artists; ON DELETE CASCADE в DuckDB нет](/assets/harvard-cs50-sql/lec03-fk-delete.png)

### Второй путь: действие `ON DELETE`

Можно описать поведение заранее, прямо в определении внешнего ключа. После `REFERENCES` пишут `ON DELETE` и одно из действий.

| Действие | Что делает база при удалении родительской строки |
|---|---|
| `RESTRICT` | запрещает удаление |
| `NO ACTION` | ничего не делает: удалить можно, ссылка остаётся висеть |
| `SET NULL` | записывает `NULL` в ссылающийся столбец |
| `SET DEFAULT` | записывает значение по умолчанию |
| `CASCADE` | удаляет и ссылающиеся строки: два шага превращаются в один |

Самое мощное действие — `ON DELETE CASCADE` (каскадное удаление). Удалили художника, и вместе с ним исчезли его строки в `created`.

```sql
-- не запускается: DuckDB не поддерживает ON DELETE CASCADE (это синтаксис SQLite и PostgreSQL)
CREATE TABLE created (
    artist_id INTEGER,
    collection_id INTEGER,
    FOREIGN KEY (artist_id) REFERENCES artists (id) ON DELETE CASCADE,
    FOREIGN KEY (collection_id) REFERENCES collections (id) ON DELETE CASCADE
);
```

Каскад удобен, но опасен. Одна команда может молча стереть десятки связанных строк. Поэтому по умолчанию безопаснее запрет, а каскад включают осознанно. В DuckDB каскада нет, так что два шага из предыдущего раздела — это единственный способ.

## Обновление строк: UPDATE

▶ [1:02:04](https://youtu.be/BD08USRd2M8?t=3724)

Иногда строку не нужно удалять, нужно исправить. Это делает `UPDATE`.

```sql
-- не запускается: шаблон команды
UPDATE таблица
SET столбец0 = значение0, столбец1 = значение1
WHERE условие;
```

Как и в `DELETE`, условие `WHERE` обязательно по смыслу: без него изменятся все строки таблицы. Исключение — когда мы и хотим изменить все строки.

### Меняем связь

В музее выяснили, что «Farmers working at dawn» написал не неизвестный художник, а Li Yin. Нужно переписать связь в `created`: поставить `artist_id` Li Yin вместо неизвестного. Саму строку художника удалять не нужно: пусть в таблице живёт автор без работ.

Запрос использует два подзапроса. Один находит `id` Li Yin, другой находит `id` картины.

```sql
UPDATE created
SET artist_id = (SELECT id FROM artists WHERE name = 'Li Yin')
WHERE collection_id = (
    SELECT id FROM collections WHERE title = 'Farmers working at dawn'
);

SELECT a.name, c.title
FROM created AS cr
JOIN artists AS a ON a.id = cr.artist_id
JOIN collections AS c ON c.id = cr.collection_id
ORDER BY c.title;
```

```text
┌───────────────┬─────────────────────────┐
│     name      │          title          │
│    varchar    │         varchar         │
├───────────────┼─────────────────────────┤
│ Li Yin        │ Farmers working at dawn │
│ Li Yin        │ Imaginative landscape   │
│ Qian Weicheng │ Profusion of flowers    │
└───────────────┴─────────────────────────┘
```

Теперь у Li Yin две картины. Сначала мы описали, **что** поменять (`SET`), а затем **где** (`WHERE`).

### Чистим голоса: trim и LIKE

Второй пример на `UPDATE` — очистка грязных данных. Музей собирает голоса посетителей за любимую картину и получает CSV, где в каждой строке введено название от руки. Нужно подсчитать голоса с помощью `GROUP BY` и `COUNT`. Вот данные: 20 голосов.

```sql
CREATE TABLE votes (title TEXT);

INSERT INTO votes VALUES
    ('Farmers working at dawn'), ('Farmers working at dawn'), ('Farmers Working at Dawn'),
    ('Famers working at dawn'), ('Farmers working'), ('Farmesr working at dawn'),
    ('Imaginative landscape'), (' Imaginative landscape'), ('imaginative landscape'),
    ('Imagintive landscape'), ('IMAGINATIVE LANDSCAPE'),
    ('Spring outing'), (' Spring outing'), ('spring outing'),
    ('Spring Outing'), ('Sprng outing'),
    ('Profusion of flowers'), (' Profusion of flowers'), ('PROFUSION OF FLOWERS'),
    ('Profusion');
```

Сгруппируем.

```sql
SELECT title, count(*) AS votes
FROM votes
GROUP BY title
ORDER BY title;
```

```text
┌─────────────────────────┬───────┐
│          title          │ votes │
│         varchar         │ int64 │
├─────────────────────────┼───────┤
│  Imaginative landscape  │     1 │
│  Profusion of flowers   │     1 │
│  Spring outing          │     1 │
│ Famers working at dawn  │     1 │
│ Farmers Working at Dawn │     1 │
│ Farmers working         │     1 │
│ Farmers working at dawn │     2 │
│ Farmesr working at dawn │     1 │
│ IMAGINATIVE LANDSCAPE   │     1 │
│ Imaginative landscape   │     1 │
│ Imagintive landscape    │     1 │
│ PROFUSION OF FLOWERS    │     1 │
│ Profusion               │     1 │
│ Profusion of flowers    │     1 │
│ Spring Outing           │     1 │
│ Spring outing           │     1 │
│ Sprng outing            │     1 │
│ imaginative landscape   │     1 │
│ spring outing           │     1 │
├─────────────────────────┴───────┤
│ 19 rows               2 columns │
└─────────────────────────────────┘
```

Групп должно быть четыре, а их 19. `GROUP BY` считает два текста одним, только если они совпадают буква в букву. Здесь три вида ошибок:

- лишние пробелы в начале;
- разный регистр: `Spring outing`, `Spring Outing`, `spring outing`;
- опечатки: `Famers`, `Sprng`, `Imagintive`.

**Пробелы.** Функция `trim` (скалярная функция, она берёт строку и возвращает изменённую строку) убирает пробелы по краям. Условие `WHERE` не нужно: чистим все строки.

```sql
UPDATE votes SET title = trim(title);

SELECT count(DISTINCT title) AS groups FROM votes;
```

```text
┌────────┐
│ groups │
│ int64  │
├────────┤
│     16 │
└────────┘
```

Групп стало меньше, но их всё ещё 16.

**Регистр и опечатки.** Лектор сначала приводит всё к верхнему регистру функцией `upper` (есть и `lower`). Потом исправляет опечатки по одной: `UPDATE ... WHERE title = 'FAMERS WORKING AT DAWN'`. Это долго. Быстрее использовать оператор `LIKE` с шаблоном. Знак `%` в шаблоне заменяет любое количество любых символов. `'fa%'` подходит ко всему, что начинается с «fa».

В SQLite `LIKE` не различает регистр, поэтому отдельный `upper` почти не нужен. В DuckDB `LIKE` его различает, а оператор без учёта регистра называется `ILIKE`. Мы используем его.

```sql
UPDATE votes SET title = 'Farmers working at dawn' WHERE title ILIKE 'fa%';
UPDATE votes SET title = 'Imaginative landscape' WHERE title ILIKE 'imagin%';
UPDATE votes SET title = 'Spring outing' WHERE title ILIKE 'spr%';
UPDATE votes SET title = 'Profusion of flowers' WHERE title ILIKE 'profusion%';
```

```sql
SELECT title, count(*) AS votes
FROM votes
GROUP BY title
ORDER BY votes DESC, title;
```

```text
┌─────────────────────────┬───────┐
│          title          │ votes │
│         varchar         │ int64 │
├─────────────────────────┼───────┤
│ Farmers working at dawn │     6 │
│ Imaginative landscape   │     5 │
│ Spring outing           │     5 │
│ Profusion of flowers    │     4 │
└─────────────────────────┴───────┘
```

Результат лектора такой же: Farmers working at dawn набрала 6 голосов, Imaginative landscape 5.

**Предупреждение лектора:** шаблон `'fa%'` годится только потому, что на «fa» начинается лишь одна картина. В большой таблице он зацепит много лишнего. Поэтому выбирайте шаблон длиннее, например `'imagin%'`. Лектор замечает ещё одну тонкость: `'profusion %'` с пробелом не поймал бы голос `Profusion`, где нет ничего после слова.

**Вопрос из зала:** вместо правки названий можно добавить новый столбец с категорией и заполнить его по шаблонам. Лектор согласен: так исходные данные остаются нетронутыми, а подсчёт идёт по категории. Для простого учёта регистра хватит и такого запроса, который ничего не меняет: `GROUP BY lower(title)`.

## Триггеры

▶ [1:24:44](https://youtu.be/BD08USRd2M8?t=5084)

Триггер (`trigger`) — это код, который база запускает сама в ответ на `INSERT`, `UPDATE` или `DELETE`. Правило пишут один раз, и дальше оно срабатывает при каждой записи.

Зачем это нужно, видно из примера музея. Мы хотим вести журнал сделок. Лектор называет его `transactions`, а мы назовём `deals`, чтобы не путать с транзакцией базы. Когда картина продана, в него попадает строка «sold», когда куплена — «bought». Руками вставлять строки в журнал после каждой продажи легко забыть. Триггер делает это сам.

Общая форма такая:

```text
CREATE TRIGGER имя
BEFORE | AFTER  INSERT | UPDATE | DELETE  ON таблица
FOR EACH ROW
BEGIN
    команды;
END;
```

- `BEFORE` или `AFTER` решает, запускать код до записи или после неё.
- `FOR EACH ROW` значит, что код выполняется для каждой затронутой строки. Удалили две строки, получили два запуска.
- Между `BEGIN` и `END` может быть несколько команд, каждая оканчивается точкой с запятой.
- Внутри триггера доступны две служебные строки: `old` (строка до изменения, есть при `DELETE` и `UPDATE`) и `new` (строка после, есть при `INSERT` и `UPDATE`).

Лектор создаёт два триггера. Первый записывает продажу, второй записывает покупку.

```sql
-- не запускается: DuckDB не поддерживает триггеры (это синтаксис SQLite)
CREATE TABLE deals (
    id INTEGER PRIMARY KEY,
    title TEXT,
    action TEXT
);

CREATE TRIGGER sell
BEFORE DELETE ON collections
FOR EACH ROW
BEGIN
    INSERT INTO deals (title, action)
    VALUES (old.title, 'sold');
END;

CREATE TRIGGER buy
AFTER INSERT ON collections
FOR EACH ROW
BEGIN
    INSERT INTO deals (title, action)
    VALUES (new.title, 'bought');
END;
```

После этого `DELETE FROM collections WHERE title = 'Profusion of flowers'` сам добавляет в журнал строку «sold». Обратный `INSERT` той же картины добавляет «bought». Лектор не писал `INSERT INTO deals` руками ни разу.

Триггеры дают много возможностей, но у них есть цена. Логика прячется внутри базы: тот, кто читает код приложения, её не видит. Массовое удаление запускает триггер для каждой строки. Поэтому триггеры лучше держать короткими и понятными.

### Как это сделать в DuckDB

В DuckDB триггеров нет. Вместо триггера обе команды пишут вместе в одной транзакции: они либо обе проходят, либо обе откатываются (`rollback`). Только писать обе команды придётся самому, в каждом месте кода.

```sql
CREATE SEQUENCE deals_seq;

CREATE TABLE deals (
    id INTEGER PRIMARY KEY DEFAULT nextval('deals_seq'),
    title TEXT NOT NULL,
    action TEXT NOT NULL
);
```

```sql
BEGIN;

INSERT INTO deals (title, action)
SELECT title, 'sold' FROM collections WHERE title = 'Spring outing';

DELETE FROM collections WHERE title = 'Spring outing';

COMMIT;

SELECT * FROM deals;
```

```text
┌───────┬───────────────┬─────────┐
│  id   │     title     │ action  │
│ int32 │    varchar    │ varchar │
├───────┼───────────────┼─────────┤
│     1 │ Spring outing │ sold    │
└───────┴───────────────┴─────────┘
```

Если забыть вторую команду, журнал будет неполным. Это главный минус способа. В практике ниже мы заворачиваем обе команды в функции Python.

## Мягкое удаление

▶ [1:37:12](https://youtu.be/BD08USRd2M8?t=5832)

Журнал `deals` уже подсказывает идею: данные не исчезли совсем, они остались в другом месте. Мягкое удаление (`soft delete`) делает то же без второй таблицы. Строку не стирают. Вместо этого в столбце `deleted` её помечают единицей. По умолчанию там 0.

Столбец добавляют командой `ALTER TABLE` (мы знаем её по лекции о схемах).

```sql
ALTER TABLE collections ADD COLUMN deleted INTEGER DEFAULT 0;

SELECT id, title, deleted FROM collections ORDER BY id;
```

```text
┌───────┬─────────────────────────┬─────────┐
│  id   │          title          │ deleted │
│ int32 │         varchar         │  int32  │
├───────┼─────────────────────────┼─────────┤
│     1 │ Profusion of flowers    │       0 │
│     2 │ Farmers working at dawn │       0 │
│     9 │ Imaginative landscape   │       0 │
└───────┴─────────────────────────┴─────────┘
```

Теперь вместо `DELETE` выполняется `UPDATE`.

```sql
UPDATE collections SET deleted = 1 WHERE title = 'Farmers working at dawn';

SELECT id, title FROM collections WHERE deleted != 1 ORDER BY id;
```

```text
┌───────┬───────────────────────┐
│  id   │         title         │
│ int32 │        varchar        │
├───────┼───────────────────────┤
│     1 │ Profusion of flowers  │
│     9 │ Imaginative landscape │
└───────┴───────────────────────┘
```

Дальше везде, где нужны живые данные, придётся писать `WHERE deleted != 1`. Помеченные строки по-прежнему лежат в таблице, и их можно найти.

```sql
SELECT id, title FROM collections WHERE deleted = 1;
```

```text
┌───────┬─────────────────────────┐
│  id   │          title          │
│ int32 │         varchar         │
├───────┼─────────────────────────┤
│     2 │ Farmers working at dawn │
└───────┴─────────────────────────┘
```

> **Пояснение:** в хранилищах данных тот же приём известен как флаг `is_deleted`: строка остаётся в таблице, чтобы история и отчёты за прошлые периоды не менялись.

Плюс подхода: данные не потеряны, ошибку можно отменить. Минусы: легко забыть про фильтр, и таблица растёт. Есть и этическая сторона. Для картин всё просто, но с данными пользователей, особенно после требований вроде GDPR («право быть забытым»), решение за вами: когда данные надо удалить по-настоящему, а когда достаточно пометить.

Лектор заканчивает вопросом: можно ли не писать фильтр каждый раз? Можно, с помощью представления (`view`): это сохранённый запрос, к которому обращаются как к таблице. В нём будут только строки без пометки. Это тема следующей лекции: [Представления и CTE](/lecture-summaries/data/harvard-cs50-sql/04-viewing/).

## Итоги лекции

- `INSERT INTO` принимает таблицу, список столбцов и список значений, а несколько строк можно вставить одним запросом, и это быстрее.
- Первичный ключ лучше не вписывать руками: его должна выдавать база (в SQLite автоматически, в DuckDB через последовательность).
- Ограничения `NOT NULL`, `UNIQUE` и внешний ключ останавливают запрос, и таблица остаётся прежней.
- CSV загружают через промежуточную таблицу и `INSERT INTO ... SELECT`, если в файле нет `id`, а DuckDB дополнительно требует проверить типы столбцов.
- `DELETE` и `UPDATE` без `WHERE` затрагивают все строки, поэтому условие нужно писать всегда.
- Условие лучше строить по тому столбцу, который вас на самом деле интересует, например по дате, а не по `id`.
- Нельзя удалить строку, на которую ссылается внешний ключ: сначала удаляют ссылки или используют `ON DELETE CASCADE`, если база его поддерживает.
- `UPDATE` с функциями `trim`, `upper` и оператором `LIKE` чистит грязные данные, но шаблон нужно выбирать осторожно.
- Триггер сам выполняет команды при `INSERT`, `UPDATE` и `DELETE`, а в DuckDB вместо него обе команды пишут в одной транзакции.
- Мягкое удаление помечает строку в столбце `deleted` и сохраняет данные, но требует фильтра в каждом запросе.

## Ключевые термины

| Термин | English | Значение |
|---|---|---|
| `CRUD` | CRUD | Четыре действия с данными: создать, прочитать, изменить, удалить |
| `INSERT` | INSERT | Команда добавления строк |
| `UPDATE` | UPDATE | Команда изменения значений в строках |
| `DELETE` | DELETE | Команда удаления строк |
| последовательность | sequence | Объект DuckDB, который выдаёт следующий номер для первичного ключа |
| ограничение | constraint | Правило таблицы, которое база проверяет при каждой записи |
| промежуточная таблица | staging table | Временная таблица для загрузки данных перед копированием в основную |
| ограничение внешнего ключа | foreign key constraint | База не даёт удалить или вставить строку, если ссылка станет висячей |
| каскадное удаление | `ON DELETE CASCADE` | При удалении родителя удаляются и ссылающиеся строки |
| триггер | trigger | Код, который база запускает при `INSERT`, `UPDATE` или `DELETE` |
| мягкое удаление | soft delete | Строку помечают как удалённую, но не стирают |
| транзакция | transaction | Группа операций, которая выполняется целиком или никак |

## Что это значит на практике

- Загрузка данных в хранилище идёт через промежуточную таблицу: сначала сырой файл, потом `INSERT INTO ... SELECT` с очисткой и приведением типов.
- Перед `DELETE` и `UPDATE` выполните тот же `WHERE` в `SELECT` и посмотрите, какие строки попадут под условие.
- Не доверяйте автоматическому определению типов в `read_csv`: идентификаторы вроде `06.2437` превращаются в числа и теряют ноль в начале.
- Многострочный `INSERT` и пакетная загрузка быстрее, чем цикл с отдельными вставками.
- Мягкое удаление и журнал изменений нужны, когда данные могут понадобиться позже. Для персональных данных сначала узнайте, что требует закон.
- Если в базе нет триггеров (DuckDB, многие хранилища), следите за целостностью в самом конвейере: оборачивайте связанные записи в одну транзакцию.

## Практика

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку. Для задач 3 и 4 нужен Python и пакет `duckdb` (`pip install duckdb==1.4.3`).

### Задача 1. Вставка и копирование

В кассе музея есть таблица `tickets`. Создайте её и пустую таблицу `vip_tickets`.

```sql
CREATE SEQUENCE tickets_seq;

CREATE TABLE tickets (
    id INTEGER PRIMARY KEY DEFAULT nextval('tickets_seq'),
    visitor TEXT NOT NULL,
    price DECIMAL(6, 2),
    sold_on DATE
);

CREATE TABLE vip_tickets (visitor TEXT, price DECIMAL(6, 2));
```

Вставьте одним запросом четыре билета: Anna (12, 2023-12-20), Boris (25, 2024-01-15), Chen (30, 2023-11-02), Dina (цена неизвестна, 2024-02-01). Затем скопируйте в `vip_tickets` билеты с ценой от 20. Ожидаемый результат: в `vip_tickets` две строки, Boris и Chen.

<details><summary>Решение</summary>

```sql
INSERT INTO tickets (visitor, price, sold_on)
VALUES
    ('Anna', 12, '2023-12-20'),
    ('Boris', 25, '2024-01-15'),
    ('Chen', 30, '2023-11-02'),
    ('Dina', NULL, '2024-02-01');

INSERT INTO vip_tickets (visitor, price)
SELECT visitor, price FROM tickets WHERE price >= 20;

SELECT * FROM vip_tickets ORDER BY visitor;
```

```text
┌─────────┬──────────────┐
│ visitor │    price     │
│ varchar │ decimal(6,2) │
├─────────┼──────────────┤
│ Boris   │        25.00 │
│ Chen    │        30.00 │
└─────────┴──────────────┘
```

Первый запрос вставляет четыре строки сразу. `id` выдаёт последовательность. Билет Dina с `NULL` не попал в выборку: сравнение `NULL >= 20` не бывает истинным.

</details>

### Задача 2. Обновление и удаление

Поднимите цену на 10% у билетов дешевле 20, а билеты без цены удалите. Ожидаемый результат: три билета, Anna с ценой 13,20, Boris 25,00 и Chen 30,00.

<details><summary>Решение</summary>

```sql
UPDATE tickets SET price = price * 1.1 WHERE price < 20;

DELETE FROM tickets WHERE price IS NULL;

SELECT visitor, price FROM tickets ORDER BY id;
```

```text
┌─────────┬──────────────┐
│ visitor │    price     │
│ varchar │ decimal(6,2) │
├─────────┼──────────────┤
│ Anna    │        13.20 │
│ Boris   │        25.00 │
│ Chen    │        30.00 │
└─────────┴──────────────┘
```

У Dina цена `NULL`, поэтому `price < 20` её не затронул, и удалил её уже `DELETE ... WHERE price IS NULL`. Сравнение с `NULL` через `=` ничего бы не нашло.

</details>

### Задача 3. Журнал вместо триггера (Python)

Напишите на Python функции `sell(title)` и `buy(title)` для DuckDB. Продажа удаляет картину и пишет в `deals` строку «sold», покупка вставляет картину и пишет «bought». Обе команды каждой функции идут в одной транзакции. Проверьте, что при ошибке в `buy` журнал не меняется. Ожидаемый результат: в журнале две строки, а повторная покупка существующей картины даёт ошибку.

<details><summary>Решение</summary>

```python
# Задача 3: журнал продаж без триггера. Продажа и запись в журнал идут в одной транзакции.
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE collections (title TEXT PRIMARY KEY)")
con.execute("CREATE TABLE deals (title TEXT, action TEXT)")
con.execute("INSERT INTO collections VALUES ('Spring outing'), ('Tile Lunette')")


def sell(title):
    """Удаляем картину и записываем продажу. Оба шага вместе или ни одного."""
    con.execute("BEGIN")
    try:
        sold = con.execute("DELETE FROM collections WHERE title = ? RETURNING title", [title]).fetchall()
        for (t,) in sold:
            con.execute("INSERT INTO deals VALUES (?, 'sold')", [t])
        con.execute("COMMIT")
    except duckdb.Error:
        con.execute("ROLLBACK")
        raise


def buy(title):
    """Добавляем картину и записываем покупку."""
    con.execute("BEGIN")
    try:
        con.execute("INSERT INTO collections VALUES (?)", [title])
        con.execute("INSERT INTO deals VALUES (?, 'bought')", [title])
        con.execute("COMMIT")
    except duckdb.Error:
        con.execute("ROLLBACK")
        raise


sell("Spring outing")
buy("Peonies and butterfly")
try:
    buy("Tile Lunette")  # такая картина уже есть: откат, в журнал ничего не попадает
except duckdb.Error as e:
    print("ошибка:", type(e).__name__)

print(con.execute("SELECT * FROM deals").fetchall())
print(con.execute("SELECT title FROM collections ORDER BY title").fetchall())
```

```text
ошибка: ConstraintException
[('Spring outing', 'sold'), ('Peonies and butterfly', 'bought')]
[('Peonies and butterfly',), ('Tile Lunette',)]
```

`DELETE ... RETURNING` возвращает удалённые строки, поэтому мы знаем, что именно записать в журнал. Неудачная покупка откатывается целиком: в журнале нет записи «bought» для «Tile Lunette».

</details>

### Задача 4. Импорт CSV без id (Python)

Загрузите в таблицу `collections` CSV, в котором нет столбца `id`, а в одной строке пустая дата. Используйте `COPY` со списком столбцов. Ожидаемый результат: три строки с номерами 1, 2, 3, одна строка с `acquired IS NULL`.

<details><summary>Решение</summary>

```python
# Задача 4: импорт CSV без столбца id. Пустая дата становится NULL.
import os
import tempfile

import duckdb

con = duckdb.connect()
con.execute("CREATE SEQUENCE collections_seq")
con.execute("""
    CREATE TABLE collections (
        id INTEGER PRIMARY KEY DEFAULT nextval('collections_seq'),
        title TEXT NOT NULL,
        accession_number TEXT NOT NULL UNIQUE,
        acquired DATE
    )
""")

csv_text = """title,accession_number,acquired
Profusion of flowers,56.257,1956-04-12
Imaginative landscape,56.496,
Peonies and butterfly,06.1899,1906-01-01
"""

with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "mfa.csv")
    with open(path, "w", encoding="utf-8") as f:
        f.write(csv_text)
    # В списке столбцов нет id: его выдаст последовательность
    con.execute(f"COPY collections (title, accession_number, acquired) FROM '{path}' (HEADER)")

for row in con.execute("SELECT * FROM collections ORDER BY id").fetchall():
    print(row)
print("строк с acquired IS NULL:", con.execute("SELECT count(*) FROM collections WHERE acquired IS NULL").fetchone()[0])
```

```text
(1, 'Profusion of flowers', '56.257', datetime.date(1956, 4, 12))
(2, 'Imaginative landscape', '56.496', None)
(3, 'Peonies and butterfly', '06.1899', datetime.date(1906, 1, 1))
строк с acquired IS NULL: 1
```

Список столбцов после имени таблицы в `COPY` заменяет промежуточную таблицу: `id` остаётся за последовательностью. Пустая дата стала `NULL`, а в SQLite она осталась бы пустой строкой.

</details>

## Вопросы для самопроверки

1. Почему лучше не вписывать первичный ключ в `INSERT` руками?

   <details><summary>Ответ</summary>

   Можно случайно записать номер, который уже занят, и получить ошибку. Если же номер выдаёт сама база, он всегда новый. В DuckDB вдобавок смешивание ручных и автоматических номеров приводит к конфликту.

   </details>

2. Что произойдёт при `DELETE FROM collections;` без `WHERE`? Как защититься?

   <details><summary>Ответ</summary>

   Удалятся все строки таблицы. Защита простая: сначала выполнить тот же `WHERE` в `SELECT` и посмотреть, какие строки попадут под условие.

   </details>

3. Зачем при импорте CSV без `id` нужна промежуточная таблица? Когда без неё можно обойтись?

   <details><summary>Ответ</summary>

   Число столбцов в файле и в таблице не совпадает, поэтому прямой импорт не пройдёт. Промежуточная таблица принимает файл как есть, а `INSERT INTO ... SELECT` переносит нужные столбцы, и `id` выдаёт база. В DuckDB можно обойтись списком столбцов в `COPY`.

   </details>

4. Что делает база, если удалить художника, на которого ссылается таблица `created`? Какие есть выходы?

   <details><summary>Ответ</summary>

   Внешний ключ запрещает удаление, и запрос падает с ошибкой. Выходы: удалить сначала ссылки и потом строку (два шага) или описать `ON DELETE CASCADE`, если база его поддерживает. Другие варианты: `SET NULL`, `SET DEFAULT`, `NO ACTION`.

   </details>

5. Чем опасен шаблон `LIKE 'fa%'` в запросе `UPDATE`? Как сделать его безопаснее?

   <details><summary>Ответ</summary>

   Он зацепит любую строку, которая начинается с «fa», а не только нужную опечатку. Безопаснее использовать более длинный шаблон и сначала проверить его через `SELECT`. Ещё лучше добавить столбец с категорией и не менять исходные данные.

   </details>

6. Когда мягкое удаление лучше обычного `DELETE`, а когда хуже?

   <details><summary>Ответ</summary>

   Лучше, когда данные могут пригодиться: их можно восстановить, а история остаётся. Хуже, когда закон требует стереть данные по-настоящему, например персональные данные пользователя. Ещё один минус: каждый запрос должен помнить про фильтр `deleted`.

   </details>

Предыдущая: [Проектирование схемы: нормализация, типы, ограничения](/lecture-summaries/data/harvard-cs50-sql/02-designing/). Следующая: [Представления и CTE](/lecture-summaries/data/harvard-cs50-sql/04-viewing/).
