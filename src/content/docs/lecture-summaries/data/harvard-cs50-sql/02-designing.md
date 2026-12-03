---
title: "CS50 SQL, лекция 2: Проектирование схемы: нормализация, типы, ограничения"
head:
  - tag: title
    content: "Проектирование схемы базы данных: CS50 SQL | Инжиниринг Данных"
description: "Конспект лекции 2 курса CS50 SQL (Harvard) на русском: нормализация, CREATE TABLE, типы данных, ключи, ограничения и ALTER TABLE на DuckDB."
sidebar:
  order: 2
  label: "2. Проектирование схемы: нормализация, типы, ограничения"
tags:
  - lectures
  - sql
---

**Главная мысль:** схема (`schema`) — это план базы данных. Она говорит, какие таблицы (`table`) есть в базе, какие столбцы (`column`) в каждой таблице, данные какого типа лежат в столбцах и какие правила база проверяет сама. Сначала данные делят по сущностям (`entity`): это нормализация (`normalization`). Потом выбирают типы и добавляют ключи и ограничения (`constraint`). Тогда в базу не попадают дубли и мусор.

🎬 [Видео лекции](https://www.youtube.com/watch?v=QzRW6bfv3Fo) (1 ч 21 мин) · [Слайды и заметки](https://cs50.harvard.edu/sql/notes/2/) · Лектор: Carter Zenke

## О чём лекция

Раньше мы только читали готовые таблицы. В [прошлой лекции](/lecture-summaries/data/harvard-cs50-sql/01-relating/) мы узнали про связи (`relationship`) между таблицами, ключи и соединение таблиц (`JOIN`). Теперь вопрос другой: как построить свою базу с самого начала, чтобы она не ломалась? Лектор отвечает на примере метро Бостона.

Главные темы:

- как посмотреть схему готовой базы;
- нормализация: как разрезать «плоскую» таблицу на сущности;
- `CREATE TABLE`: создаём таблицы и столбцы;
- типы данных (`data type`): как хранить числа, текст и деньги;
- ограничения таблицы: первичный ключ (`primary key`) и внешний ключ (`foreign key`);
- ограничения столбца: `NOT NULL`, `UNIQUE`, `CHECK`, `DEFAULT`;
- `DROP TABLE` и `ALTER TABLE`: как менять схему потом.

> **Пояснение:** лектор работает в SQLite. Мы повторяем всё в DuckDB: он ставится одной командой, а в Python это пакет `duckdb`. Где SQLite и DuckDB ведут себя по-разному, мы пишем об этом прямо. Типы данных и ограничения в DuckDB строже, и это хорошо для учёбы.

![Шаги проектирования схемы: нормализация, CREATE TABLE, типы, ключи, ограничения столбцов, ALTER TABLE](/assets/harvard-cs50-sql/lec02-map.png)

Диаграмма читается слева направо. Это порядок лекции и порядок работы над реальной схемой. К каждому шагу можно вернуться и поправить его: поэтому последний шаг — `ALTER TABLE`.

## Как увидеть схему готовой базы

▶ [00:17](https://youtu.be/QzRW6bfv3Fo?t=17)

Лектор открывает базу `longlist.db` с книгами Международной Букеровской премии из лекций 0 и 1. Раньше мы делали по ней запросы (`query`) `SELECT`. Но таблицы когда-то кто-то создал. Команда `CREATE TABLE` хранится в самой базе, и её можно показать.

В SQLite для этого есть команда `.schema`. Она показывает тексты всех команд `CREATE TABLE`. Мы видим столбцы (`isbn`, `title`, `author`...) и тип каждого: текст, целое или дробное число. `.schema books` показывает одну таблицу. Это команда программы `sqlite3`, а не ключевое слово `SQL` (язык запросов к базам данных).

В DuckDB тот же текст лежит в служебной таблице `duckdb_tables()`. Как его достать, мы увидим ниже, в разделе про `CREATE TABLE`.

Схема — это то, что нужно знать о базе, прежде чем писать запросы. Данные лежат в строках (`row`), а схема описывает, какими эти строки могут быть.

## Задача: схема для метро Бостона

▶ [06:47](https://youtu.be/QzRW6bfv3Fo?t=407)

Учебная задача: описать метро Бостона в виде базы данных. Нужно решить три вещи: какие будут таблицы, какие в них столбцы и данные какого типа лежат в каждом столбце. Метро в Бостоне — одно из первых в США. Сейчас у него несколько линий (красная, зелёная, синяя, оранжевая) и много станций. Управляет им компания MBTA.

Лектор начинает с самого простого: одна таблица, где записано, кто куда зашёл. Первым пассажиром он называет Charlie. Сначала в таблице только имя и станция. Потом добавляются действие (`enter` или `exit`), плата за проезд и баланс на карте. Платы взяты из середины XX века: вход стоил 10 центов, выход 5. Баланс нужен затем, чтобы оператор знал, хватит ли человеку денег. В нашей версии суммы хранятся в центах.

| id | name | station | action | fare | balance |
|---|---|---|---|---|---|
| 1 | Charlie | Kendall/MIT | enter | 10 | 5 |
| 2 | Charlie | Jamaica Plain | exit | 5 | 0 |
| 3 | Alice | Harvard | enter | 10 | 20 |
| 4 | Alice | Park Street | exit | 5 | 15 |
| 5 | Bob | Alewife | enter | 10 | 30 |
| 6 | Bob | Park Street | exit | 10 | 20 |

Это плоская таблица (`flat table`): всё лежит в одном месте. У каждой строки уже есть первичный ключ `id`, как в прошлой лекции. Лектор спрашивает зал: что здесь плохо? Студенты называют две проблемы:

- Имена и станции повторяются. Если Charlie ездит каждый день, его имя будет в тысячах строк.
- По имени нельзя отличить двух людей. Если в метро войдёт второй Charlie, мы не узнаем, чей это проезд.

Решение студентов: дать каждому человеку свой `id` и вынести людей в отдельную таблицу. То же нужно сделать со станциями.

## Нормализация

▶ [14:04](https://youtu.be/QzRW6bfv3Fo?t=844)

**Что это.** Нормализация (`normalization`) — это разбиение одной таблицы на несколько, чтобы данные не дублировались. Каждая сущность (`entity`), то есть то, о чём мы храним данные, получает свою таблицу: люди, станции.

**Зачем.** Каждый факт хранится один раз. Это экономит место, но главное — защищает от ошибок. Допустим, имя пассажира хранится в 1000 строках. Чтобы его поменять, надо исправить 1000 строк. Если пропустить одну, в данных будет два «разных» человека.

**Как.** В науке о базах данных есть нормальные формы (`normal form`): первая, вторая, третья. Каждая следующая убирает ещё один вид повторов. Лектор советует брать их как подсказки, а не как законы, и держаться двух простых правил:

1. Каждая сущность живёт в своей таблице.
2. Новый столбец (`column`) должен описывать только эту сущность. Столбец в `riders` — только о человеке, а не о станции и не о плате.

**Пример.** Разрезаем таблицу из предыдущего раздела на три: `riders` (люди), `stations` (станции) и `visits` (визиты). Столбцы `action`, `fare` и `balance` описывают не человека и не станцию, а само событие «вход или выход». Поэтому они остаются в `visits`. Так `visits` хранит и ссылки на людей и станции, и данные события.

![Плоская таблица trips_flat превращается в таблицы riders, stations и visits](/assets/harvard-cs50-sql/lec02-normalize.png)

Стрелки слева направо показывают разбиение. Пунктир — ссылки из `visits` на `riders` и `stations`: это внешние ключи.

> **Пояснение:** если вы строили хранилища данных, то узнаёте картину. `visits` — это таблица фактов (события со своими числами), а `riders` и `stations` — справочники. Так же в звёздной схеме числа лежат в факте, а описания — в измерениях.

Проверим на Python с пакетом `duckdb`. Мы строим три таблицы из плоской и сравниваем: соединение таблиц должно собрать исходную таблицу обратно, без потерь. Потом переименовываем Charlie в Charles и смотрим, чем отличаются два подхода.

```python
# Нормализация: одна «плоская» таблица поездок превращается в три таблицы
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE trips_flat AS
SELECT * FROM (VALUES
  (1, 'Charlie', 'Kendall/MIT',   'enter', 10,  5),
  (2, 'Charlie', 'Jamaica Plain', 'exit',   5,  0),
  (3, 'Alice',   'Harvard',       'enter', 10, 20),
  (4, 'Alice',   'Park Street',   'exit',   5, 15),
  (5, 'Bob',     'Alewife',       'enter', 10, 30),
  (6, 'Bob',     'Park Street',   'exit',  10, 20)
) AS t(id, name, station, action, fare, balance)
""")

# Сущности: каждому человеку и каждой станции даём свой id
con.execute("""
CREATE TABLE riders AS
SELECT row_number() OVER (ORDER BY first_id) AS id, name
FROM (SELECT name, min(id) AS first_id FROM trips_flat GROUP BY name)
""")
con.execute("""
CREATE TABLE stations AS
SELECT row_number() OVER (ORDER BY first_id) AS id, station AS name
FROM (SELECT station, min(id) AS first_id FROM trips_flat GROUP BY station)
""")
# Связь «многие ко многим»: visits хранит только id и данные самого визита
con.execute("""
CREATE TABLE visits AS
SELECT f.id, r.id AS rider_id, s.id AS station_id, f.action, f.fare, f.balance
FROM trips_flat f
JOIN riders r ON r.name = f.name
JOIN stations s ON s.name = f.station
""")

print("riders:  ", con.execute("SELECT * FROM riders ORDER BY id").fetchall())
print("stations:", con.execute("SELECT * FROM stations ORDER BY id").fetchall())
print("visits:  ", con.execute("SELECT * FROM visits ORDER BY id LIMIT 2").fetchall(), "...")

# Проверка: JOIN собирает исходную таблицу обратно, ничего не потеряно
lost = con.execute("""
SELECT count(*) FROM (
  SELECT id, name, station, action, fare, balance FROM trips_flat
  EXCEPT
  SELECT v.id, r.name, s.name, v.action, v.fare, v.balance
  FROM visits v JOIN riders r ON r.id = v.rider_id JOIN stations s ON s.id = v.station_id
)""").fetchone()[0]
print("потеряно строк после JOIN:", lost)

# Зачем это нужно: переименуем Charlie, но забудем про вторую строку
con.execute("UPDATE trips_flat SET name = 'Charles' WHERE id = 1")
print("плоская таблица, имена:", con.execute("SELECT DISTINCT name FROM trips_flat ORDER BY name").fetchall())
con.execute("UPDATE riders SET name = 'Charles' WHERE name = 'Charlie'")
print("нормализованная, имена:", con.execute("SELECT name FROM riders ORDER BY id").fetchall())
```

```text
riders:   [(1, 'Charlie'), (2, 'Alice'), (3, 'Bob')]
stations: [(1, 'Kendall/MIT'), (2, 'Jamaica Plain'), (3, 'Harvard'), (4, 'Park Street'), (5, 'Alewife')]
visits:   [(1, 1, 1, 'enter', 10, 5), (2, 1, 2, 'exit', 5, 0)] ...
потеряно строк после JOIN: 0
плоская таблица, имена: [('Alice',), ('Bob',), ('Charles',), ('Charlie',)]
нормализованная, имена: [('Charles',), ('Alice',), ('Bob',)]
```

В плоской таблице остались и Charles, и Charlie: одну строку поправили, вторую забыли. В нормализованной таблице один человек — одна строка, и правка в одном месте.

Цена нормализации: чтобы увидеть данные целиком, таблицы нужно соединять.

### Связь «многие ко многим»

Как связаны люди и станции? Человек заходит на несколько станций, а на станции бывает много людей. Это связь «многие ко многим» (`many-to-many`). Из лекции 1 мы знаем, что для неё нужна связующая таблица (`junction table`): в нашей схеме это `visits`. Каждая её строка говорит: человек с таким `id` побывал на станции с таким `id`.

Лектор рисует это на диаграмме «сущность — связь» (`ER diagram`). Читаем её так:

- у человека должна быть хотя бы одна станция: если он нигде не бывал, он не пассажир;
- у человека станций может быть много (три «вилки» у линии);
- у станции может быть ноль пассажиров, например, когда она закрыта на ремонт;
- у станции пассажиров тоже может быть много.

**Вопрос из зала:** почему нулевое число пассажиров у станции допустимо, а у пассажира нет? Ответ лектора: это решает тот, кто проектирует базу. Можно сказать, что у каждой станции должен быть хотя бы один пассажир. Такие решения называются бизнес-правилами, и о них можно спорить.

**Вопрос из зала:** не страшно ли, что в `riders` и `stations` номера 1, 2, 3 одинаковые? Нет. `id` людей и `id` станций живут в разных таблицах. Главное, чтобы мы всегда знали, в какую таблицу смотрим. В `SQL` это задаёт внешний ключ: он говорит, на какую таблицу ссылается столбец. Дальше мы покажем, как его задать.

## CREATE TABLE: создаём таблицы

▶ [20:26](https://youtu.be/QzRW6bfv3Fo?t=1226)

Команда `CREATE TABLE` создаёт новую таблицу. Лектор делает базу `mbta.db`: сначала в ней пусто, `.schema` ничего не показывает. Синтаксис такой: имя таблицы, потом в скобках список столбцов через запятую. После последнего столбца запятой нет. Если ошибиться, база покажет syntax error, и команду можно набрать заново.

Первая таблица — `riders` со столбцами `id` и `name`. Затем `stations` со столбцами `id`, `name` и `line` (линия: красная, синяя, зелёная). Третья таблица — связующая `visits` с двумя столбцами: `rider_id` и `station_id`. Если в `visits` рядом стоят `rider_id = 3` и `station_id = 5`, значит, человек 3 побывал на станции 5.

Четыре пробела перед именем столбца необязательны. Это стиль: так запрос читается легче, а при желании его можно написать и в одну строку.

В SQLite столбцам можно не указывать тип. В DuckDB это ошибка: тип обязателен. Вот как выглядит наша первая версия схемы в DuckDB, с типами `VARCHAR` (строка текста) и `INTEGER` (целое число):

```sql
CREATE TABLE riders (id INTEGER, name VARCHAR);
CREATE TABLE stations (id INTEGER, name VARCHAR, line VARCHAR);
CREATE TABLE visits (rider_id INTEGER, station_id INTEGER);
```

В DuckDB `TEXT` тоже работает: это другое имя для `VARCHAR`. Теперь посмотрим схему, как это делает `.schema`. Заодно покажем две вещи, которых нет в уроке, но они пригодятся: схему, написанную в файле, и ошибку для столбца без типа.

```python
# CREATE TABLE в DuckDB: у каждого столбца должен быть тип. Как посмотреть схему.
import duckdb

con = duckdb.connect()

try:
    con.execute("CREATE TABLE riders (id, name)")        # SQLite это разрешает
except duckdb.Error as e:
    print("без типов нельзя:", str(e).splitlines()[0])

con.execute("CREATE TABLE riders (id INTEGER, name VARCHAR)")
con.execute("CREATE TABLE stations (id INTEGER, name VARCHAR, line VARCHAR)")
con.execute("CREATE TABLE visits (rider_id INTEGER, station_id INTEGER)")

# Аналог .schema из SQLite: DuckDB хранит текст CREATE TABLE
print(con.execute("SELECT sql FROM duckdb_tables() WHERE table_name = 'stations'").fetchone()[0])

# Столбцы и типы всех таблиц
rows = con.execute("""
SELECT table_name, column_name, data_type FROM information_schema.columns
WHERE table_schema = 'main' ORDER BY table_name, ordinal_position
""").fetchall()
for table, column, dtype in rows:
    print(f"{table}.{column}: {dtype}")

# Схему удобно держать в файле schema.sql и выполнять целиком
schema = """
CREATE TABLE cards (id INTEGER);
CREATE TABLE swipes (id INTEGER, card_id INTEGER);
"""
con2 = duckdb.connect()
con2.execute(schema)           # несколько команд за один вызов
print(con2.execute("SELECT table_name FROM duckdb_tables() ORDER BY table_name").fetchall())
```

```text
без типов нельзя: Parser Error: syntax error at end of input
CREATE TABLE stations(id INTEGER, "name" VARCHAR, line VARCHAR);
riders.id: INTEGER
riders.name: VARCHAR
stations.id: INTEGER
stations.name: VARCHAR
stations.line: VARCHAR
visits.rider_id: INTEGER
visits.station_id: INTEGER
[('cards',), ('swipes',)]
```

- Текст `CREATE TABLE` лежит в `duckdb_tables()`, столбцы и типы — в `information_schema.columns`.
- DuckDB слегка меняет текст: `name` получает кавычки, потому что это служебное слово языка запросов. Кавычки не меняют смысла.
- Несколько команд можно выполнить одним вызовом. Так можно запустить весь файл схемы сразу.

### Файл схемы

Набирать `CREATE TABLE` в терминале неудобно: ошибку приходится исправлять заново. Лектор создаёт файл `schema.sql` и пишет все команды туда. У файла `.sql` есть подсветка ключевых слов. Схему меняют правкой файла и запускают заново: в SQLite командой `.read schema.sql`, в DuckDB `.read schema.sql` в консоли или `con.execute(open("schema.sql").read())` в Python. Файл схемы (`schema file`) стоит хранить в `git`, как любой код.

**Вопрос из зала:** почему `SELECT` по новым таблицам ничего не возвращает? Данных в них ещё нет. Как добавлять, менять и удалять строки, будет в [следующей лекции](/lecture-summaries/data/harvard-cs50-sql/03-writing/).

## Типы данных

▶ [27:24](https://youtu.be/QzRW6bfv3Fo?t=1644)

В хорошей схеме у каждого столбца есть тип. Тип данных (`data type`) говорит, какие значения можно положить в столбец. Лектор объясняет типы на SQLite, и у него есть своя терминология.

### Классы хранения в SQLite

В SQLite пять классов хранения (`storage class`), то есть видов значений:

| Класс | Что хранит |
|---|---|
| `NULL` (значения нет) | в ячейке ничего нет |
| `INTEGER` | целые числа: 1, 2, 3 |
| `REAL` | числа с дробью: 1.2, 2.4 |
| `TEXT` | символы и строки |
| `BLOB` | двоичные данные «как есть»: картинка, аудио, видео |

Класс хранения — это не точный тип. Под `INTEGER` лежит несколько типов: целые из 1, 2, 3, 4, 6 или 8 байт. SQLite сам выбирает размер по значению: число 3 займёт один байт, число в миллиарды — больше. Идея SQLite: программисту важно, что число целое, а сколько байт оно занимает, решает база.

В DuckDB наоборот: размер выбираете вы. Есть `TINYINT`, `SMALLINT`, `INTEGER`, `BIGINT` и другие типы. Если число не влезает, будет ошибка. Это видно в скрипте ниже.

### Как хранить деньги

Задача: в каком типе держать плату за проезд? У лектора три варианта, и у каждого есть цена.

| Вариант | Плюс | Минус |
|---|---|---|
| `INTEGER`: `10` | Числа точные, их можно складывать | Непонятно, это 10 центов или 10 долларов |
| `TEXT`: `'$0.10'` | Сразу видно сумму и валюту | Текст нельзя складывать |
| `REAL`: `0.10` | Складывается, есть дробь | Дробь в двоичном виде неточна: вместо 0,10 может лежать 0,1000000056... |

Зал разделился. Одни за целые числа: расчёт точный. Другие за дробные числа: так суммы выглядят естественно. Лектор не выбирает за всех: у каждого типа свои компромиссы, их надо знать и выбирать под задачу.

На практике для денег чаще берут целые числа в центах или `DECIMAL` (десятичное число с точной дробью). В DuckDB тип `DECIMAL(10, 2)` — до 10 цифр, из них 2 после запятой.

> **Пояснение:** для инженера данных ошибка в копейках — это расхождение отчётов между системами. Если сумма за месяц в одном отчёте на 0,0000001 отличается от другого, их трудно сверить. Поэтому деньги не хранят в `float`.

Скрипт показывает, что происходит с суммой 1000 поездок по 0,10. Обычный `float` даёт 99,9999999999986. `DECIMAL` и центы дают точный ответ:

```python
# Типы данных: как хранить деньги, и как DuckDB проверяет типы
import duckdb

con = duckdb.connect()

# Три способа хранить плату за проезд: 1000 поездок по 0.10
total = 0.0
for _ in range(1000):
    total += 0.1                       # обычный float: 1000 раз по 0.10
print("float в Python:", total)
print("0.1 + 0.2 как DOUBLE:", con.execute("SELECT 0.1::DOUBLE + 0.2::DOUBLE").fetchone()[0])
print("DECIMAL(10,2):", con.execute("SELECT sum(0.10::DECIMAL(10,2)) FROM range(1000)").fetchone()[0])
print("центы, INTEGER:", con.execute("SELECT sum(10) FROM range(1000)").fetchone()[0])

# Целые числа: размер выбираем мы
print(con.execute("SELECT typeof(1::TINYINT), typeof(1::SMALLINT), typeof(1::INTEGER), typeof(1::BIGINT)").fetchone())
try:
    con.execute("SELECT 200::TINYINT")                    # TINYINT: от -128 до 127
except duckdb.Error as e:
    print(str(e).splitlines()[0])

# Тип столбца строгий: DuckDB приводит значение или говорит об ошибке
con.execute("CREATE TABLE fares (amount INTEGER)")
con.execute("INSERT INTO fares VALUES (25), ('10')")      # '10' превратилось в число
print(con.execute("SELECT amount, typeof(amount) FROM fares ORDER BY amount").fetchall())
try:
    con.execute("INSERT INTO fares VALUES ('abc')")
except duckdb.Error as e:
    print(str(e).splitlines()[0])

con.execute("CREATE TABLE labels (amount VARCHAR)")
con.execute("INSERT INTO labels VALUES (25)")             # число стало текстом
print(con.execute("SELECT amount, typeof(amount) FROM labels").fetchall())

# Есть настоящие BOOLEAN, BLOB и TIMESTAMP
print(con.execute("SELECT typeof(true), typeof('\\xAA\\xBB'::BLOB), typeof(TIMESTAMP '2026-01-05 10:00:00')").fetchone())
```

```text
float в Python: 99.9999999999986
0.1 + 0.2 как DOUBLE: 0.30000000000000004
DECIMAL(10,2): 100.00
центы, INTEGER: 10000
('TINYINT', 'SMALLINT', 'INTEGER', 'BIGINT')
Conversion Error: Type INT32 with value 200 can't be cast because the value is out of range for the destination type INT8
[(10, 'INTEGER'), (25, 'INTEGER')]
Conversion Error: Could not convert string 'abc' to INT32
[('25', 'VARCHAR')]
('BOOLEAN', 'BLOB', 'TIMESTAMP')
```

Здесь же видно, как DuckDB проверяет типы. Строка `'10'` в столбце `INTEGER` превращается в число 10. Строка `'abc'` не превращается, и вставка отклоняется. Число 25 в столбце `VARCHAR` становится текстом `'25'`. Такое приведение типа (`cast`) DuckDB делает при вставке.

### Родство типов в SQLite

Теперь важное отличие. В SQLite столбец не хранит один тип строго. У столбца есть родство типов (`type affinity`): когда в столбец вставляют значение, SQLite пытается превратить его в тип, который столбцу «ближе». Родств пять: `TEXT`, `NUMERIC` (целое или дробное, смотря что подходит), `INTEGER`, `REAL`, `BLOB`.

Класс хранения принадлежит значению. Родство принадлежит столбцу.

Примеры из лекции для столбца `amount`:

- родство `TEXT`: вставили число 10, лежит текст `'10'`; вставили 25, лежит `'25'`;
- родство `INTEGER`: вставили текст `'10'`, лежит число 10; вставили `'25'`, лежит число 25.

Это работает, пока значение можно разумно превратить. Если нет, SQLite не отклоняет вставку, а сохраняет значение как есть. Так `'abc'` в столбце `INTEGER` останется текстом. Это частая ловушка: тип столбца в SQLite не гарантирует, что внутри только числа. Если родство не указать совсем, SQLite даёт столбцу `NUMERIC`.

![Сравнение: в SQLite значение abc остаётся текстом, в DuckDB вставка отклоняется](/assets/harvard-cs50-sql/lec02-types.png)

Диаграмма показывает один и тот же столбец `INTEGER` в двух базах. Строка `'25'` везде превращается в число. Строка `'abc'` в SQLite остаётся текстом, а в DuckDB вызывает ошибку.

Для нашей схемы лектор выбирает тип по смыслу: `id` — целое число, `name` и `line` — текст, `rider_id` и `station_id` — целые числа. Он переписывает схему в файле. Это та же схема с типами, которую мы запускали выше. В DuckDB `TEXT` заменён на `VARCHAR`.

**Вопрос из зала:** есть ли тип для булевых значений? В SQLite нет: его заменяют целые 0 и 1. В DuckDB есть настоящий `BOOLEAN`, а в других системах он бывает тоже.

## Ограничения таблицы: ключи

▶ [45:29](https://youtu.be/QzRW6bfv3Fo?t=2729)

**Что это.** Ограничение (`constraint`) — это правило, которое база проверяет сама при каждой записи. Если данные нарушают правило, запись отклоняется. Ограничение таблицы (`table constraint`) относится к таблице целиком. Главные из них — ключи из прошлой лекции.

**Зачем.** База проверяет каждую запись, кто бы её ни делал. Это защита от своих же ошибок и от ошибок других программ. Тест может проверить данные после записи, а ограничение не даёт записать плохие.

**Как.** Первичный ключ (`primary key`) задают строкой `PRIMARY KEY (id)` после столбцов. Значения в нём не повторяются, и в них не бывает `NULL`. Внешний ключ (`foreign key`) задают строкой `FOREIGN KEY (rider_id) REFERENCES riders(id)`. Значение в нём должно быть в `riders.id`, иначе вставка отклоняется.

Для `visits` лектор разбирает варианты ключа:

1. Составной ключ (`composite key`) из `rider_id` и `station_id`. Пара значений не должна повторяться. Но человек может заходить на ту же станцию много раз, поэтому для `visits` такой ключ не годится.
2. **Свой столбец** `id` и `PRIMARY KEY (id)`. Это нормальный выбор. В зале спросили, можно ли так сделать. Можно.
3. **Ничего.** SQLite всё равно даёт таблице скрытый номер строки `rowid` (запрашивать его можно). В DuckDB тоже есть `rowid`, но он не стабилен: не стройте на нём связи.

Схема после этого шага (DuckDB):

```sql
DROP TABLE visits;
DROP TABLE stations;
DROP TABLE riders;

CREATE TABLE riders (
    id INTEGER,
    name VARCHAR,
    PRIMARY KEY (id)
);
CREATE TABLE stations (
    id INTEGER,
    name VARCHAR,
    line VARCHAR,
    PRIMARY KEY (id)
);
CREATE TABLE visits (
    rider_id INTEGER,
    station_id INTEGER,
    FOREIGN KEY (rider_id) REFERENCES riders(id),
    FOREIGN KEY (station_id) REFERENCES stations(id)
);
```

Сначала `DROP TABLE` удаляет старые таблицы. Порядок важен: сначала удаляют `visits`, которая ссылается на другие таблицы, потом остальные. Иначе база не даст удалить таблицу, на которую ещё ссылается другая таблица.

**Вопрос из зала:** почему раньше после последнего столбца не было запятой, а теперь есть? Запятая стоит после каждого элемента списка, кроме последнего. Когда мы добавили ограничение `PRIMARY KEY` после `name`, последним стало оно. Поэтому запятая нужна после `name`, но не после ограничения.

Теперь проверим ограничения в работе. Скрипт делает вставки и показывает, как база отвечает:

```python
# Ограничения: база сама отказывает в неверных данных
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE riders (id INTEGER, name VARCHAR, PRIMARY KEY (id));
CREATE TABLE stations (
    id INTEGER, name VARCHAR NOT NULL UNIQUE, line VARCHAR NOT NULL,
    PRIMARY KEY (id)
);
CREATE TABLE visits (
    rider_id INTEGER, station_id INTEGER,
    FOREIGN KEY (rider_id) REFERENCES riders(id),
    FOREIGN KEY (station_id) REFERENCES stations(id)
);
""")

def attempt(sql):
    try:
        con.execute(sql)
        print("ok      ", sql)
    except duckdb.Error as e:
        print("ОШИБКА  ", sql, "\n         ->", str(e).splitlines()[0])

attempt("INSERT INTO riders VALUES (1, 'Alice')")
attempt("INSERT INTO riders VALUES (1, 'Bob')")                      # id уже занят
attempt("INSERT INTO stations VALUES (1, 'Harvard', 'Red')")
attempt("INSERT INTO stations VALUES (2, 'Harvard', 'Red')")         # имя повторяется
attempt("INSERT INTO stations VALUES (3, NULL, 'Red')")              # имени нет
attempt("INSERT INTO visits VALUES (1, 1)")
attempt("INSERT INTO visits VALUES (1, 99)")                         # станции 99 нет
attempt("INSERT INTO visits VALUES (1, 1)")                          # повтор разрешён

# Составной первичный ключ запрещает и такой повтор
con.execute("CREATE TABLE visits_pk (rider_id INTEGER, station_id INTEGER, PRIMARY KEY (rider_id, station_id))")
attempt("INSERT INTO visits_pk VALUES (1, 1)")
attempt("INSERT INTO visits_pk VALUES (1, 1)")

# У таблицы без своего ключа есть скрытый номер строки
print(con.execute("SELECT rowid, rider_id, station_id FROM visits ORDER BY rowid").fetchall())
```

```text
ok       INSERT INTO riders VALUES (1, 'Alice')
ОШИБКА   INSERT INTO riders VALUES (1, 'Bob') 
         -> Constraint Error: Duplicate key "id: 1" violates primary key constraint.
ok       INSERT INTO stations VALUES (1, 'Harvard', 'Red')
ОШИБКА   INSERT INTO stations VALUES (2, 'Harvard', 'Red') 
         -> Constraint Error: Duplicate key "name: Harvard" violates unique constraint.
ОШИБКА   INSERT INTO stations VALUES (3, NULL, 'Red') 
         -> Constraint Error: NOT NULL constraint failed: stations.name
ok       INSERT INTO visits VALUES (1, 1)
ОШИБКА   INSERT INTO visits VALUES (1, 99) 
         -> Constraint Error: Violates foreign key constraint because key "id: 99" does not exist in the referenced table
ok       INSERT INTO visits VALUES (1, 1)
ok       INSERT INTO visits_pk VALUES (1, 1)
ОШИБКА   INSERT INTO visits_pk VALUES (1, 1) 
         -> Constraint Error: Duplicate key "rider_id: 1, station_id: 1" violates primary key constraint.
[(0, 1, 1), (1, 1, 1)]
```

Что здесь видно:

- повтор `id` в `riders` отклонён: `PRIMARY KEY`;
- повтор имени станции и `NULL` в имени отклонены: `UNIQUE` и `NOT NULL` (о них в следующем разделе);
- пара `(1, 99)` в `visits` отклонена: станции 99 нет, это нарушает `FOREIGN KEY`;
- повтор пары `(1, 1)` в `visits` проходит, потому что у `visits` нет своего ключа. А в таблице `visits_pk` с составным ключом тот же повтор отклонён;
- `rowid` у `visits` — это номера 0 и 1.

База проверяет ключи при каждой вставке, а не один раз. Поэтому схема с ключами защищает данные всё время, пока база работает.

## Ограничения столбца

▶ [53:35](https://youtu.be/QzRW6bfv3Fo?t=3215)

Ограничение столбца (`column constraint`) относится к одному столбцу. В SQLite их четыре:

| Ограничение | Что делает |
|---|---|
| `NOT NULL` | запрещает `NULL`: столбец обязателен |
| `UNIQUE` | запрещает повторы в столбце |
| `CHECK` | проверяет своё условие, например `amount > 0` |
| `DEFAULT` | подставляет значение, если его не дали при вставке |

Все четыре есть и в DuckDB. Лектор применяет сначала два из них — `NOT NULL` и `UNIQUE`:

- имя станции — `NOT NULL UNIQUE`: у каждой станции есть имя, и оно уникально;
- линия станции — `NOT NULL`: станция всегда на какой-то линии. Но `UNIQUE` нет: на одной линии много станций;
- имя человека без ограничений: пусть пассажир сам решает, называть ли себя.

Не нужно ставить `NOT NULL` и `UNIQUE` на ключи. `PRIMARY KEY` уже включает оба правила. Внешним ключам лектор тоже не ставит эти правила. Но здесь есть нюанс: по стандарту `SQL` внешний ключ может быть `NULL`, так записывают необязательную связь. Если связь обязательна, ставьте `NOT NULL` на сам столбец.

**Вопрос из зала:** значит, слово «ключ» само задаёт `NOT NULL` и `UNIQUE`? Для первичного ключа да. Это уточнение лектор подтверждает: ключ приносит с собой нужные ограничения, повторять их незачем.

Схема после этого шага:

```sql
DROP TABLE visits;
DROP TABLE stations;
DROP TABLE riders;

CREATE TABLE riders (
    id INTEGER,
    name VARCHAR,
    PRIMARY KEY (id)
);
CREATE TABLE stations (
    id INTEGER,
    name VARCHAR NOT NULL UNIQUE,
    line VARCHAR NOT NULL,
    PRIMARY KEY (id)
);
CREATE TABLE visits (
    rider_id INTEGER,
    station_id INTEGER,
    FOREIGN KEY (rider_id) REFERENCES riders(id),
    FOREIGN KEY (station_id) REFERENCES stations(id)
);
```

Теперь схема выглядит законченной. Но лектор напоминает, как всё устроено на деле: метро Бостона не следит за пассажирами. Люди не регистрируются, они покупают карту `CharlieCard`, подносят её к турникету, и система следит за картой. Схема должна отражать то, как мир устроен на самом деле. Это повод перестроить базу.

## Изменение схемы: DROP TABLE и ALTER TABLE

▶ [1:00:45](https://youtu.be/QzRW6bfv3Fo?t=3645)

### Новая модель

После перерыва лектор заменяет людей картами. Новые сущности:

- `cards`: карта, у неё только `id`;
- `stations`: станции, как раньше;
- `swipes`: проходы. У каждого есть свой `id`, тип (`enter`, `exit` или `deposit` — пополнение), время и сумма.

Связи такие: у карты много проходов, но каждый проход совершён одной картой и на одной станции. Станция тоже встречается во многих проходах. Поэтому `swipes` хранит внешние ключи `card_id` и `station_id`. Знак суммы показывает направление: пополнение положительное, плата за проезд отрицательная.

### DROP TABLE и ALTER TABLE

`DROP TABLE` удаляет таблицу целиком: и столбцы, и все строки. `ALTER TABLE` меняет существующую таблицу, а строки в ней остаются. У неё четыре формы:

| Команда | Что делает |
|---|---|
| `ALTER TABLE t RENAME TO t2` | переименовывает таблицу |
| `ALTER TABLE t ADD COLUMN c TYPE` | добавляет столбец (и его тип) |
| `ALTER TABLE t RENAME COLUMN c TO c2` | переименовывает столбец |
| `ALTER TABLE t DROP COLUMN c` | удаляет столбец |

Лектор показывает их на `visits`: переименовывает в `swipes`, добавляет столбец с опечаткой в имени, исправляет имя, потом удаляет столбец. Вот эта цепочка на таблице без внешних ключей (мы убрали ключи, потому что с ними DuckDB ведёт себя иначе: об этом ниже):

```sql
CREATE TABLE visits_draft (rider_id INTEGER, station_id INTEGER);
ALTER TABLE visits_draft RENAME TO swipes_draft;
ALTER TABLE swipes_draft ADD COLUMN swipetype VARCHAR;
ALTER TABLE swipes_draft RENAME COLUMN swipetype TO type;
ALTER TABLE swipes_draft DROP COLUMN type;
DROP TABLE swipes_draft;
```

Когда таблиц много и схема меняется часто, править каждую командой неудобно. Лектор возвращается к файлу `schema.sql`: удаляет таблицы и пересоздаёт всё заново по новому файлу. Это проще, пока в базе нет настоящих данных.

> **Пояснение:** в живой базе с данными так нельзя: `DROP TABLE` сотрёт всё. Там схему меняют небольшими шагами `ALTER TABLE`, а шаги хранят в `git` как миграции. Учебная схема из файла — удобная заготовка, но не рабочий процесс.

### Пределы внешних ключей

Студент спросил: при `DROP TABLE riders` приходит ошибка, потому что на `riders` ссылается `visits`. Что делать? Ответ лектора: у него в SQLite проверка внешних ключей сейчас не работает, а у студента работает. Тогда SQLite не даст удалить таблицу, на строки которой ссылается внешний ключ. Сначала удаляют строки со ссылками, потом саму таблицу.

DuckDB проверяет внешние ключи всегда, и скрипт показывает это на практике. Заодно в конце мы создаём итоговую схему и проверяем её правила.

```python
# ALTER TABLE и итоговая схема: карты (cards), станции (stations), проходы (swipes)
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE riders (id INTEGER, name VARCHAR, PRIMARY KEY (id));
CREATE TABLE stations (id INTEGER, name VARCHAR NOT NULL UNIQUE, line VARCHAR NOT NULL, PRIMARY KEY (id));
CREATE TABLE visits (
    rider_id INTEGER, station_id INTEGER,
    FOREIGN KEY (rider_id) REFERENCES riders(id),
    FOREIGN KEY (station_id) REFERENCES stations(id)
);
""")

def columns(table):
    return [r[0] for r in con.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{table}' ORDER BY ordinal_position").fetchall()]

def attempt(sql):
    try:
        con.execute(sql)
        print("ok     ", sql)
    except duckdb.Error as e:
        print("ОШИБКА ", sql, "\n        ->", str(e).splitlines()[0])

attempt("DROP TABLE riders")                      # на riders ссылается visits
attempt("ALTER TABLE visits RENAME COLUMN rider_id TO card_id")   # столбец входит во внешний ключ
attempt("ALTER TABLE visits ADD COLUMN type VARCHAR")             # новый столбец можно
attempt("ALTER TABLE visits DROP COLUMN type")
print(columns("visits"))

# Осторожно: в DuckDB 1.4 после RENAME таблицы с внешним ключом родителя не удалить
con.execute("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
con.execute("CREATE TABLE child (parent_id INTEGER REFERENCES parent(id))")
con.execute("ALTER TABLE child RENAME TO child2")
con.execute("DROP TABLE child2")
attempt("DROP TABLE parent")

# Проще пересоздать: сначала дочерняя таблица, потом родительская
con.execute("DROP TABLE visits")
con.execute("DROP TABLE riders")
con.execute("""
CREATE TABLE cards (id INTEGER, PRIMARY KEY (id));
CREATE TABLE swipes (
    id INTEGER,
    card_id INTEGER,
    station_id INTEGER,
    type VARCHAR NOT NULL CHECK (type IN ('enter', 'exit', 'deposit')),
    datetime TIMESTAMP NOT NULL DEFAULT current_timestamp,
    amount DECIMAL(10, 2) NOT NULL CHECK (amount != 0),
    PRIMARY KEY (id),
    FOREIGN KEY (station_id) REFERENCES stations(id),
    FOREIGN KEY (card_id) REFERENCES cards(id)
);
INSERT INTO cards VALUES (1);
INSERT INTO stations VALUES (1, 'Harvard', 'Red');
""")

attempt("INSERT INTO swipes (id, card_id, station_id, type, amount) VALUES (1, 1, 1, 'enter', -2.40)")
print(con.execute("SELECT type, amount, datetime IS NOT NULL AS has_time FROM swipes").fetchall())
attempt("INSERT INTO swipes (id, card_id, station_id, type, amount) VALUES (2, 1, 1, 'bus', -2.40)")
attempt("INSERT INTO swipes (id, card_id, station_id, type, amount) VALUES (3, 1, 1, 'exit', 0)")
attempt("INSERT INTO swipes (id, card_id, station_id, type, amount) VALUES (4, 1, 1, 'exit', NULL)")
```

```text
ОШИБКА  DROP TABLE riders 
        -> Catalog Error: Could not drop the table because this table is main key table of the table "visits"
ОШИБКА  ALTER TABLE visits RENAME COLUMN rider_id TO card_id 
        -> Catalog Error: Cannot rename column "rider_id" because this is involved in the foreign key constraint
ok      ALTER TABLE visits ADD COLUMN type VARCHAR
ok      ALTER TABLE visits DROP COLUMN type
['rider_id', 'station_id']
ОШИБКА  DROP TABLE parent 
        -> Catalog Error: Could not drop the table because this table is main key table of the table "child"
ok      INSERT INTO swipes (id, card_id, station_id, type, amount) VALUES (1, 1, 1, 'enter', -2.40)
[('enter', Decimal('-2.40'), True)]
ОШИБКА  INSERT INTO swipes (id, card_id, station_id, type, amount) VALUES (2, 1, 1, 'bus', -2.40) 
        -> Constraint Error: CHECK constraint failed on table swipes with expression CHECK(("type" IN ('enter', 'exit', 'deposit')))
ОШИБКА  INSERT INTO swipes (id, card_id, station_id, type, amount) VALUES (3, 1, 1, 'exit', 0) 
        -> Constraint Error: CHECK constraint failed on table swipes with expression CHECK((amount != 0))
ОШИБКА  INSERT INTO swipes (id, card_id, station_id, type, amount) VALUES (4, 1, 1, 'exit', NULL) 
        -> Constraint Error: NOT NULL constraint failed: swipes.amount
```

Что мы видим:

- `DROP TABLE riders` не проходит, пока `visits` на неё ссылается;
- переименовать столбец, который входит во внешний ключ, нельзя; добавить и удалить обычный столбец можно;
- в DuckDB 1.4.3 есть особенность: если переименовать таблицу с внешним ключом, родительскую таблицу потом удалить не удаётся. Сообщение называет старое имя `child`. Поэтому для таблиц с ключами проще удалить и создать их заново, чем переименовывать;
- итоговая схема принимает правильные проходы и отклоняет все три неверных.

### Итоговая схема

Лектор собирает итоговую схему в файле: `cards`, `stations` и `swipes`. В DuckDB мы пересоздаём её так (`stations` остаётся из прошлого шага):

```sql
DROP TABLE visits;
DROP TABLE riders;

CREATE TABLE cards (
    id INTEGER,
    PRIMARY KEY (id)
);
CREATE TABLE swipes (
    id INTEGER,
    card_id INTEGER,
    station_id INTEGER,
    type VARCHAR NOT NULL CHECK (type IN ('enter', 'exit', 'deposit')),
    datetime TIMESTAMP NOT NULL DEFAULT current_timestamp,
    amount DECIMAL(10, 2) NOT NULL CHECK (amount != 0),
    PRIMARY KEY (id),
    FOREIGN KEY (station_id) REFERENCES stations(id),
    FOREIGN KEY (card_id) REFERENCES cards(id)
);
```

Что здесь нового:

- `datetime` — время прохода. В SQLite его хранят в `NUMERIC`, потому что этот тип принимает и даты. В DuckDB есть настоящий `TIMESTAMP`.
- `DEFAULT current_timestamp`: если время не указано, база подставит текущее. В SQLite оно называется `CURRENT_TIMESTAMP` и выдаёт год, месяц, день, часы, минуты и секунды одним значением.
- `CHECK (amount != 0)`: нулевых операций не бывает. Платят или пополняют, но не «ноль».
- `CHECK (type IN ('enter', 'exit', 'deposit'))`: у карты три типа операции, других нет. Это проверка на список значений. Лектор предлагает подумать и о варианте через `OR`.
- `NOT NULL` стоит на `type`, `datetime` и `amount`: эти значения обязательны.
- `card_id` ссылается на `cards`, `station_id` на `stations`.

![Таблица swipes: у каждого столбца своё ограничение, ключи и проверки](/assets/harvard-cs50-sql/lec02-constraints.png)

Слева столбцы таблицы `swipes`, справа правило, которое стоит у каждого. Зелёные — ограничения таблицы (ключи), жёлтые — ограничения столбца.

**Вопрос из зала:** одинаков ли синтаксис в MySQL и PostgreSQL? В основном да. Разработчики SQLite делали так, чтобы схему можно было перенести, но кое-что придётся поправить вручную.

**Вопрос из зала:** что будет, если не указать тип столбца? В SQLite родство будет `NUMERIC`, и туда ляжет что угодно, даже текст. В DuckDB указать тип обязательно.

Лектор завершает историей. Песня группы Kingston Trio рассказывает о человеке по имени Charlie: на выходе кондуктор потребовал ещё один никель, денег не было, и Charlie навсегда остался в метро. Мораль для схемы такая: ограничения не должны создавать тупик. Если правила разрешили человеку войти, они должны разрешить ему и выйти. Правила нужно продумывать с обеих сторон: что разрешить записать и что запретить.

## Итоги лекции

- Схема описывает таблицы, столбцы, типы и правила базы. Посмотреть её можно командой `.schema` в SQLite или через `duckdb_tables()` в DuckDB.
- Нормализация разбивает данные по сущностям. Каждый факт хранится один раз, и его можно менять в одном месте.
- Столбец таблицы должен описывать только её сущность. Данные события (плата, баланс) лежат в таблице события.
- `CREATE TABLE` создаёт таблицу: имя, столбцы через запятую, после последнего запятой нет. Схему удобно держать в файле `schema.sql`.
- Деньги нельзя хранить в `float`: дробь неточна. Берут целые центы или `DECIMAL`.
- В SQLite у столбцов родство типов: значение превращается, если можно, иначе остаётся как есть. В DuckDB тип строгий, неподходящее значение отклоняется.
- Ограничение таблицы (`PRIMARY KEY`, `FOREIGN KEY`) защищает ключи. `PRIMARY KEY` уже включает `NOT NULL` и `UNIQUE`.
- Ограничение столбца (`NOT NULL`, `UNIQUE`, `CHECK`, `DEFAULT`) защищает данные одного столбца.
- `DROP TABLE` и `ALTER TABLE` меняют схему. Внешние ключи мешают удалять и переименовывать: сначала дочерние таблицы, потом родительские.
- Схема должна отражать мир: метро следит за картами, а не за людьми, и таблицы надо строить вокруг этого.

## Ключевые термины

| Термин | English | Значение |
|---|---|---|
| схема | `schema` | Описание таблиц, столбцов, типов и правил базы |
| нормализация | `normalization` | Деление данных по таблицам, чтобы не дублировать их |
| плоская таблица | `flat table` | Все данные в одной таблице, с повторами |
| нормальная форма | `normal form` | Правило нормализации: подсказка, как убрать повторы |
| сущность | `entity` | То, что хранит таблица: человек, станция, карта |
| связующая таблица | `junction table` | Таблица, которая связывает «многие ко многим» |
| тип данных | `data type` | Какие значения можно хранить в столбце |
| `storage class` | `storage class` | Класс хранения значения в SQLite: `NULL`, `INTEGER`, `REAL`, `TEXT`, `BLOB` |
| `type affinity` | `type affinity` | Родство типов в SQLite: в какой тип столбец пытается превращать значения |
| приведение типа | `cast` | Превращение значения в нужный тип, например `'10'` в `10` |
| ограничение | `constraint` | Правило, которое база проверяет сама |
| ограничение таблицы | `table constraint` | Правило для таблицы: `PRIMARY KEY`, `FOREIGN KEY` |
| ограничение столбца | `column constraint` | Правило для столбца: `NOT NULL`, `UNIQUE`, `CHECK`, `DEFAULT` |
| первичный ключ | `primary key` | Столбец, который однозначно определяет строку |
| внешний ключ | `foreign key` | Столбец-ссылка на первичный ключ другой таблицы |
| составной ключ | `composite key` | Ключ из нескольких столбцов |
| файл схемы | `schema file` | Файл `schema.sql` со всеми `CREATE TABLE` |

## Что это значит на практике

- Прежде чем писать запрос к незнакомой базе, смотрите схему: таблицы, типы, ключи и ограничения.
- Если одно и то же значение повторяется в тысячах строк, это сигнал к нормализации.
- Держите схему в файле под `git`. Так её можно проверить в ревью и пересоздать на любой машине.
- Для денег используйте `DECIMAL` или целые центы, не `float`.
- Не полагайтесь на тип столбца в SQLite: он не защитит от текста в числовом столбце. Если нужна строгая проверка, добавьте `CHECK` или возьмите DuckDB или PostgreSQL.
- Ставьте `NOT NULL` и `CHECK` там, где данные должны быть всегда. Лучше отказ при записи, чем ошибка в отчёте через месяц.
- Перед `DROP TABLE` подумайте о внешних ключах: сначала удаляют дочерние таблицы.
- В базе с живыми данными схему меняют `ALTER TABLE` небольшими шагами и записывают эти шаги.

## Практика

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку. Первые два задания на SQL, последние два на Python.

### Шаг 1. Данные

Таблица выдачи книг в библиотеке: читатель, название, дата. Она плоская, как таблица поездок в лекции.

```sql
CREATE TABLE loans_flat AS
SELECT * FROM (VALUES
  (1, 'Anna',  'Dune',        '2026-01-05'),
  (2, 'Boris', 'Dune',        '2026-01-07'),
  (3, 'Anna',  'Solaris',     '2026-01-09'),
  (4, 'Clara', 'Solaris',     '2026-01-11'),
  (5, 'Boris', 'Neuromancer', '2026-01-12'),
  (6, 'Anna',  'Neuromancer', '2026-01-15')
) AS t(id, reader, title, loaned_on);
```

### Задание 1. Схема с ограничениями

Создайте три таблицы: `readers(id, name)`, `books(id, title)` и `loans(id, reader_id, book_id, loaned_on)`. Требования:

- у каждой таблицы `PRIMARY KEY (id)`;
- имя читателя и название книги обязательны, название книги уникально;
- `reader_id` и `book_id` — внешние ключи;
- у `loaned_on` тип `DATE`, он обязателен, по умолчанию текущая дата (`current_date`).

<details><summary>Решение</summary>

```sql
CREATE TABLE readers (id INTEGER, name VARCHAR NOT NULL, PRIMARY KEY (id));
CREATE TABLE books (id INTEGER, title VARCHAR NOT NULL UNIQUE, PRIMARY KEY (id));
CREATE TABLE loans (
    id INTEGER, reader_id INTEGER, book_id INTEGER,
    loaned_on DATE NOT NULL DEFAULT current_date,
    PRIMARY KEY (id),
    FOREIGN KEY (reader_id) REFERENCES readers(id),
    FOREIGN KEY (book_id) REFERENCES books(id)
);
```

Таблицы созданы. Данных в них пока нет. Сначала схема, потом загрузка: так база с первой строки защищает данные.

</details>

### Задание 2. Загрузка и проверка

Заполните три таблицы из `loans_flat` командой `INSERT ... SELECT`. Номера читателей и книг дайте в порядке первого появления. Результат: 3 читателя, 3 книги, 6 выдач, и соединение таблиц собирает исходную таблицу без потерь.

<details><summary>Решение</summary>

```sql
INSERT INTO readers
SELECT row_number() OVER (ORDER BY first_id), reader
FROM (SELECT reader, min(id) AS first_id FROM loans_flat GROUP BY reader);

INSERT INTO books
SELECT row_number() OVER (ORDER BY first_id), title
FROM (SELECT title, min(id) AS first_id FROM loans_flat GROUP BY title);

INSERT INTO loans
SELECT f.id, r.id, b.id, f.loaned_on::DATE
FROM loans_flat f
JOIN readers r ON r.name = f.reader
JOIN books b ON b.title = f.title;

SELECT (SELECT count(*) FROM readers) AS readers,
       (SELECT count(*) FROM books) AS books,
       (SELECT count(*) FROM loans) AS loans;
```

```text
┌─────────┬───────┬───────┐
│ readers │ books │ loans │
│  int64  │ int64 │ int64 │
├─────────┼───────┼───────┤
│       3 │     3 │     6 │
└─────────┴───────┴───────┘
```

Проверка без потерь: из исходной таблицы вычитаем собранную соединением таблиц.

```sql
SELECT count(*) AS lost_rows FROM (
  SELECT id, reader, title, loaned_on::DATE FROM loans_flat
  EXCEPT
  SELECT l.id, r.name, b.title, l.loaned_on
  FROM loans l JOIN readers r ON r.id = l.reader_id JOIN books b ON b.id = l.book_id
);
```

```text
┌───────────┐
│ lost_rows │
│   int64   │
├───────────┤
│         0 │
└───────────┘
```

`lost_rows = 0`: ни одна строка не потерялась. Читатели и книги хранятся один раз.

</details>

### Задание 3. Схема защищает данные (Python)

Создайте схему из задания 1 в Python, вставьте одного читателя и одну книгу. Затем попробуйте четыре неверные вставки: повтор `id` читателя, читателя без имени, книгу с повторным названием и выдачу несуществующему читателю с `id = 99`. Ловите `duckdb.ConstraintException` и печатайте первую строку ошибки. Ожидаем четыре строки `Constraint Error`.

<details><summary>Решение</summary>

```python
# Задание 3: схема сама защищает данные
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE readers (id INTEGER, name VARCHAR NOT NULL, PRIMARY KEY (id));
CREATE TABLE books (id INTEGER, title VARCHAR NOT NULL UNIQUE, PRIMARY KEY (id));
CREATE TABLE loans (
    id INTEGER, reader_id INTEGER, book_id INTEGER,
    loaned_on DATE NOT NULL DEFAULT current_date,
    PRIMARY KEY (id),
    FOREIGN KEY (reader_id) REFERENCES readers(id),
    FOREIGN KEY (book_id) REFERENCES books(id)
);
INSERT INTO readers VALUES (1, 'Anna');
INSERT INTO books VALUES (1, 'Dune');
""")

bad = [
    "INSERT INTO readers VALUES (1, 'Boris')",
    "INSERT INTO readers VALUES (2, NULL)",
    "INSERT INTO books VALUES (2, 'Dune')",
    "INSERT INTO loans (id, reader_id, book_id) VALUES (1, 99, 1)",
]
for sql in bad:
    try:
        con.execute(sql)
        print("прошло:", sql)
    except duckdb.ConstraintException as e:
        print(str(e).splitlines()[0])
```

```text
Constraint Error: Duplicate key "id: 1" violates primary key constraint.
Constraint Error: NOT NULL constraint failed: readers.name
Constraint Error: Duplicate key "title: Dune" violates unique constraint.
Constraint Error: Violates foreign key constraint because key "id: 99" does not exist in the referenced table
```

Каждое из четырёх нарушений поймано своим ограничением: `PRIMARY KEY`, `NOT NULL`, `UNIQUE` и `FOREIGN KEY`.

</details>

### Задание 4. Печать схемы (Python)

Напишите функцию `show_schema(con)`: для каждой таблицы она печатает имя, а ниже столбцы с типом, пометкой `NOT NULL` и значением по умолчанию. Берите данные из `duckdb_tables()` и `information_schema.columns`. Проверьте её на таблицах `books` и `loans`.

<details><summary>Решение</summary>

```python
# Задание 4: печатаем схему базы из служебных таблиц DuckDB
import duckdb

def show_schema(con):
    tables = con.execute("SELECT table_name FROM duckdb_tables() ORDER BY table_name").fetchall()
    for (table,) in tables:
        print(table)
        cols = con.execute("""
            SELECT column_name, data_type, is_nullable, column_default
            FROM information_schema.columns
            WHERE table_name = ? ORDER BY ordinal_position""", [table]).fetchall()
        for name, dtype, nullable, default in cols:
            flags = "" if nullable == "YES" else " NOT NULL"
            extra = f" DEFAULT {default}" if default else ""
            print(f"  {name} {dtype}{flags}{extra}")

con = duckdb.connect()
con.execute("""
CREATE TABLE books (id INTEGER, title VARCHAR NOT NULL UNIQUE, PRIMARY KEY (id));
CREATE TABLE loans (
    id INTEGER, book_id INTEGER,
    loaned_on DATE NOT NULL DEFAULT current_date,
    PRIMARY KEY (id),
    FOREIGN KEY (book_id) REFERENCES books(id)
);
""")
show_schema(con)
```

```text
books
  id INTEGER NOT NULL
  title VARCHAR NOT NULL
loans
  id INTEGER NOT NULL
  book_id INTEGER
  loaned_on DATE NOT NULL DEFAULT current_date
```

Столбцы с `PRIMARY KEY` показаны как `NOT NULL`: первичный ключ включает это правило. Ограничения `UNIQUE` и внешние ключи здесь не видны: их можно найти в `duckdb_constraints()`.

</details>

## Вопросы для самопроверки

1. Почему в таблице `visits` нельзя использовать пару `rider_id` и `station_id` как составной первичный ключ?

   <details><summary>Ответ</summary>

   Один человек может побывать на одной станции много раз. Составной ключ не допустит повторяющуюся пару. Нужен свой столбец `id` или таблица без ключа.

   </details>

2. Почему имя человека лучше вынести в отдельную таблицу, а не хранить в каждой строке поездок?

   <details><summary>Ответ</summary>

   Имя хранится один раз, поэтому его исправляют в одном месте. Кроме того, у двух людей может быть одно имя, и по имени их не различить, а по `id` можно.

   </details>

3. Когда для денег лучше `INTEGER`, а когда `DECIMAL`? Почему не `float`?

   <details><summary>Ответ</summary>

   `float` хранит дробь неточно, поэтому суммы расходятся (1000 раз по 0,10 дают 99,9999999999986). Целые центы просты и точны. `DECIMAL` удобен, когда нужны знаки после запятой и привычный вид суммы.

   </details>

4. Чем отличается родство типов в SQLite от строгого типа в DuckDB? Что произойдёт при вставке `'abc'` в столбец `INTEGER`?

   <details><summary>Ответ</summary>

   SQLite пытается превратить значение и, если не получается, оставляет как есть: `'abc'` ляжет текстом. DuckDB не принимает неподходящее значение и возвращает `Conversion Error`.

   </details>

5. Почему `NOT NULL` и `UNIQUE` не нужны на столбце `id`, который объявлен `PRIMARY KEY`?

   <details><summary>Ответ</summary>

   Первичный ключ уже включает оба правила: значения уникальны и не `NULL`. Повтор правил лишний.

   </details>

6. Почему `DROP TABLE riders` не проходит, пока в базе есть `visits` с внешним ключом на `riders`? В каком порядке удалять?

   <details><summary>Ответ</summary>

   База не даёт удалить таблицу, на которую ссылается другая: ссылки остались бы без строки. Сначала удаляют дочернюю таблицу (`visits`), потом родительскую (`riders`).

   </details>

Предыдущая: [Связи между таблицами: ключи, JOIN](/lecture-summaries/data/harvard-cs50-sql/01-relating/). Следующая: [Запись данных: INSERT, UPDATE, DELETE](/lecture-summaries/data/harvard-cs50-sql/03-writing/).
