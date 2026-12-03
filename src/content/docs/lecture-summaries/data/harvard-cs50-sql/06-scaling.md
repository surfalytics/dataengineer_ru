---
title: "CS50 SQL, лекция 6: Масштабирование: MySQL, PostgreSQL, репликация"
head:
  - tag: title
    content: "Масштабирование баз данных: MySQL, репликация | Инжиниринг Данных"
description: "Конспект лекции 6 курса CS50 SQL (Harvard) на русском: MySQL и PostgreSQL, хранимые процедуры, репликация, sharding, права доступа, SQL injection."
sidebar:
  order: 6
  label: "6. Масштабирование: MySQL, PostgreSQL, репликация"
tags:
  - lectures
  - sql
  - scaling
---

**Главная мысль:** когда пользователей и данных становится много, встроенной базы мало. Тогда берут серверные `DBMS` (система управления базами данных), например MySQL и PostgreSQL. Они дают два пути к масштабируемости (`scalability`): делают один сервер мощнее или добавляют серверы. Для этого есть репликация (`replication`) и `sharding` (деление данных между серверами). Серверные базы также дают права доступа и защиту от `SQL injection` (внедрение SQL-кода).

🎬 [Видео лекции](https://www.youtube.com/watch?v=jXbXGkgT2Xg) (2 ч 9 мин) · [Слайды](https://cs50.harvard.edu/sql/notes/6/) · Лектор: Carter Zenke

## О чём лекция

Это последняя лекция курса. В [прошлой лекции](/lecture-summaries/data/harvard-cs50-sql/05-optimizing/) мы ускоряли запросы (`query`) к одной базе. Теперь вопрос шире: что делать, когда один сервер, даже с быстрыми запросами, больше не справляется? Темы лекции:

- чем серверные базы отличаются от SQLite и как перенести схему (`schema`) из SQLite в MySQL и PostgreSQL;
- типы данных (`data type`) MySQL: целые числа, текст, `ENUM`, даты, точные числа;
- хранимые процедуры (`stored procedure`) в MySQL;
- вертикальное и горизонтальное масштабирование, репликация, `sharding`;
- пользователи и права доступа;
- `SQL injection` и подготовленные запросы (`prepared statement`).

В лекции работают с MySQL и PostgreSQL. На нашей странице весь код запускается в DuckDB и в Python с пакетом `duckdb`. Где в DuckDB нет такой возможности (процедуры, пользователи, репликация), мы объясняем идею словами, показываем команду MySQL или PostgreSQL и пишем маленькую модель на Python.

![Пути роста базы: ускорить запросы, вертикальное масштабирование, горизонтальное масштабирование с репликацией и sharding](/assets/harvard-cs50-sql/lec06-map.png)

Как читать схему: слева проблема. Справа три ответа. Первый (запросы) мы разобрали в прошлой лекции. Второй — купить сервер мощнее. Третий — добавить серверы. Для третьего есть два приёма: копии данных (репликация) и части данных (`sharding`).

## Масштабируемость и серверные базы

▶ [00:17](https://youtu.be/jXbXGkgT2Xg?t=17)

Приложение масштабируемо (`scalable`), если справляется и с малым, и с большим числом запросов. Нагрузка не только растёт со временем, она ещё и скачет. Лектор приводит примеры из зала: соцсети (во время чемпионата мира по футболу все сидят в Facebook и Instagram) и банки (больше счетов, больше платежей). Масштабируемое приложение переживает такой скачок.

До сих пор мы работали с SQLite. Это встроенная база данных (`embedded database`): она живёт в файле рядом с приложением. MySQL и PostgreSQL — серверные базы (`database server`). Они работают на отдельном компьютере, и приложение подключается к ним по сети. У этого есть три следствия:

- Сервер может держать данные не только на диске (SSD, жёсткий диск), но и в оперативной памяти (`RAM`). Это ускоряет запросы.
- У сервера богатый набор средств для роста: репликация и `sharding`.
- У сервера есть пользователи и права. В SQLite этого нет: кто открыл файл, тот и хозяин.

План лекции: сначала переносим схему метро из SQLite в MySQL и PostgreSQL и смотрим на типы данных. Потом переходим к средствам роста.

## MySQL

▶ [03:24](https://youtu.be/jXbXGkgT2Xg?t=204)

### Метро Бостона как пример

Все примеры строятся на базе MBTA, метро Бостона. Из лекции о проектировании схемы мы помним три таблицы (`table`):

- `cards` — карты проезда CharlieCard. У карты только `id`. Метро не хранит имена людей.
- `stations` — станции: `id`, название (`name`) и линия (`line`): красная, зелёная, оранжевая, синяя.
- `swipes` — касания картой. У касания есть тип (`enter` — вход, `exit` — выход, `deposit` — пополнение), дата и время и сумма (`amount`). Плюс ссылки на карту и станцию.

Цель: описать эти таблицы на MySQL так, чтобы использовать его типы данных (`data type`).

### Подключение к серверу

В SQLite мы открывали файл. В MySQL мы подключаемся к серверу как пользователь. Команда состоит из частей: `-u` — имя пользователя, `-h` — адрес сервера, `-P` (большая) — порт, `-p` (маленькая) — спросить пароль. Пользователь `root` — это администратор. Адрес `127.0.0.1` — это ваш собственный компьютер (`localhost`), порт `3306` — порт MySQL по умолчанию.

```sql
-- не запускается: команды MySQL, нужен сервер MySQL
-- в терминале: mysql -u root -h 127.0.0.1 -P 3306 -p
SHOW DATABASES;
CREATE DATABASE `mbta`;
USE `mbta`;
```

На одном сервере живёт много баз. `SHOW DATABASES` показывает их список. Сразу после установки там есть служебные базы (`information_schema`, `mysql`, `performance_schema`, `sys`): в них MySQL хранит данные о самом сервере, пользователей и настройки. `CREATE DATABASE` создаёт свою базу, `USE` выбирает её для следующих запросов. Имена в MySQL берут в обратные кавычки (`` ` ``), а не в двойные, как в SQLite.

### Целые числа и AUTO_INCREMENT

▶ [11:02](https://youtu.be/jXbXGkgT2Xg?t=662)

В SQLite у целого числа один тип `INTEGER`. В MySQL их пять, и они различаются размером. Чем больше байт, тем больше значений можно записать (так же, как с десятичными разрядами: больше разрядов — больше число).

| Тип | Байт | Со знаком | Без знака (`UNSIGNED`) |
|---|---|---|---|
| `TINYINT` | 1 | от −128 до 127 | от 0 до 255 |
| `SMALLINT` | 2 | от −32 768 до 32 767 | от 0 до 65 535 |
| `MEDIUMINT` | 3 | от −8 388 608 до 8 388 607 | от 0 до 16 777 215 |
| `INT` | 4 | от −2 147 483 648 до 2 147 483 647 | от 0 до 4 294 967 295 |
| `BIGINT` | 8 | от −2⁶³ до 2⁶³ − 1 | от 0 до 2⁶⁴ − 1 |

Тип «без знака» не хранит отрицательных чисел. Те же комбинации битов идут на положительные числа, и максимум вдвое больше. Для первичного ключа (`primary key`) это удобно: он не бывает отрицательным.

Как выбрать тип для `cards.id`? Лектор рассуждает так. На Земле меньше четырёх миллиардов людей. Даже если каждый получит карту, `INT` хватит. Если у каждого бостонца будет по десять карт или ключей ожидается ещё больше, берут `BIGINT`. Правило: берите самый маленький тип, в который данные гарантированно влезут, и оставьте запас.

Ещё одно отличие. SQLite сам выдавал новый ключ, если мы его не указали. В MySQL нужно написать `AUTO_INCREMENT` (автоматическая нумерация): при вставке строки (`row`) база берёт максимальный ключ, прибавляет единицу и записывает в новую строку.

```sql
-- не запускается: MySQL
CREATE TABLE `cards` (
    `id` INT AUTO_INCREMENT,
    PRIMARY KEY(`id`)
);
```

Чтобы проверить таблицу, в MySQL есть `SHOW TABLES` (список таблиц) и `DESCRIBE cards` (аналог `.schema` в SQLite). `DESCRIBE` показывает столбцы (`column`) таблицы и шесть характеристик каждого:

| Поле | Что значит |
|---|---|
| `Field` | имя столбца |
| `Type` | тип данных |
| `Null` | можно ли хранить `NULL` (значения нет) |
| `Key` | роль столбца: `PRI` — первичный ключ, `UNI` — уникальное значение, `MUL` — значения могут повторяться (так выглядит внешний ключ) |
| `Default` | значение по умолчанию |
| `Extra` | дополнительные свойства, например `auto_increment` |

Проверим то же в DuckDB. В нём есть `TINYINT`, `SMALLINT`, `INTEGER` и `BIGINT`, а также типы без знака с буквой `U` (`UTINYINT`). Типа `MEDIUMINT` нет. Выход за диапазон не молчит: DuckDB сообщает об ошибке.

```python
# Целые типы в DuckDB: размер задаёт диапазон, выход за диапазон даёт ошибку
import duckdb

con = duckdb.connect()

for name, size in [("TINYINT", 1), ("SMALLINT", 2), ("INTEGER", 4), ("BIGINT", 8)]:
    hi = 2 ** (8 * size - 1) - 1
    print(f"{name:9} размер {size}: от {-hi - 1:,} до {hi:,}")
print("UTINYINT  размер 1: от 0 до 255 (без знака)")

for query in ["SELECT 127::TINYINT + 1::TINYINT", "SELECT 300::UTINYINT"]:
    try:
        con.sql(query).fetchall()
    except duckdb.Error as e:
        print("Ошибка:", str(e).splitlines()[0])
```

```text
TINYINT   размер 1: от -128 до 127
SMALLINT  размер 2: от -32,768 до 32,767
INTEGER   размер 4: от -2,147,483,648 до 2,147,483,647
BIGINT    размер 8: от -9,223,372,036,854,775,808 до 9,223,372,036,854,775,807
UTINYINT  размер 1: от 0 до 255 (без знака)
Ошибка: Out of Range Error: Overflow in addition of INT8 (127 + 1)!
Ошибка: Conversion Error: Type INT32 with value 300 can't be cast because the value is out of range for the destination type UINT8
```

Частая ошибка: взять `TINYINT` «чтобы сэкономить» для счётчика, который потом перевалит за 127. Лучше проверить, сколько значений вам может понадобиться через несколько лет.

### Строки: CHAR, VARCHAR, TEXT, ENUM, SET

▶ [21:30](https://youtu.be/jXbXGkgT2Xg?t=1290)

В SQLite для текста есть один тип `TEXT`. В MySQL строковых типов много:

| Тип | Для чего |
|---|---|
| `CHAR(M)` | строка фиксированной длины: коды штатов `MA`, `VA`, коды стран |
| `VARCHAR(M)` | строка переменной длины, не длиннее `M` символов: имена, названия |
| `TINYTEXT`, `TEXT`, `MEDIUMTEXT`, `LONGTEXT` | длинные тексты: абзацы, страницы книги. Это не тот `TEXT`, что в SQLite |
| `BLOB` | двоичные данные «как есть» |
| `ENUM` | одно значение из заданного списка |
| `SET` | несколько значений из заданного списка |

`ENUM` и `SET` — новые типы по сравнению с SQLite. Это ограничение (`constraint`), встроенное в тип. Размеры футболок: у одной футболки один размер (`xs`, `s`, `m`), значит, `ENUM`. Жанры фильма: фильм может быть и ужасом, и комедией, значит, `SET`.

Теперь таблица `stations`. Для `name` подходит `VARCHAR(32)`: названия станций разной длины, но это не абзацы текста. Для `line` у студентов и лектора нашлось несколько вариантов:

- внешний ключ (`foreign key`) на отдельную таблицу линий;
- короткий `VARCHAR(9)`;
- `ENUM`;
- `SET`, если станция может стоять на двух линиях сразу.

Лектор выбирает `ENUM`: для простоты считаем, что станция принадлежит одной линии.

```sql
-- не запускается: MySQL
CREATE TABLE `stations` (
    `id` INT AUTO_INCREMENT,
    `name` VARCHAR(32) NOT NULL UNIQUE,
    `line` ENUM('blue', 'green', 'orange', 'red') NOT NULL,
    PRIMARY KEY(`id`)
);
```

**Вопрос из зала:** можно ли заполнить `ENUM` результатом запроса к таблице? Ответ лектора: он не уверен, но это плохая идея. Таблица со временем меняется, а список `ENUM` лучше задавать явно и редко менять. Если список меняется часто, лучше отдельная таблица и внешний ключ.

Про размер `VARCHAR`: можно взять с запасом, например `VARCHAR(300)`. Но тогда вы резервируете лишнее место, а ограничение нужно, чтобы отсекать мусор. Если не хватит, `ALTER TABLE` потом расширит столбец (`column`).

В DuckDB `ENUM` работает по правилам PostgreSQL: сначала `CREATE TYPE`, потом тип используется как любой другой. Типа `SET` нет. И один сюрприз: `VARCHAR(8)` в DuckDB не ограничивает длину.

```python
# ENUM в DuckDB: значение вне списка не пройдёт. VARCHAR(n) длину не ограничивает
import duckdb

con = duckdb.connect()
con.execute("CREATE TYPE line_name AS ENUM ('blue', 'green', 'orange', 'red')")
con.execute("CREATE TABLE stations (name VARCHAR(8), line line_name)")
con.execute("INSERT INTO stations VALUES ('Harvard', 'red')")
try:
    con.execute("INSERT INTO stations VALUES ('Kendall/MIT', 'purple')")
except duckdb.Error as e:
    print("Ошибка:", str(e).splitlines()[0])

con.execute("INSERT INTO stations VALUES ('очень-длинное-название-станции', 'blue')")
print("VARCHAR(8) принял строку длиной", con.sql("SELECT max(length(name)) FROM stations").fetchone()[0])
```

```text
Ошибка: Conversion Error: Could not convert string 'purple' to UINT8
VARCHAR(8) принял строку длиной 30
```

Сообщение про `UINT8` выглядит странно: внутри `ENUM` хранится как маленькое число, номер значения в списке. Смысл ясный: `purple` в списке нет, вставка отклонена.

### Даты, время и точные числа

▶ [35:05](https://youtu.be/jXbXGkgT2Xg?t=2105)

В SQLite даты лежали в `NUMERIC`. В MySQL есть настоящие типы: `DATE` (дата), `TIME` (время), `DATETIME` (то и другое вместе), `TIMESTAMP` (похож на `DATETIME`, часто используется для журналов событий) и `YEAR`. У `TIME`, `DATETIME` и `TIMESTAMP` можно задать точность долей секунды: `DATETIME(3)` — до тысячных, максимум шесть знаков.

Для дробных чисел MySQL, как и SQLite, предлагает `FLOAT` (4 байта) и `DOUBLE PRECISION` (8 байт). У них есть общая проблема: неточность чисел с плавающей точкой (`floating-point imprecision`). Между 1 и 2 бесконечно много чисел, а битов конечное число. Поэтому многие числа компьютер хранит не точно, а ближайшим числом, которое может записать. `DOUBLE` использует больше битов и точнее, но не идеален.

Для денег нужна точность. Поэтому есть типы с фиксированной точностью (`fixed-precision`), главный из них — `DECIMAL(M, D)`. `M` — сколько всего цифр, `D` — сколько из них после запятой. Посмотрите, как они влияют на диапазон:

| Тип | Наибольшее число |
|---|---|
| `DECIMAL(5, 2)` | 999,99 |
| `DECIMAL(6, 2)` | 9999,99 |
| `DECIMAL(7, 2)` | 99999,99 |
| `DECIMAL(7, 3)` | 9999,999 |
| `DECIMAL(7, 4)` | 999,9999 |

Если растёт `M`, диапазон шире. Если растёт `D`, диапазон уже: цифр после запятой больше, а общее число цифр то же. Все цифры после запятой хранятся точно. Для суммы `amount` с ценой проезда подойдёт `DECIMAL(5, 2)`: до 999,99 доллара с центами.

То же в DuckDB: `DOUBLE` даёт знаменитое `0.30000000000000004`, а `DECIMAL` — точный ответ. Выход за пределы `DECIMAL(5, 2)` — ошибка.

```python
# Точные числа: DOUBLE неточен, DECIMAL(5, 2) точен, но с пределом
import duckdb

con = duckdb.connect()

as_double, as_decimal = con.sql(
    "SELECT 0.1::DOUBLE + 0.2::DOUBLE, 0.1::DECIMAL(5, 2) + 0.2::DECIMAL(5, 2)"
).fetchone()
print("0.1 + 0.2, DOUBLE: ", as_double)
print("0.1 + 0.2, DECIMAL:", as_decimal)

# DECIMAL(5, 2): всего 5 цифр, 2 из них после точки, максимум 999.99
con.execute("CREATE TABLE fares (amount DECIMAL(5, 2))")
con.execute("INSERT INTO fares VALUES (999.99)")
try:
    con.execute("INSERT INTO fares VALUES (1000.00)")
except duckdb.Error as e:
    print("Ошибка:", str(e).splitlines()[0])
```

```text
0.1 + 0.2, DOUBLE:  0.30000000000000004
0.1 + 0.2, DECIMAL: 0.30
Ошибка: Conversion Error: Casting value "1000.00" to type DECIMAL(5,2) failed: value is out of range!
```

> **Пояснение:** в хранилищах данных деньги почти всегда лежат в `DECIMAL`, а не в `DOUBLE`. Если суммировать миллионы строк, маленькие ошибки `DOUBLE` накапливаются, и отчёт не сходится с бухгалтерией.

### Таблица swipes целиком

▶ [40:25](https://youtu.be/jXbXGkgT2Xg?t=2425)

Теперь собираем `swipes`. Типы подбираем так:

- `type` — `ENUM('enter', 'exit', 'deposit')`: значений всего три.
- `datetime` — `DATETIME` с `DEFAULT CURRENT_TIMESTAMP`: если время не указали, база подставит текущее.
- `amount` — `DECIMAL(5, 2)` с `CHECK(amount != 0)`: сумма точная и не равна 0.
- `card_id` и `station_id` — `INT` и внешние ключи на `cards` и `stations`.

```sql
-- не запускается: MySQL
CREATE TABLE `swipes` (
    `id` INT AUTO_INCREMENT,
    `card_id` INT,
    `station_id` INT,
    `type` ENUM('enter', 'exit', 'deposit') NOT NULL,
    `datetime` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `amount` DECIMAL(5, 2) NOT NULL CHECK(`amount` != 0),
    PRIMARY KEY(`id`),
    FOREIGN KEY(`card_id`) REFERENCES `cards`(`id`),
    FOREIGN KEY(`station_id`) REFERENCES `stations`(`id`)
);
```

`DESCRIBE swipes` покажет у `card_id` и `station_id` ключ `MUL`: это внешние ключи, значения в них повторяются. В `Default` будет `CURRENT_TIMESTAMP`, в `Extra` — `DEFAULT_GENERATED`: значение создаёт сама база.

**Вопрос из зала:** важен ли порядок ограничений и есть ли в MySQL `type affinity` (родство типов в SQLite)? Ответ лектора: порядок ограничений не важен, результат тот же. Тип столбца есть, но MySQL строже SQLite. SQLite принимает значение чужого типа и старается его преобразовать, а если не получилось, просто хранит как есть. MySQL по умолчанию проверяет тип при вставке.

Та же схема в DuckDB. Автоматической нумерации `AUTO_INCREMENT` в нём нет. Вместо неё есть последовательность (`SEQUENCE`), а столбец берёт значение из неё: `DEFAULT nextval('...')`. `ENUM` создаётся через `CREATE TYPE`, как в PostgreSQL.

```sql
CREATE TYPE swipe_type AS ENUM ('enter', 'exit', 'deposit');
CREATE TYPE line_name AS ENUM ('blue', 'green', 'orange', 'red');
CREATE SEQUENCE cards_seq;
CREATE SEQUENCE stations_seq;
CREATE SEQUENCE swipes_seq;
CREATE TABLE cards (
    id INTEGER PRIMARY KEY DEFAULT nextval('cards_seq')
);
CREATE TABLE stations (
    id INTEGER PRIMARY KEY DEFAULT nextval('stations_seq'),
    name VARCHAR(32) NOT NULL UNIQUE,
    line line_name NOT NULL
);
CREATE TABLE swipes (
    id INTEGER PRIMARY KEY DEFAULT nextval('swipes_seq'),
    card_id INTEGER NOT NULL REFERENCES cards (id),
    station_id INTEGER NOT NULL REFERENCES stations (id),
    type swipe_type NOT NULL,
    datetime TIMESTAMP NOT NULL DEFAULT current_timestamp,
    amount DECIMAL(5, 2) NOT NULL CHECK (amount != 0)
);
DESCRIBE swipes;
```

```text
┌─────────────┬──────────────────────────────────┬─────────┬─────────┬───────────────────────┬─────────┐
│ column_name │           column_type            │  null   │   key   │        default        │  extra  │
│   varchar   │             varchar              │ varchar │ varchar │        varchar        │ varchar │
├─────────────┼──────────────────────────────────┼─────────┼─────────┼───────────────────────┼─────────┤
│ id          │ INTEGER                          │ NO      │ PRI     │ nextval('swipes_seq') │ NULL    │
│ card_id     │ INTEGER                          │ NO      │ NULL    │ NULL                  │ NULL    │
│ station_id  │ INTEGER                          │ NO      │ NULL    │ NULL                  │ NULL    │
│ type        │ ENUM('enter', 'exit', 'deposit') │ NO      │ NULL    │ NULL                  │ NULL    │
│ datetime    │ TIMESTAMP                        │ NO      │ NULL    │ current_timestamp     │ NULL    │
│ amount      │ DECIMAL(5,2)                     │ NO      │ NULL    │ NULL                  │ NULL    │
└─────────────┴──────────────────────────────────┴─────────┴─────────┴───────────────────────┴─────────┘
```

`DESCRIBE` в DuckDB выдаёт те же шесть характеристик, что `DESCRIBE` в MySQL. Заполним таблицы и посчитаем баланс карты. Сумма в `DECIMAL` точная:

```sql
INSERT INTO cards VALUES (DEFAULT), (DEFAULT);
INSERT INTO stations (name, line) VALUES ('Harvard', 'red'), ('Kendall/MIT', 'red'), ('Park Street', 'green');
INSERT INTO swipes (card_id, station_id, type, amount) VALUES
    (1, 1, 'deposit', 10.00),
    (1, 1, 'enter', -2.40),
    (1, 2, 'exit', -0.50);
SELECT card_id, sum(amount) AS balance FROM swipes GROUP BY card_id;
```

```text
┌─────────┬───────────────┐
│ card_id │    balance    │
│  int32  │ decimal(38,2) │
├─────────┼───────────────┤
│       1 │          7.10 │
└─────────┴───────────────┘
```

### ALTER TABLE ... MODIFY

▶ [51:04](https://youtu.be/jXbXGkgT2Xg?t=3064)

В SQLite `ALTER TABLE` умеет мало. В MySQL он умеет больше: например, заменить определение существующего столбца. Пример: метро добавило серебряную линию (Silver Line). В нашем `ENUM` её нет. Команда `MODIFY` заменяет определение столбца:

```sql
-- не запускается: MySQL
ALTER TABLE `stations`
MODIFY `line` ENUM('blue', 'green', 'orange', 'red', 'silver') NOT NULL;
```

Новый столбец добавляют через `ADD COLUMN`, существующий меняют через `MODIFY`. Так же можно расширить `VARCHAR`. Пропущенная кавычка в команде видна сразу: MySQL показывает на следующей строке приглашение `'>` — это значит, что открытая кавычка не закрыта.

В DuckDB `ALTER TYPE ... ADD VALUE` не поддерживается (пробовали на версии 1.4.3: ошибка синтаксиса). Поэтому, если список значений будет меняться, надёжнее взять идею из зала: отдельная таблица `lines` и внешний ключ. Новая линия тогда — это просто новая строка.

## Хранимые процедуры

▶ [56:23](https://youtu.be/jXbXGkgT2Xg?t=3383)

### Что это и зачем

Хранимая процедура (`stored procedure`) — это набор SQL-команд, который лежит в базе под своим именем. Вызвать его можно командой `CALL`. Зачем: если вы часто повторяете одну и ту же последовательность, её удобно назвать один раз и дальше вызывать. При большом масштабе так проще и меньше ошибок.

Пример взят из музея MFA (Museum of Fine Arts) из лекций о проектировании и о представлениях. В таблице `collections` лежат произведения. Чтобы не удалять строки насовсем, используют `soft delete` (мягкое удаление): столбец `deleted` равен 0 или 1. Раньше мы прятали удалённое в представлении (`view`) `current_collections`. Теперь сделаем то же процедурой. Подробнее про представления и мягкое удаление — в [лекции 4](/lecture-summaries/data/harvard-cs50-sql/04-viewing/).

Сначала добавляем столбец. Для флага 0/1 берут `TINYINT`: один байт. Затем создаём процедуру.

### Разделитель команд

В процедуре внутри `BEGIN ... END` свои запросы, и каждый кончается точкой с запятой. Но клиент MySQL считает точку с запятой концом всей команды и «обрывает» её посередине. Обход: временно поменять разделитель (`delimiter`) на другой знак, например `//`. После создания процедуры возвращаем `;`.

```sql
-- не запускается: MySQL
ALTER TABLE `collections` ADD COLUMN `deleted` TINYINT DEFAULT 0;

delimiter //
CREATE PROCEDURE `current_collection`()
BEGIN
    SELECT `title`, `accession_number`, `acquired`
    FROM `collections`
    WHERE `deleted` = 0;
END//
delimiter ;

CALL current_collection();
```

Вызов `CALL current_collection()` возвращает все работы с `deleted = 0`. Если пометить «Farmers working at dawn» как удалённую (`UPDATE ... SET deleted = 1`) и вызвать процедуру снова, этой работы в результате уже нет. Процедура всегда выполняет свежий запрос.

### Процедура с параметром

Теперь задача сложнее. Когда картину продают, нужно сделать два шага: пометить её удалённой и записать продажу в таблицу `transactions` (покупки и продажи). Процедура `sell` объединяет оба шага под одним именем. Ей нужен вход: `IN sold_id INT`, то есть `id` проданной картины. Берём `id`, а не название: он уникален и не меняется.

```sql
-- не запускается: MySQL
delimiter //
CREATE PROCEDURE `sell`(IN `sold_id` INT)
BEGIN
    UPDATE `collections` SET `deleted` = 1
    WHERE `id` = `sold_id`;
    INSERT INTO `transactions` (`title`, `action`)
    VALUES ((SELECT `title` FROM `collections` WHERE `id` = `sold_id`), 'sold');
END//
delimiter ;

CALL sell(2);
```

Внутри процедуры есть подзапрос (`subquery`): он по `id` достаёт название картины для таблицы `transactions`. После `CALL sell(2)` картина 2 («Imaginative landscape») помечена удалённой, а в `transactions` появилась строка `sold`. Номер строки в `transactions` и `id` картины — разные числа.

Что ещё умеют процедуры (из ответов лектора на вопросы):

- несколько входных параметров через запятую;
- выходные значения, которые сохраняются в переменные сервера;
- вызов одной процедуры из другой: в процедуру можно положить почти любой SQL;
- обычные приёмы программирования: условия `IF`, `ELSEIF`, `ELSE` и циклы.

Условия нужны не зря. У процедуры `sell` есть дыра: вызвать её дважды для одной картины можно, и продажа запишется дважды. Лектор оставляет защиту зрителям как упражнение.

> **Пояснение:** хранимая процедура — это как функция в коде, только лежит она в базе. Тот же приём вы знаете по макросам `dbt`: общий кусок SQL получает имя, и его вызывают из разных мест.

### Как это сделать в DuckDB

В DuckDB нет `CREATE PROCEDURE`. Ближайший аналог — макросы (`MACRO`). Табличный макрос возвращает таблицу, как `current_collection`, а скалярный — одно значение.

```sql
CREATE TABLE collections (
    id INTEGER PRIMARY KEY,
    title VARCHAR NOT NULL,
    deleted TINYINT NOT NULL DEFAULT 0
);
INSERT INTO collections VALUES
    (1, 'Farmers working at dawn', 0),
    (2, 'Imaginative landscape', 0),
    (3, 'Profusion of flowers', 0);
CREATE MACRO current_collection() AS TABLE
    SELECT id, title FROM collections WHERE deleted = 0;
SELECT * FROM current_collection();
UPDATE collections SET deleted = 1 WHERE title = 'Farmers working at dawn';
SELECT * FROM current_collection();
```

```text
┌───────┬─────────────────────────┐
│  id   │          title          │
│ int32 │         varchar         │
├───────┼─────────────────────────┤
│     1 │ Farmers working at dawn │
│     2 │ Imaginative landscape   │
│     3 │ Profusion of flowers    │
└───────┴─────────────────────────┘
┌───────┬───────────────────────┐
│  id   │         title         │
│ int32 │        varchar        │
├───────┼───────────────────────┤
│     2 │ Imaginative landscape │
│     3 │ Profusion of flowers  │
└───────┴───────────────────────┘
```

Макрос с параметром работает так:

```sql
CREATE MACRO title_of(sold_id) AS (SELECT title FROM collections WHERE id = sold_id);
SELECT title_of(2) AS title;
```

```text
┌───────────────────────┐
│         title         │
│        varchar        │
├───────────────────────┤
│ Imaginative landscape │
└───────────────────────┘
```

Макрос — это только один `SELECT`. Последовательность из двух шагов, как `sell`, в DuckDB пишут функцией в Python. Чтобы оба шага выполнились целиком или никак, их заворачивают в транзакцию (`transaction`): при ошибке делают откат (`rollback`). Заодно закроем дыру с двойной продажей: `UPDATE ... AND deleted = 0` ничего не меняет для уже проданной картины, и функция сообщает об ошибке. Про транзакции — в [лекции 3](/lecture-summaries/data/harvard-cs50-sql/03-writing/).

```python
# Процедура «продать картину»: две операции под одним именем, в одной транзакции
import duckdb

con = duckdb.connect()
con.execute("""
    CREATE TABLE collections (
        id INTEGER PRIMARY KEY, title VARCHAR NOT NULL, deleted TINYINT NOT NULL DEFAULT 0
    )
""")
con.execute("""
    INSERT INTO collections VALUES
        (1, 'Farmers working at dawn', 0), (2, 'Imaginative landscape', 0), (3, 'Profusion of flowers', 0)
""")
con.execute("CREATE SEQUENCE transactions_seq")
con.execute("""
    CREATE TABLE transactions (
        id INTEGER PRIMARY KEY DEFAULT nextval('transactions_seq'),
        title VARCHAR NOT NULL,
        action VARCHAR NOT NULL CHECK (action IN ('bought', 'sold'))
    )
""")


def sell(sold_id):
    """Помечает картину как удалённую и пишет продажу в transactions."""
    con.execute("BEGIN")
    try:
        # условие deleted = 0 защищает от повторной продажи
        changed = con.execute(
            "UPDATE collections SET deleted = 1 WHERE id = ? AND deleted = 0", [sold_id]
        ).fetchone()[0]
        if changed == 0:
            raise ValueError(f"картина {sold_id} не найдена или уже продана")
        con.execute(
            "INSERT INTO transactions (title, action) "
            "SELECT title, 'sold' FROM collections WHERE id = ?",
            [sold_id],
        )
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise


sell(2)
print("после первой продажи:", con.sql("SELECT id, title, action FROM transactions").fetchall())
try:
    sell(2)
except ValueError as e:
    print("вторая продажа:", e)
print("строк в transactions:", con.sql("SELECT count(*) FROM transactions").fetchone()[0])
```

```text
после первой продажи: [(1, 'Imaginative landscape', 'sold')]
вторая продажа: картина 2 не найдена или уже продана
строк в transactions: 1
```

## PostgreSQL

▶ [1:16:22](https://youtu.be/jXbXGkgT2Xg?t=4582)

Теперь тот же путь для PostgreSQL: переносим таблицы метро и смотрим, чем он отличается от MySQL.

**Целые числа.** В PostgreSQL три типа: `SMALLINT`, `INTEGER`, `BIGINT`. Типов `TINYINT` и `MEDIUMINT` нет, разработчики решили, что они лишние. Зато есть `SERIAL`, `SMALLSERIAL` и `BIGSERIAL`: целое число, которое растёт само. Это замена `AUTO_INCREMENT`.

**Имена.** В PostgreSQL названия таблиц и столбцов берут в двойные кавычки, как в SQLite.

**Терминал.** Клиент называется `psql`. Его команды начинаются с обратной косой черты:

| Что нужно | MySQL | PostgreSQL |
|---|---|---|
| Список баз | `SHOW DATABASES;` | `\l` |
| Выбрать базу | `USE mbta;` | `\c "mbta"` |
| Список таблиц | `SHOW TABLES;` | `\dt` |
| Описание таблицы | `DESCRIBE cards;` | `\d "cards"` |
| Выйти | `quit` | `\q` |

Подключаются как пользователь `postgres` (администратор по умолчанию): `psql postgresql://postgres@127.0.0.1:5432/postgres`. Порт по умолчанию — 5432. Ошибку видно по ответу: вместо `CREATE TABLE` или `OK` PostgreSQL печатает сообщение, обычно с подсказкой (забыта запятая, кавычка).

```sql
-- не запускается: PostgreSQL, команды psql нужен сервер
CREATE DATABASE "mbta";
-- \c "mbta"
CREATE TABLE "cards" (
    "id" SERIAL,
    PRIMARY KEY("id")
);
CREATE TABLE "stations" (
    "id" SERIAL,
    "name" VARCHAR(32) NOT NULL UNIQUE,
    "line" VARCHAR(9) NOT NULL,
    PRIMARY KEY("id")
);
```

В `stations` лектор берёт `SERIAL` для ключа и `VARCHAR` для названия. Для `line` он тоже берёт простой `VARCHAR`, а не перечисление, как в MySQL: так проще.

**Таблица swipes.** Основные отличия здесь:

- `ENUM` создают отдельной командой `CREATE TYPE`, а потом используют имя типа в любых таблицах.
- Даты: `DATE`, `TIME`, `TIMESTAMP` (дата и время вместе), а ещё `INTERVAL` — промежуток между двумя моментами. У времени можно задать точность.
- Точные числа называются `NUMERIC(M, D)` (как `DECIMAL` в MySQL). Есть и тип `MONEY`: он выводит число со знаком валюты по настройкам базы.
- Текущее время по умолчанию: `now()`, а не `CURRENT_TIMESTAMP`.

```sql
-- не запускается: PostgreSQL
CREATE TYPE "swipe_type" AS ENUM ('enter', 'exit', 'deposit');
CREATE TABLE "swipes" (
    "id" SERIAL,
    "card_id" INT,
    "station_id" INT,
    "type" "swipe_type" NOT NULL,
    "datetime" TIMESTAMP NOT NULL DEFAULT now(),
    "amount" NUMERIC(5, 2) NOT NULL CHECK("amount" != 0),
    PRIMARY KEY("id"),
    FOREIGN KEY("card_id") REFERENCES "cards"("id"),
    FOREIGN KEY("station_id") REFERENCES "stations"("id")
);
```

Сведём разницу в одну таблицу. В последнем столбце то, что мы запускали в DuckDB:

| Что | SQLite | MySQL | PostgreSQL | DuckDB |
|---|---|---|---|---|
| Автоматическая нумерация | сам для `INTEGER PRIMARY KEY` | `AUTO_INCREMENT` | `SERIAL` | `SEQUENCE` и `nextval` |
| Список значений | `CHECK(... IN ...)` | `ENUM` в столбце | `CREATE TYPE ... AS ENUM` | `CREATE TYPE ... AS ENUM` |
| Точные числа | `NUMERIC` | `DECIMAL(M, D)` | `NUMERIC(M, D)` | `DECIMAL(M, D)` |
| Дата и время | `NUMERIC` | `DATETIME` | `TIMESTAMP` | `TIMESTAMP` |
| Время по умолчанию | `CURRENT_TIMESTAMP` | `CURRENT_TIMESTAMP` | `now()` | `current_timestamp` |
| Кавычки у имён | `"..."` | `` `...` `` | `"..."` | `"..."` |

## Репликация

▶ [1:29:04](https://youtu.be/jXbXGkgT2Xg?t=5344)

### Когда один сервер не справляется

Представим приложение. Сначала пользователи читают из базы 100 раз в минуту и пишут 50 раз. Потом нагрузка растёт в 10 раз, ещё в 10, ещё в 10. В итоге получается 100 000 чтений и 50 000 записей в минуту. Один сервер начинает замедляться: каждый запрос занимает время, и когда их очень много, время складывается.

Что можно сделать:

1. **Оптимизировать запросы.** Добавить индексы (`index`), переписать запросы — как в [прошлой лекции](/lecture-summaries/data/harvard-cs50-sql/05-optimizing/).
2. **Вертикальное масштабирование** (`vertical scaling`): сделать единственный сервер мощнее. Больше процессоров, больше памяти.
3. **Горизонтальное масштабирование** (`horizontal scaling`): добавить серверы и распределить нагрузку между ними.

Вертикальный путь прост, но у мощности сервера есть предел и цена. Горизонтальный путь сложнее, зато серверы можно добавлять и дальше.

### Что такое репликация

Репликация — это копии базы на нескольких серверах. Идея знакомая: как резервная копия ваших файлов. Но с ней есть трудности. Серверам надо договориться, у кого самые свежие данные и кто главный. Поэтому есть три модели:

- **один ведущий** (`single-leader`): один сервер принимает все записи;
- **несколько ведущих** (`multi-leader`): записи принимают несколько серверов. Сложнее: серверы могут принять разные изменения одних данных;
- **без ведущего** (`leaderless`): главного нет совсем.

Лекция разбирает первую модель. Она самая простая, и она встроена в MySQL.

### Один ведущий, несколько ведомых

В этой модели есть ведущий сервер (`leader`) и ведомые серверы (`follower`). Пример с соцсетью: пользователь загружает фото профиля.

- **Запись** идёт только на ведущий сервер. Он принимает все вставки, обновления и удаления, и по определению у него самые свежие данные.
- Ведущий **пересылает** изменение ведомому, и тот его применяет. Теперь копия есть в двух местах.
- **Чтение** можно направить на любой сервер. Если пользователь запросил чужое фото, его можно отдать ведомым, и нагрузка делится.

Ведомый, с которого только читают, называется `read replica` (реплика только для чтения). Писать в него нельзя: все записи идут через ведущего.

> **Пояснение:** в хранилищах данных то же самое: основная база принимает запись, а BI-инструменты читают из реплики, чтобы тяжёлые отчёты не тормозили рабочие запросы.

### Синхронно или асинхронно

Остаётся вопрос: как ведущий общается с ведомым? Есть два способа.

**Синхронная репликация** (`synchronous replication`). Ведущий записал данные, отправил копию ведомому и ждёт подтверждения. Только после него отвечает клиенту. Плюс: данные точно лежат на обоих серверах. Минус: клиент ждёт дольше. Так делают там, где потеря данных недопустима: в финансах и медицине.

**Асинхронная репликация** (`asynchronous replication`). Ведущий записал данные и сразу отвечает клиенту. Копию ведомому он отправляет в фоне и не ждёт. Плюс: быстрее. Минус: ведущий уже сказал «всё хорошо», а ведомый мог ещё не получить данные или не смог их применить. Для соцсети потерянный пост не катастрофа, для банка — катастрофа.

![Синхронная репликация: клиент ждёт ответ ведомого, асинхронная: ответ сразу](/assets/harvard-cs50-sql/lec06-replication.png)

Как читать схему: верхний ряд — синхронный случай, нижний — асинхронный. В верхнем ответ клиенту идёт в самом конце. В нижнем — сразу после записи на ведущем, а копия ведомому идёт отдельно (пунктир).

Проверим числа в маленькой модели. Сервер — это отдельная база DuckDB. Один переход по сети стоит 10 условных миллисекунд, запись строки — 5.

```python
# Репликация с одним ведущим сервером: синхронная и асинхронная (модель, время условное)
import duckdb

HOP = 10    # условных мс на один переход по сети
APPLY = 5   # условных мс на запись строки


class Server:
    def __init__(self):
        self.con = duckdb.connect()
        self.con.execute("CREATE TABLE photos (user_name VARCHAR PRIMARY KEY, photo VARCHAR)")

    def write(self, user, photo):
        self.con.execute("INSERT OR REPLACE INTO photos VALUES (?, ?)", [user, photo])

    def read(self, user):
        row = self.con.execute("SELECT photo FROM photos WHERE user_name = ?", [user]).fetchone()
        return row[0] if row else None


class Cluster:
    def __init__(self, mode):
        self.mode, self.leader, self.follower, self.queue = mode, Server(), Server(), []

    def write(self, user, photo):
        """Пишет на ведущий сервер. Возвращает время до ответа клиенту."""
        self.leader.write(user, photo)
        elapsed = HOP + APPLY                      # клиент -> ведущий, запись
        if self.mode == "sync":
            self.follower.write(user, photo)
            elapsed += HOP + APPLY + HOP           # ведущий -> ведомый, запись, ответ ведомого
        else:
            self.queue.append((user, photo))       # ведомый получит позже
        return elapsed + HOP                       # ответ клиенту

    def replicate(self):
        for user, photo in self.queue:
            self.follower.write(user, photo)
        self.queue.clear()


for mode in ["sync", "async"]:
    cluster = Cluster(mode)
    ms = cluster.write("carter", "photo-v2")
    print(f"{mode:5} ответ клиенту через {ms} мс, ведомый видит: {cluster.follower.read('carter')}")
    if mode == "async":
        cluster.replicate()
        print(f"{mode:5} после репликации ведомый видит: {cluster.follower.read('carter')}")

# Ведущий сервер упал, пока запись ещё лежала в очереди
cluster = Cluster("async")
cluster.write("carter", "photo-v3")
print("ведущий упал до репликации; на ведомом:", cluster.follower.read("carter"))
```

```text
sync  ответ клиенту через 50 мс, ведомый видит: photo-v2
async ответ клиенту через 25 мс, ведомый видит: None
async после репликации ведомый видит: photo-v2
ведущий упал до репликации; на ведомом: None
```

Вывод такой. Синхронный ответ идёт 50 мс, асинхронный — 25 мс. Но в асинхронном режиме у ведомого есть окно, когда он ещё не знает про запись. Если читать из ведомого именно в это время, вы получите старые данные. Если ведущий упадёт в это окно, запись потеряна. Этот пример — наша модель, а не код реальной репликации в MySQL.

Какой режим брать, решаете вы по задаче. Лектор не даёт готового ответа: это компромисс между скоростью и надёжностью.

## Sharding

▶ [1:42:56](https://youtu.be/jXbXGkgT2Xg?t=6176)

Репликация копирует всю базу на каждый сервер. Но если данных так много (сотни гигабайт, терабайты), что они не помещаются на одном сервере, копии не помогают: каждая копия так же не влезет. Тогда данные делят. `Sharding` — это деление таблицы на части, и каждую часть хранит свой сервер. Часть называется `shard`.

Как делить:

- **По значению.** Имена на буквы A–I на первый сервер, J–R на второй, S–Z на третий.
- **По диапазону ключа.** При 3000 строках: ключи 1–1000 на первый сервер, 1001–2000 на второй, 2001–3000 на третий.

После деления на каждом сервере данных меньше, и каждый справляется легче. Но способ деления надо выбирать внимательно. Есть две опасности.

**`hotspot`** (сервер с перегрузкой). Если один сервер получает намного больше запросов, он перегружен. Получается та же проблема, от которой защищались, только на одном сервере. Например, большинство запросов идёт к строкам 1001–2000.

**Единая точка отказа** (`single point of failure`). Если сервер упал и копий его части нет, эти данные недоступны совсем. Поэтому `sharding` часто сочетают с репликацией: у каждого `shard` свои копии.

![Таблица users делится между тремя серверами. Сервер 2 перегружен, его падение делает часть данных недоступной](/assets/harvard-cs50-sql/lec06-sharding.png)

Как читать схему: таблица делится на три части. Красный сервер получает 70% запросов: это `hotspot`. Если он упадёт, а копий нет, тысяча строк пропадёт из доступа.

Смоделируем это. Три базы DuckDB, 3000 строк. Нагрузка: 70% запросов идёт на ключи 1001–2000. Для сравнения разделим те же запросы по остатку `id % 3`.

```python
# Деление таблицы между тремя серверами: по диапазону ключа и по первой букве имени
import random
import duckdb

shards = [duckdb.connect() for _ in range(3)]
for con in shards:
    con.execute("CREATE TABLE users (id INTEGER, name VARCHAR)")

# 3000 строк: ключи 1..3000 идут на сервер 0, 1 или 2 по диапазону
for user_id in range(1, 3001):
    shard = (user_id - 1) // 1000
    shards[shard].execute("INSERT INTO users VALUES (?, ?)", [user_id, f"user{user_id}"])
print("строк на серверах:", [c.sql("SELECT count(*) FROM users").fetchone()[0] for c in shards])

# Нагрузка: 70% запросов попадает в ключи 1001..2000
rng = random.Random(7)
requests = [rng.randint(1001, 2000) if rng.random() < 0.7 else rng.randint(1, 3000) for _ in range(3000)]
load = [0, 0, 0]
for user_id in requests:
    load[(user_id - 1) // 1000] += 1
print("запросов на серверах:", load, "<- hotspot: сервер 1")

# Тот же набор запросов, но ключ делится по остатку: id % 3
load_mod = [0, 0, 0]
for user_id in requests:
    load_mod[user_id % 3] += 1
print("запросов при id % 3: ", load_mod)

# Шардинг по первой букве имени
def letter_shard(name):
    first = name[0].upper()
    return 0 if first <= "I" else 1 if first <= "R" else 2

names = ["Alice", "Bob", "Carol", "Heidi", "Ivan", "John", "Mallory", "Oscar", "Peggy", "Rita", "Sam", "Trent", "Zoe"]
print("по буквам:", {n: letter_shard(n) for n in names})

# Один сервер упал, а копий нет: строки 1001..2000 недоступны
alive = [0, 2]
available = sum(shards[i].sql("SELECT count(*) FROM users").fetchone()[0] for i in alive)
print(f"сервер 1 упал: доступно {available} из 3000 строк")
```

```text
строк на серверах: [1000, 1000, 1000]
запросов на серверах: [314, 2388, 298] <- hotspot: сервер 1
запросов при id % 3:  [1025, 977, 998]
по буквам: {'Alice': 0, 'Bob': 0, 'Carol': 0, 'Heidi': 0, 'Ivan': 0, 'John': 1, 'Mallory': 1, 'Oscar': 1, 'Peggy': 1, 'Rita': 1, 'Sam': 2, 'Trent': 2, 'Zoe': 2}
сервер 1 упал: доступно 2000 из 3000 строк
```

Строк на каждом сервере поровну, а запросов нет: на второй сервер пришло 2388 из 3000. Когда ключ делят по остатку, нагрузка выравнивается: около тысячи на сервер. Так что хорошее деление по объёму данных ещё не значит хорошее деление по нагрузке. Правильный способ деления зависит от того, как к данным обращаются. Выровнять нагрузку можно, но цена такая: соседние ключи теперь лежат на разных серверах.

## Управление доступом

▶ [1:46:04](https://youtu.be/jXbXGkgT2Xg?t=6364)

В серверных базах есть пользователи, и каждому можно дать только нужные права. Это управление доступом (`access control`).

Администратора `root` мы уже видели. Создадим обычного пользователя и войдём под ним:

```sql
-- не запускается: в DuckDB нет пользователей и GRANT, это команды MySQL
CREATE USER 'carter' IDENTIFIED BY 'password';
-- в терминале: mysql -u carter -h 127.0.0.1 -P 3306 -p
```

Пароль `password` — один из самых популярных, и лектор прямо просит его не использовать. У нового пользователя почти нет прав: `SHOW DATABASES` показывает ему только несколько служебных баз.

Права выдаёт администратор. Для этого есть две команды:

- `GRANT` — выдать привилегию (`privilege`): `SELECT`, `INSERT`, `UPDATE`, `DELETE`, `CREATE` и другие, а также `ALL` — всё сразу;
- `REVOKE` — забрать привилегию назад.

Пример: база `rideshare` (такси-сервис из лекции о представлениях). В таблице `rides` есть столбец `rider` с именами пассажиров. Это личные данные (`PII`, персональные данные). Для анализа мы сделали представление `analysis` без этого столбца. Теперь разрешаем Carter читать только его:

```sql
-- не запускается: MySQL
GRANT SELECT ON `rideshare`.`analysis` TO 'carter';
-- отозвать: REVOKE SELECT ON `rideshare`.`analysis` FROM 'carter';
```

После `GRANT` Carter видит базу `rideshare`, в ней представление `analysis`, и читает его. А `SELECT * FROM rides` отвечает отказом: у него нет прав на таблицу. Так конфиденциальные данные закрыты, а аналитик работает с безопасной частью.

Несколько привилегий перечисляют через запятую: `GRANT SELECT, INSERT ...`. Есть и `GRANT ALL ON *.* TO ...` (всё на всех базах), но в рабочей системе лектор советует выдавать мелко: ровно то, что нужно.

В DuckDB пользователей нет, но сам приём «показать не таблицу, а представление» работает. Без `GRANT` он защищает только от случайной ошибки, а не от злого умысла.

```sql
CREATE TABLE rides (id INTEGER, rider VARCHAR, origin VARCHAR, destination VARCHAR);
INSERT INTO rides VALUES (1, 'Alice', 'Harvard', 'MIT'), (2, 'Bob', 'Kendall', 'Fenway');
CREATE VIEW analysis AS SELECT id, origin, destination FROM rides;
SELECT * FROM analysis;
```

```text
┌───────┬─────────┬─────────────┐
│  id   │ origin  │ destination │
│ int32 │ varchar │   varchar   │
├───────┼─────────┼─────────────┤
│     1 │ Harvard │ MIT         │
│     2 │ Kendall │ Fenway      │
└───────┴─────────┴─────────────┘
```

> **Пояснение:** в облачных хранилищах данных (Snowflake, BigQuery) то же делают через роли: роль аналитика получает `SELECT` на представление, а не на сырую таблицу.

## SQL injection

▶ [1:54:27](https://youtu.be/jXbXGkgT2Xg?t=6867)

Пароли и права защищают от посторонних пользователей. Но если приложение выходит в интернет, нужно ещё защититься от `SQL injection`. Это атака: человек вводит в поле формы не данные, а кусок SQL-кода. Приложение вставляет ввод в текст запроса, и код выполняется.

**Пример 1: вход.** Приложение проверяет логин так: `SELECT id FROM users WHERE username = '...' AND password = '...'`. Если запрос вернул `id`, пользователь входит. Честный человек вводит свой пароль, а злоумышленник вводит в поле пароля `' OR 1=1 --`. Получается условие `... AND password = '' OR 1=1 --'`. Сравнение `1 = 1` всегда верно, поэтому вход проходит без пароля. Знак `--` начинает комментарий и отсекает остаток запроса.

**Пример 2: банк.** Запрос `SELECT balance FROM accounts WHERE id = <номер счёта>`. Что можно дописать вместо номера?

- `OR 1=1` — условие всегда верно, вернутся все строки;
- комментарий `--` — он отбрасывает часть запроса;
- `UNION SELECT ...` — присоединяет второй запрос, и в ответ попадают данные, которые вы не просили.

Лектор показывает третий вариант на таблице `accounts`: вводит `1 UNION SELECT * FROM accounts` и получает балансы и имена всех клиентов, а не только свой.

Мы повторим обе атаки в DuckDB. Первая часть кода склеивает запрос из строки (так делать нельзя). Вторая передаёт те же вводы параметрами (`?`).

```python
# SQL injection на DuckDB: плохой запрос из строки и безопасный запрос с параметром
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, name VARCHAR, balance DECIMAL(10, 2))")
con.execute("INSERT INTO accounts VALUES (1, 'Alice', 100.00), (2, 'Bob', 250.50), (3, 'Carol', 75.25)")
con.execute("CREATE TABLE users (id INTEGER, username VARCHAR, password VARCHAR)")
con.execute("INSERT INTO users VALUES (1, 'carter', 'password'), (2, 'alice', 'secret')")

# 1. Баланс по номеру счёта
user_input = "1 UNION SELECT name, balance FROM accounts"
bad = f"SELECT name, balance FROM accounts WHERE id = {user_input}"
print("запрос:", bad)
print("получили:", sorted(con.sql(bad).fetchall()))

try:
    con.execute("SELECT name, balance FROM accounts WHERE id = ?", [user_input])
except duckdb.Error as e:
    print("с параметром:", str(e).splitlines()[0])
print("с параметром 1:", con.execute("SELECT name, balance FROM accounts WHERE id = ?", [1]).fetchall())

# 2. Вход: пароль не знаем, дописываем OR 1=1
password = "' OR 1=1 --"
bad = f"SELECT id FROM users WHERE username = 'carter' AND password = '{password}'"
print("запрос:", bad)
print("вход без пароля вернул id:", con.sql(bad).fetchall())
good = con.execute("SELECT id FROM users WHERE username = ? AND password = ?", ["carter", password]).fetchall()
print("с параметрами вернул:", good)
```

```text
запрос: SELECT name, balance FROM accounts WHERE id = 1 UNION SELECT name, balance FROM accounts
получили: [('Alice', Decimal('100.00')), ('Bob', Decimal('250.50')), ('Carol', Decimal('75.25'))]
с параметром: Conversion Error: Could not convert string '1 UNION SELECT name, balance FROM accounts' to INT32
с параметром 1: [('Alice', Decimal('100.00'))]
запрос: SELECT id FROM users WHERE username = 'carter' AND password = '' OR 1=1 --'
вход без пароля вернул id: [(1,), (2,)]
с параметрами вернул: []
```

Обратите внимание на последнюю атаку: она вернула не одного пользователя, а обоих. Условие `OR 1=1` сделало верной каждую строку. Корень проблемы один: ввод пользователя стал частью текста запроса.

![SQL injection: ввод склеен с запросом и выполняется как код. Подготовленный запрос: ввод остаётся значением](/assets/harvard-cs50-sql/lec06-injection.png)

Как читать схему: в верхнем ряду ввод смешивается с запросом, и `DBMS` выполняет весь текст. В нижнем запрос и значение идут отдельно, и значение остаётся данными.

## Подготовленные запросы

▶ [2:01:59](https://youtu.be/jXbXGkgT2Xg?t=7319)

Защита — подготовленный запрос (`prepared statement`). Это запрос с «пустым местом», в которое потом подставляют значение. Место обозначают вопросительным знаком `?`. База сначала разбирает запрос, а значение получает отдельно и всегда считает данными, а не кодом.

В MySQL это три шага: `PREPARE` (подготовить запрос и дать ему имя), `SET @id = 1` (положить ввод пользователя в переменную: `@` — признак переменной MySQL) и `EXECUTE ... USING @id` (выполнить).

```sql
-- не запускается: MySQL
PREPARE `balance_check` FROM 'SELECT * FROM `accounts` WHERE `id` = ?';
SET @id = 1;
EXECUTE `balance_check` USING @id;

-- попытка атаки:
SET @id = '1 UNION SELECT * FROM `accounts`';
EXECUTE `balance_check` USING @id;   -- вернёт только счёт 1
```

В демонстрации лектора при втором запуске вернулся только счёт Alice. База экранирует (`escaping`) ввод: всё, что похоже на SQL, не выполняется как код, а остаётся частью значения.

**Вопрос из зала:** это то же самое, почему нельзя собирать SQL f-строкой в Python? Ответ лектора: да. Форматирование строк подставляет любой текст, и это та же уязвимость. Нужно использовать подготовленные запросы.

В DuckDB тоже есть `PREPARE` и `EXECUTE`:

```sql
CREATE TABLE accounts (id INTEGER PRIMARY KEY, name VARCHAR, balance DECIMAL(10, 2));
INSERT INTO accounts VALUES (1, 'Alice', 100.00), (2, 'Bob', 250.50);
PREPARE balance_check AS SELECT name, balance FROM accounts WHERE id = ?;
EXECUTE balance_check(1);
EXECUTE balance_check(2);
```

```text
┌─────────┬───────────────┐
│  name   │    balance    │
│ varchar │ decimal(10,2) │
├─────────┼───────────────┤
│ Alice   │        100.00 │
└─────────┴───────────────┘
┌─────────┬───────────────┐
│  name   │    balance    │
│ varchar │ decimal(10,2) │
├─────────┼───────────────┤
│ Bob     │        250.50 │
└─────────┴───────────────┘
```

В Python вы чаще всего используете параметры `?` в `con.execute(sql, [значения])`, как в коде выше. В коде выше DuckDB ответил ошибкой на строку `1 UNION ...`: он принял её целиком как одно значение, а здесь нужно число.

Два предупреждения от нас. Первое: `?` защищает только значения. Имя таблицы или столбца через `?` подставить нельзя, их выбирайте из своего фиксированного списка, а не из ввода пользователя. Второе: библиотеки `ORM` (библиотека, которая связывает таблицы с объектами) обычно делают подготовленные запросы сами, но это не повод вставлять ввод в «сырой» SQL.

**Что дальше.** Лектор заканчивает курс обзором пройденного: запросы к одной таблице, связи (`relationship`) между таблицами, проектирование, запись данных, представления, индексы, а сегодня — рост до многих пользователей.

## Итоги лекции

- Масштабируемость — это способность приложения справляться и с малой, и с большой нагрузкой, включая скачки.
- MySQL и PostgreSQL — серверные базы: у них есть пользователи, права, больше типов данных и средства роста.
- Типы MySQL точнее SQLite: пять размеров целых, `CHAR`/`VARCHAR`/`TEXT`, `ENUM`, настоящие типы дат и `DECIMAL(M, D)` для точных сумм.
- `AUTO_INCREMENT` в MySQL и `SERIAL` в PostgreSQL заменяют автоматические ключи SQLite. Деньги хранят в `DECIMAL` или `NUMERIC`, а не в `FLOAT`.
- Хранимая процедура объединяет несколько SQL-команд под одним именем и принимает параметры. В DuckDB её роль выполняют макросы и функции в Python.
- Базу можно масштабировать вертикально (мощнее сервер) и горизонтально (больше серверов). Горизонтально растут через репликацию и `sharding`.
- Репликация с одним ведущим: запись только на ведущий сервер, чтение с любого. Синхронная надёжнее, асинхронная быстрее.
- `Sharding` делит данные между серверами. Опасны `hotspot` и единая точка отказа, поэтому его сочетают с репликацией.
- `GRANT` и `REVOKE` выдают и забирают права. Выдавайте минимум нужного.
- `SQL injection` случается, когда ввод пользователя склеивают с запросом. Защита: подготовленные запросы и параметры `?`.

## Ключевые термины

| Термин | English | Значение |
|---|---|---|
| масштабируемость | `scalability` | Способность приложения справляться с растущей и скачущей нагрузкой |
| серверная база | `database server` | СУБД на отдельном компьютере, к которой подключаются по сети |
| вертикальное масштабирование | `vertical scaling` | Сделать один сервер мощнее |
| горизонтальное масштабирование | `horizontal scaling` | Добавить серверы и разделить нагрузку |
| репликация | `replication` | Копии данных на нескольких серверах |
| ведущий сервер | `leader` | Сервер, который принимает все записи |
| ведомый сервер | `follower` | Сервер, который получает изменения от ведущего |
| `read replica` | `read replica` | Ведомый сервер, с которого только читают |
| синхронная репликация | `synchronous replication` | Ведущий ждёт подтверждения ведомого и только потом отвечает |
| асинхронная репликация | `asynchronous replication` | Ведущий отвечает сразу, копия уходит позже |
| `sharding` | `sharding` | Каждый сервер хранит свою часть таблицы |
| `hotspot` | `hotspot` | Сервер, на который приходит заметно больше запросов |
| единая точка отказа | `single point of failure` | Часть системы, без которой не работает всё |
| хранимая процедура | `stored procedure` | Код в базе, который вызывают по имени |
| управление доступом | `access control` | Кто и какие операции может выполнять |
| привилегия | `privilege` | Право на действие: `SELECT`, `INSERT` и другие. Выдают `GRANT`, забирают `REVOKE` |
| `SQL injection` | `SQL injection` | Атака: ввод пользователя становится частью запроса |
| подготовленный запрос | `prepared statement` | Запрос с местом `?`, значение подставляется отдельно |

## Что это значит на практике

- Если отчёты тормозят основную базу, вынесите чтение на реплику. Помните, что асинхронная реплика отстаёт.
- Деньги и точные величины храните в `DECIMAL`. Для `DOUBLE` сравнение на равенство опасно.
- Выбирайте самый маленький целый тип, но с запасом на рост. Ключи, которых будут миллиарды, храните в `BIGINT`.
- Не склеивайте SQL из строк. Используйте параметры во всех языках: Python, Java, JavaScript.
- Давайте пользователям и сервисам минимум прав. Аналитикам открывайте представление без личных данных.
- Прежде чем делить таблицу на `shard`, подумайте, как к ней обращаются. Равные объёмы данных не дают равной нагрузки.
- Список значений, который растёт, лучше хранить в отдельной таблице, а не в `ENUM`.

## Практика

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Задания 1 и 2 — на SQL, задание 3 — на Python (`pip install duckdb`).

### Задание 1. Точные числа

Создайте таблицу `fares` со столбцами `id INTEGER`, `amount_double DOUBLE` и `amount_exact DECIMAL(5, 2)`. Вставьте три строки, в каждой по `0.1` в оба столбца. Проверьте, равна ли сумма `0.3` для каждого столбца. Ожидаемый результат: для `DOUBLE` — `false`, для `DECIMAL` — `true`.

<details>
<summary>Решение</summary>

```sql
CREATE TABLE fares (id INTEGER, amount_double DOUBLE, amount_exact DECIMAL(5, 2));
INSERT INTO fares SELECT i, 0.1, 0.1 FROM range(1, 4) t(i);
SELECT sum(amount_double) = 0.3 AS double_equals, sum(amount_exact) = 0.3 AS exact_equals FROM fares;
```

```text
┌───────────────┬──────────────┐
│ double_equals │ exact_equals │
│    boolean    │   boolean    │
├───────────────┼──────────────┤
│ false         │ true         │
└───────────────┴──────────────┘
```

Сумма трёх `0.1` в `DOUBLE` чуть отличается от `0.3`, а `DECIMAL` складывает точно.

</details>

### Задание 2. Макрос и подготовленный запрос

Создайте таблицу `paintings(id, title, deleted)` с тремя строками: `(1, 'Dawn', 0)`, `(2, 'Landscape', 1)`, `(3, 'Flowers', 1)`. Напишите табличный макрос `deleted_paintings()`, который возвращает удалённые картины. Затем подготовьте запрос `by_id`, который возвращает `title` и `deleted` по `id`, и выполните его для `3`. Ожидаемый результат: макрос возвращает `Landscape` и `Flowers`, запрос — `Flowers` и `1`.

<details>
<summary>Решение</summary>

```sql
CREATE TABLE paintings (id INTEGER PRIMARY KEY, title VARCHAR, deleted TINYINT DEFAULT 0);
INSERT INTO paintings VALUES (1, 'Dawn', 0), (2, 'Landscape', 1), (3, 'Flowers', 1);
CREATE MACRO deleted_paintings() AS TABLE SELECT id, title FROM paintings WHERE deleted = 1;
SELECT * FROM deleted_paintings();
PREPARE by_id AS SELECT title, deleted FROM paintings WHERE id = ?;
EXECUTE by_id(3);
```

```text
┌───────┬───────────┐
│  id   │   title   │
│ int32 │  varchar  │
├───────┼───────────┤
│     2 │ Landscape │
│     3 │ Flowers   │
└───────┴───────────┘
┌─────────┬─────────┐
│  title  │ deleted │
│ varchar │  int8   │
├─────────┼─────────┤
│ Flowers │       1 │
└─────────┴─────────┘
```

Макрос — это именованный `SELECT`, а `?` в `PREPARE` — место для значения.

</details>

### Задание 3. Безопасный вход (Python)

Создайте таблицу `users(id, username, password)` с двумя пользователями: `(1, 'carter', 'password')` и `(2, 'alice', 'secret')`. Напишите функцию `login(username, password)`, которая возвращает `id` или `None` и использует параметры `?`, а не f-строки. Проверьте четыре вызова. Ожидаемый вывод по строкам: `1`, `None`, `None`, `2`.

<details>
<summary>Решение</summary>

```python
# Задание 3: безопасная функция входа
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE users (id INTEGER, username VARCHAR, password VARCHAR)")
con.execute("INSERT INTO users VALUES (1, 'carter', 'password'), (2, 'alice', 'secret')")


def login(username, password):
    """Возвращает id пользователя или None."""
    row = con.execute(
        "SELECT id FROM users WHERE username = ? AND password = ?", [username, password]
    ).fetchone()
    return row[0] if row else None


print(login("carter", "password"))
print(login("carter", "' OR 1=1 --"))
print(login("carter' --", "anything"))
print(login("alice", "secret"))
```

```text
1
None
None
2
```

Обе попытки атаки вернули `None`: ввод остался значением и не совпал ни с одним паролем и именем.

</details>

## Вопросы для самопроверки

1. Почему для суммы в `swipes` берут `DECIMAL(5, 2)`, а не `FLOAT`?

   <details><summary>Ответ</summary>

   `FLOAT` и `DOUBLE` хранят числа неточно: `0.1 + 0.2` не равно `0.3`. `DECIMAL(5, 2)` хранит ровно пять цифр, две из них после запятой, и считает точно. Для денег это важно, ошибки накапливаются при суммировании.

   </details>

2. В чём разница между вертикальным и горизонтальным масштабированием? Когда какой путь выбрать?

   <details><summary>Ответ</summary>

   Вертикальное — один сервер мощнее. Это проще, но у мощности есть предел и цена. Горизонтальное — больше серверов. Оно сложнее (репликация, `sharding`), но растёт дальше. Сначала обычно оптимизируют запросы, потом усиливают сервер, потом добавляют серверы.

   </details>

3. Почему в схеме «один ведущий» записи идут только на ведущий сервер, а читать можно с любого?

   <details><summary>Ответ</summary>

   У ведущего самые свежие данные, и только он принимает изменения, поэтому серверы не расходятся. Копии у ведомых одинаковые (с небольшим запозданием), поэтому читать можно с любого, и это делит нагрузку.

   </details>

4. Когда стоит выбрать синхронную репликацию, а когда асинхронную?

   <details><summary>Ответ</summary>

   Синхронную — когда нельзя потерять данные (финансы, медицина): ведущий ждёт подтверждения ведомого. Асинхронную — когда важнее скорость, а редкая потеря допустима (соцсети): ведущий отвечает сразу, но ведомый может отстать, и запись потеряется, если ведущий упадёт.

   </details>

5. Почему равные объёмы данных на серверах не гарантируют равной нагрузки? Что такое `hotspot`?

   <details><summary>Ответ</summary>

   Нагрузка зависит от запросов, а не от объёма. Если большинство запросов идёт к одному диапазону ключей, этот сервер перегружен: это `hotspot`. В нашей модели на втором сервере было 2388 запросов из 3000 при ровных 1000 строках на каждом.

   </details>

6. Почему подготовленный запрос защищает от `SQL injection`, а f-строка нет?

   <details><summary>Ответ</summary>

   В f-строке ввод становится частью текста запроса, и `DBMS` выполняет его как код. В подготовленном запросе структура запроса фиксирована, а значение передаётся отдельно и остаётся данными, даже если выглядит как SQL.

   </details>

Предыдущая: [Оптимизация: индексы, транзакции и блокировки](/lecture-summaries/data/harvard-cs50-sql/05-optimizing/). Следующей лекции нет: это последняя лекция курса.
