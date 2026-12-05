---
title: "Trino: The Definitive Guide, глава 9: Продвинутый SQL"
head:
  - tag: title
    content: "Функции Trino SQL: UNNEST, окна, regex, lambda | Инжиниринг Данных"
description: "Конспект главы 9 Trino: The Definitive Guide на русском. Скалярные и агрегатные функции, regex, UNNEST, окна, lambda, approx_distinct и prepared statements."
sidebar:
  order: 9
  label: "9. Продвинутый SQL"
tags:
  - books
  - trino
  - sql
---

**Главная мысль:** большая часть работы в Trino — это встроенные функции и операторы. Они разбирают строки и даты, раскрывают вложенные данные, считают окна и дают приближённые ответы на больших таблицах. Главу не нужно учить наизусть: достаточно знать, какие группы функций есть, и искать детали в документации.

## О чём глава

[Предыдущая глава](/book-summaries/engineering/trino-the-definitive-guide/08-using-sql/) показала основы SQL: `catalog`, `schema`, таблицы, типы и команды. Эта глава отвечает на другой вопрос: какие функции и операторы Trino даёт для сложных запросов. Авторы не перечисляют их все и говорят, что глава — не справочник.

Темы: скалярные функции, `UNNEST`, `JSON`, дата и время, агрегаты (в том числе приближённые), окна, `lambda`, гео-функции и `prepared statements`.

![Группы функций и операторов Trino: скалярные, агрегатные, оконные, функции для сложных типов и prepared statements](/assets/trino-the-definitive-guide/ch09-function-map.png)

Схема показывает группы главы. Запросы ниже выполнены в Trino 484 на `tpch.tiny` и на таблицах в `memory.ch09`: наборов книги (`flights_orc`, `iris`) у нас нет. Код лежит в `scripts/trino-code/ch09_*.sql`.

## Функции и операторы

Оператор и функция — это почти одно и то же. Функция пишется как `имя(аргумент, ...)`, а оператор выглядит как в математике или языках программирования. Оператор — короткая запись для частой функции. Например, `||` и `concat()` склеивают строки одинаково.

Бинарный оператор берёт два операнда (`a + b`), унарный — один (`NOT a`). Операнд может сам быть результатом оператора: в `2 * 2 * 2` результат первого умножения идёт во второе.

## Скалярные функции

`Scalar function` — это функция, которая берёт одно или несколько значений одной строки и возвращает одно значение. Например, `power(2, 3)` возвращает `8.0`. То же даёт обычное умножение. Но функция прячет логику внутри: её проще использовать повторно, и ошибиться труднее.

Функцию ставят везде, где допустимо выражение, если типы сходятся. Запрос `WHERE power(2, 3)` упадёт на семантической проверке: функция возвращает `double`, а не `boolean`. Собственные функции на Java (`UDF`) книга не разбирает.

### Сравнение и логика

Операторы сравнения бинарные: `<`, `<=`, `>`, `>=`, `=`, `<>` и `!=`. Они возвращают `TRUE`, `FALSE` или `NULL`. Запись `!=` не входит в стандарт SQL, но Trino её принимает.

Логические операторы — `AND`, `OR` (бинарные) и `NOT` (унарный). Они ведут себя как в языках программирования, но с одной разницей: `NULL` значит «значения нет», и результат тоже может быть `NULL`. Так, `NULL AND NULL` равно `NULL`, а не `TRUE`. Запрос ниже выводит всю таблицу истинности (трёхзначная логика):

```sql
SELECT x, y, x AND y AS x_and_y, x OR y AS x_or_y, NOT x AS not_x
FROM (VALUES
  (TRUE, TRUE), (TRUE, FALSE), (TRUE, NULL),
  (FALSE, TRUE), (FALSE, FALSE), (FALSE, NULL),
  (NULL, TRUE), (NULL, FALSE), (NULL, NULL)
) AS t(x, y);
```

```text
   x   |   y   | x_and_y | x_or_y | not_x
-------+-------+---------+--------+-------
 true  | true  | true    | true   | false
 true  | false | false   | true   | false
 true  | NULL  | NULL    | true   | false
 false | true  | false   | true   | true
 false | false | false   | false  | true
 false | NULL  | false   | NULL   | true
 NULL  | true  | NULL    | true   | NULL
 NULL  | false | false   | NULL   | NULL
 NULL  | NULL  | NULL    | NULL   | NULL
(9 rows)
```

Запомните два случая: `FALSE AND NULL` равно `FALSE`, а `TRUE OR NULL` равно `TRUE`, потому что второе значение уже не важно. `NOT NULL` — это `NULL`.

### BETWEEN и IS NULL

`BETWEEN` задаёт диапазон и равен двум сравнениям через `AND`. Типы поля и обеих границ должны совпадать. `NOT BETWEEN` — отрицание. Запрос ниже ищет завершённые заказы 1994 года:

```sql
SELECT orderpriority, count(*) AS orders, round(avg(totalprice), 2) AS avg_price
FROM tpch.tiny.orders
WHERE orderstatus = 'F'
  AND orderdate BETWEEN DATE '1994-01-01' AND DATE '1994-12-31'
GROUP BY orderpriority
ORDER BY orderpriority;
```

```text
  orderpriority  | orders | avg_price
-----------------+--------+-----------
 1-URGENT        |    471 | 145183.53
 2-HIGH          |    475 | 139005.51
 3-MEDIUM        |    463 | 140260.07
 4-NOT SPECIFIED |    455 | 141685.24
 5-LOW           |    439 | 148463.66
(5 rows)
```

`IS NULL` проверяет, есть ли значение, а `IS NOT NULL` — отрицание. Так отбрасывают неполные данные: авторы считают среднюю задержку только там, где указано `airtime`, то есть рейс состоялся. Агрегаты `count(x)` и `avg(x)` пропускают `NULL`, а `count(*)` считает все строки.

```sql
SELECT count(*) AS all_rows, count(x) AS non_null, count_if(x IS NULL) AS nulls, avg(x) AS avg_x
FROM (VALUES 10, 20, NULL, 30) AS t(x);
```

```text
 all_rows | non_null | nulls | avg_x
----------+----------+-------+-------
        4 |        3 |     1 |  20.0
(1 row)
```

### Математика

Операторы `+`, `-`, `*`, `/` и `%` работают как обычно. Среди функций есть `abs`, `ceiling`, `floor`, `round`, `sqrt`, `power`, `ln`, `log`, `mod` и `truncate`. Тригонометрия принимает радианы, а `degrees` и `radians` переводят углы. Константы: `e()`, `pi()`, `infinity()` и `nan()`. Случайное число даёт `random()`. Обратите внимание: деление двух целых даёт целое.

```sql
SELECT power(2, 3) AS pow, 2 * 2 * 2 AS mult, 9 / 2 AS int_div, 9 / 2.0 AS dec_div,
       mod(7, 3) AS rest, round(pi(), 2) AS pi2, truncate(e()) AS e_int;
```

```text
 pow | mult | int_div | dec_div  | rest | pi2  | e_int
-----+------+---------+----------+------+------+-------
 8.0 |    8 |       4 | 4.500000 |    1 | 3.14 |   2.0
(1 row)
```

### Строки

Оператор `||` склеивает строки. Частые функции: `length`, `lower`, `upper`, `trim`, `lpad`, `replace`, `split`, `strpos` и `substr`. Индексы начинаются с 1, а `strpos` возвращает 0, если подстроки нет.

```sql
SELECT 'Emily' || ' Grace' AS full_name,
       upper('lower') AS up,
       lpad('A', 4, '#') AS padded,
       strpos('trino.io', '.io') AS pos,
       substr('trino.io', 1, 5) AS part,
       replace('555.555.5555', '.', '-') AS phone,
       split('2017,2018,2019', ',') AS years;
```

```text
  full_name  |  up   | padded | pos | part  |    phone     |       years
-------------+-------+--------+-----+-------+--------------+--------------------
 Emily Grace | LOWER | ###A   |   6 | trino | 555-555-5555 | [2017, 2018, 2019]
(1 row)
```

Две функции возвращают `map`: `split_to_map` и `split_to_multimap`. Они режут строку двумя разделителями: первый делит её на пары, второй делит пару на ключ и значение. Типичное применение — разбор параметров URL. Если ключ встречается дважды, `split_to_map` падает с ошибкой, а `split_to_multimap` собирает значения в массив.

```sql
SELECT split_to_map('userid=1234&reftype=email&device=mobile', '&', '=') AS params,
       element_at(split_to_map('userid=1234&reftype=email&device=mobile', '&', '='), 'device') AS device,
       split_to_multimap('userid=1234&device=mobile&device=desktop', '&', '=')['device'] AS devices;
```

```text
                   params                    | device |      devices
---------------------------------------------+--------+-------------------
 {device=mobile, userid=1234, reftype=email} | mobile | [mobile, desktop]
(1 row)
```

### Unicode

Функции `Unicode` смотрят на каждую кодовую точку отдельно, даже если несколько точек дают один символ. Поэтому нужна нормализация. Букву «ñ» можно записать одной кодовой точкой или двумя: «n» плюс комбинирующая тильда. Напрямую они не равны, а после `normalize` равны. То же с римской цифрой «Ⅸ» и строкой `IX`: нужна форма `NFKC`.

Форма в `normalize` — ключевое слово, не строка. Формы: `NFD`, `NFC` (по умолчанию), `NFKD` и `NFKC`. Буква K значит «совместимость» (compatibility): такие формы приравнивают похожие символы, например римскую цифру и обычные буквы. Для байтов есть `to_utf8` и `from_utf8`.

```sql
SELECT codepoint(u&'\00F1') AS code,
       u&'\00F1' = u&'\006E\0303' AS raw_equal,
       normalize(u&'\00F1') = normalize(u&'\006E\0303') AS nfc_equal,
       u&'\2168' = 'IX' AS roman_equal,
       normalize(u&'\2168', NFKC) = 'IX' AS nfkc_equal;
```

```text
 code | raw_equal | nfc_equal | roman_equal | nfkc_equal
------+-----------+-----------+-------------+------------
  241 | false     | true      | false       | true
(1 row)
```

### Регулярные выражения

Оператор `LIKE` знает два символа: `_` (один любой символ) и `%` (любое число символов). Он сравнивает всю строку. Для сложных шаблонов есть функции `regexp_*` с синтаксисом Java:

| Функция | Что делает |
|---|---|
| `regexp_like` | ищет шаблон где угодно в строке и возвращает `boolean` |
| `regexp_extract`, `regexp_extract_all` | возвращает совпадение или массив совпадений, можно указать группу |
| `regexp_replace` | заменяет совпадения, в замене работают группы `$1`, `$2`; вместо замены можно передать `lambda` |
| `regexp_split` | режет строку по шаблону, как `split`, но разделитель — шаблон |

```sql
SELECT 'abc' LIKE 'b' AS like_b,
       regexp_like('abc', 'b') AS regexp_b,
       regexp_extract_all('abbbbcccb', 'b') AS singles,
       regexp_extract_all('abbbbcccb', 'b+') AS runs,
       regexp_extract('order-2024-15', '(\d+)-(\d+)', 2) AS second_group,
       regexp_replace('abc', '(b)(c)', '$2$1') AS swapped;
```

```text
 like_b | regexp_b |     singles     |   runs    | second_group | swapped
--------+----------+-----------------+-----------+--------------+---------
 false  | true     | [b, b, b, b, b] | [bbbb, b] | 15           | acb
(1 row)
```

`LIKE 'b'` сравнивает всю строку, а `regexp_like` находит букву внутри. Шаблон `b+` собирает непрерывные серии, поэтому результат `[bbbb, b]`.

## UNNEST: вложенные данные в строки

`UNNEST` раскрывает массив или `map` в строки. Значения внутри структуры становятся обычными строками, и их можно фильтровать. В примере автора у пользователя несколько наборов ролей, а в наборе несколько прав.

> **Пояснение:** в книге столбец называется `user`. В Trino это ключевое слово (текущий пользователь), поэтому мы назвали столбец `username`.

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch09;
DROP TABLE IF EXISTS memory.ch09.permissions;
CREATE TABLE memory.ch09.permissions AS
SELECT * FROM (VALUES
  ('matt',   ARRAY[ARRAY['WebService_ReadWrite', 'Storage_ReadWrite'], ARRAY['Billing_Read']]),
  ('martin', ARRAY[ARRAY['WebService_ReadWrite', 'Storage_ReadWrite'], ARRAY['Billing_ReadWrite', 'Audit_Read']])
) AS t(username, roles);

SELECT username, t.role_set
FROM memory.ch09.permissions
CROSS JOIN UNNEST(roles) AS t(role_set)
ORDER BY username;
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 2 rows
 username |                 role_set
----------+-------------------------------------------
 martin   | [WebService_ReadWrite, Storage_ReadWrite]
 martin   | [Billing_ReadWrite, Audit_Read]
 matt     | [WebService_ReadWrite, Storage_ReadWrite]
 matt     | [Billing_Read]
(4 rows)
```

Один `UNNEST` раскрыл первый уровень: у каждого пользователя теперь по две строки. Второй `UNNEST` раскрывает внутренний массив, и можно искать пользователей с правом `Audit_Read`:

![Два шага UNNEST: из одной строки с вложенным массивом получаются строки по ролям, затем строки по правам](/assets/trino-the-definitive-guide/ch09-unnest.png)

```sql
SELECT username, permission
FROM memory.ch09.permissions
CROSS JOIN UNNEST(roles) AS t1(role_set)
CROSS JOIN UNNEST(role_set) AS t2(permission)
WHERE permission = 'Audit_Read';
```

```text
 username | permission
----------+------------
 martin   | Audit_Read
(1 row)
```

## Функции JSON

`JSON` есть почти везде: в веб-трафике, документных базах и многих реляционных системах. Trino — это `SQL-on-Anything`, поэтому `connector` для Kafka, Elasticsearch и MongoDB (см. [главу 7](/book-summaries/engineering/trino-the-definitive-guide/07-advanced-connector-examples/)) отдают `JSON`. Trino не приводит его к строгим столбцам и работает с исходным документом. Поддержка богатая (JSON path, `json_query`, приведение типов), а книга показывает малую часть.

> **Пояснение:** в книге литерал массива написан как `[1, 2, 3]`. В Trino 484 нужен префикс `JSON '...'`.

```sql
SELECT json_array_length(JSON '[1, 2, 3]') AS len,
       json_array_contains(JSON '[1, 2, 3]', 1) AS has_one,
       is_json_scalar(JSON '"abc"') AS is_scalar,
       json_extract_scalar(JSON '{"user": {"id": 42, "device": "mobile"}}', '$.user.device') AS device;
```

```text
 len | has_one | is_scalar | device
-----+---------+-----------+--------
   3 | true    | true      | mobile
(1 row)
```

## Дата и время

Операторы `+` и `-` работают для даты со временем и интервала, а также для двух интервалов. Складывать две метки времени бессмысленно, а интервалы `YEAR TO MONTH` и `DAY TO SECOND` смешивать нельзя. Оператор `AT TIME ZONE` переводит время в другую зону.

```sql
SELECT TIME '12:00' + INTERVAL '1' HOUR AS plus_hour,
       INTERVAL '1' YEAR + INTERVAL '15' MONTH AS interval_sum,
       TIMESTAMP '2019-03-17 21:05:19 UTC' AT TIME ZONE '-08:00' AS shifted;
```

```text
  plus_hour   | interval_sum |          shifted
--------------+--------------+----------------------------
 13:00:00.000 | 2-3          | 2019-03-17 13:05:19 -08:00
(1 row)
```

Строки лучше разбирать в формате `ISO 8601` функциями `from_iso8601_timestamp` и `from_iso8601_date`. Допустимы форматы `YYYY`, `YYYY-MM`, `YYYY-MM-DD`, `HH`, `HH:MM`, `HH:MM:SS` и `HH:MM:SS.SSS`, а дату и время склеивает буква `T`. Стандарт допускает и номер недели: неделя 10 года 2019 — это 4 марта. Если зоны нет, берётся зона сессии. Текущее время дают `current_date`, `now()` и `localtime`, а Unix-время переводят `from_unixtime` и `to_unixtime`.

```sql
SELECT from_iso8601_timestamp('2019-03-17T21:05:19-05:00') AS with_offset,
       from_iso8601_timestamp('2019-W10') AS week_10,
       from_iso8601_date('2019-03-17') AS day_only,
       to_unixtime(TIMESTAMP '2019-03-17 21:05:19 UTC') AS unix_time;
```

```text
          with_offset           |           week_10           |  day_only  |   unix_time
--------------------------------+-----------------------------+------------+---------------
 2019-03-17 21:05:19.000 -05:00 | 2019-03-04 00:00:00.000 UTC | 2019-03-17 | 1.552856719E9
(1 row)
```

## Гистограммы

Функция `width_bucket(x, bound1, bound2, n)` делит диапазон на `n` корзин одинаковой ширины и возвращает номер корзины для `x`. Значения вне границ попадают в корзины 0 и `n+1`. В примере книги (диапазон 2010–2020, четыре корзины) годы вне границ тоже попали в эти крайние корзины. У нас диапазон 1992–1998 на три корзины: год 1998 лежит на верхней границе и уходит в корзину 4.

```sql
SELECT year(orderdate) AS year, count(*) AS orders,
       width_bucket(year(orderdate), 1992, 1998, 3) AS bucket
FROM tpch.tiny.orders
GROUP BY year(orderdate)
ORDER BY year;
```

```text
 year | orders | bucket
------+--------+--------
 1992 |   2256 |      1
 1993 |   2307 |      1
 1994 |   2303 |      2
 1995 |   2204 |      2
 1996 |   2297 |      3
 1997 |   2287 |      3
 1998 |   1346 |      4
(7 rows)
```

## Агрегатные функции

Скалярная функция даёт значение для каждой строки, а `aggregate function` — одно значение на набор строк: `count`, `sum`, `min`, `max`, `avg`. После аргумента можно написать `ORDER BY`: набор сортируется перед агрегацией. Обычно порядок не важен, но для `array_agg` он виден.

```sql
SELECT regionkey, array_agg(name ORDER BY name DESC) AS nations
FROM tpch.tiny.nation
WHERE regionkey < 2
GROUP BY regionkey
ORDER BY regionkey;
```

```text
 regionkey |                     nations
-----------+--------------------------------------------------
         0 | [MOZAMBIQUE, MOROCCO, KENYA, ETHIOPIA, ALGERIA]
         1 | [UNITED STATES, PERU, CANADA, BRAZIL, ARGENTINA]
(2 rows)
```

### Map-агрегаты

- `histogram(x)` возвращает `map`, где ключ — значение, а число — сколько раз оно встретилось. Результат совпадает с `GROUP BY` и `count`.
- `map_agg(key, value)` собирает `map` из столбцов. При одинаковых ключах значение выбирается случайно.
- `multimap_agg(key, value)` сохраняет все значения в массиве.
- `map_union(map)` объединяет несколько `map`.

```sql
SELECT histogram(mktsegment) AS segments
FROM tpch.tiny.customer;
```

```text
                                  segments
-----------------------------------------------------------------------------
 {HOUSEHOLD=294, BUILDING=337, MACHINERY=288, AUTOMOBILE=302, FURNITURE=279}
(1 row)
```

`map_union` не складывает значения одинаковых ключей: Trino берёт одно из них произвольно. Здесь `histogram` посчитан отдельно для двух половин клиентов. Ключей в объединении по-прежнему пять, но счётчик меньше настоящего. Само значение меняется от запуска к запуску, поэтому мы показываем только сравнение.

```sql
SELECT cardinality(map_union(h)) AS keys,
       element_at(map_union(h), 'BUILDING') < 337 AS lost_counts
FROM (
  SELECT histogram(mktsegment) AS h
  FROM tpch.tiny.customer
  GROUP BY custkey % 2
);
```

```text
 keys | lost_counts
------+-------------
    5 | true
(1 row)
```

А `multimap_agg` оставляет все значения. Массивы мы заодно отсортировали лямбдой (о ней ниже):

```sql
SELECT transform_values(multimap_agg(regionkey, name), (k, v) -> array_sort(v)) AS by_region
FROM tpch.tiny.nation
WHERE regionkey < 2;
```

```text
                                                by_region
---------------------------------------------------------------------------------------------------------
 {0=[ALGERIA, ETHIOPIA, KENYA, MOROCCO, MOZAMBIQUE], 1=[ARGENTINA, BRAZIL, CANADA, PERU, UNITED STATES]}
(1 row)
```

### Приближённые агрегаты

Точные расчёты на больших данных требуют много памяти, и расширять `cluster` иногда слишком дорого. Приближённые функции берут намного меньше памяти и процессора, но дают неточный ответ. Для больших данных это часто приемлемо: сами данные неточны, например, данных за какой-то день может не быть. Trino не для `OLTP`, и бухгалтерский отчёт с точностью до копейки здесь не строят. Но для `OLAP`, где важен тренд, приближение годится.

Две основные функции: `approx_distinct` и `approx_percentile`. Первая использует алгоритм `HyperLogLog`. Точный `count(DISTINCT ...)` держит в памяти все виденные значения и на больших данных медленный, а `HyperLogLog` обходится небольшой структурой.

```sql
SELECT count(DISTINCT custkey) AS exact_customers,
       approx_distinct(custkey) AS approx_customers
FROM tpch.tiny.orders;
```

```text
 exact_customers | approx_customers
-----------------+------------------
            1000 |              990
(1 row)
```

Здесь `approx_distinct` ошибся всего на 1%.

`HyperLogLog` в Trino — это ещё и тип данных. Авторы отмечают, что его можно сохранять в таблицу и объединять позже. Если данные лежат по дням, для каждого дня сохраняют свой `HLL`, а потом сливают их и получают число уникальных пользователей за период без чтения сырых данных. В запросе ниже `approx_set` строит структуру для каждого года, а `merge` объединяет их.

![Схема HyperLogLog: для каждого дня строится маленькая структура, затем их сливают и считают число уникальных значений](/assets/trino-the-definitive-guide/ch09-hll-merge.png)

```sql
SELECT cardinality(merge(daily)) AS merged_approx, count(*) AS parts
FROM (
  SELECT approx_set(custkey) AS daily
  FROM tpch.tiny.orders
  GROUP BY year(orderdate)
);
```

```text
 merged_approx | parts
---------------+-------
          1002 |     7
(1 row)
```

## Оконные функции

`Window function` считает значение по набору строк (окну), но не сжимает строки: каждая строка остаётся в результате. Без окна среднее считается один раз для всей таблицы или одной группы. Окно `OVER()` позволяет показать каждую строку рядом со средним по всей таблице. `PARTITION BY` создаёт отдельное окно для каждой группы, например для сегмента.

![Сравнение GROUP BY и оконной функции: группировка сжимает три строки до двух, окно сохраняет все три и добавляет столбец со средним](/assets/trino-the-definitive-guide/ch09-window-vs-group.png)

```sql
SELECT custkey, mktsegment, acctbal,
       round(avg(acctbal) OVER (), 2) AS avg_all,
       round(avg(acctbal) OVER (PARTITION BY mktsegment), 2) AS avg_segment
FROM tpch.tiny.customer
ORDER BY custkey
LIMIT 4;
```

```text
 custkey | mktsegment | acctbal | avg_all | avg_segment
---------+------------+---------+---------+-------------
       1 | BUILDING   |  711.56 | 4454.58 |     4286.61
       2 | AUTOMOBILE |  121.65 | 4454.58 |     4621.51
       3 | AUTOMOBILE | 7498.12 | 4454.58 |     4621.51
       4 | MACHINERY  | 2866.83 | 4454.58 |     4503.33
(4 rows)
```

В окнах работают все агрегатные функции и множество оконных, например `rank`. Авторы сочетают окно с `DISTINCT`, чтобы получить одну строку на группу. Мы показываем другое частое применение: два клиента с самым большим балансом в каждом сегменте.

```sql
SELECT mktsegment, custkey, acctbal, rnk
FROM (
  SELECT mktsegment, custkey, acctbal,
         rank() OVER (PARTITION BY mktsegment ORDER BY acctbal DESC) AS rnk
  FROM tpch.tiny.customer
)
WHERE rnk <= 2
ORDER BY mktsegment, rnk;
```

```text
 mktsegment | custkey | acctbal | rnk
------------+---------+---------+-----
 AUTOMOBILE |      45 | 9983.38 |   1
 AUTOMOBILE |     197 | 9860.22 |   2
 BUILDING   |     200 |  9967.6 |   1
 BUILDING   |     381 | 9931.71 |   2
 FURNITURE  |     100 | 9889.89 |   1
 FURNITURE  |     780 | 9874.12 |   2
 HOUSEHOLD  |     213 | 9987.71 |   1
 HOUSEHOLD  |    1106 | 9977.62 |   2
 MACHINERY  |     140 | 9963.15 |   1
 MACHINERY  |      43 | 9904.28 |   2
(10 rows)
```

## Lambda-выражения

`Lambda`-выражение — это маленькая функция `вход -> выход`. В других языках это «анонимная функция» или `closure`. Примеры: `x -> x + 1`, `(x, y) -> x + y`, `x -> IF(x > 0, x, -x)`. Выражения передают в функции для массивов: `zip_with`, `transform`, `filter`, `reduce`, `array_sort`, `any_match`, `all_match` и `none_match`. Trino сам обходит массив и вызывает выражение на каждом элементе, поэтому цикл писать не нужно.

```sql
SELECT zip_with(ARRAY[1, 2, 6, 2, 5], ARRAY[3, 4, 2, 5, 7], (x, y) -> x + y) AS sums,
       transform(ARRAY[1, 2, 3], x -> x * x) AS squares,
       filter(ARRAY[5, -1, 3, -2], x -> x > 0) AS positives,
       reduce(ARRAY[1, 2, 3, 4], 0, (s, x) -> s + x, s -> s) AS total,
       any_match(ARRAY[1, 2, 3], x -> x > 2) AS has_big;
```

```text
       sums       |  squares  | positives | total | has_big
------------------+-----------+-----------+-------+---------
 [4, 6, 8, 7, 12] | [1, 4, 9] | [5, 3]    |    10 | true
(1 row)
```

## Гео-функции

Trino поддерживает геопространственный анализ. У функций префикс `ST_`, они следуют спецификациям SQL/MM и OpenGIS. Конструкторы создают объекты (`ST_Point`, `ST_Polygon`, `ST_GeometryFromText`), а функции сравнивают их: `ST_Contains`, `ST_Within`, `ST_Distance`, `ST_Area`. Книга даёт лишь обзор.

```sql
SELECT ST_Contains(ST_GeometryFromText('POLYGON ((0 0, 0 10, 10 10, 10 0, 0 0))'), ST_Point(5, 5)) AS inside,
       ST_Area(ST_GeometryFromText('POLYGON ((0 0, 0 10, 10 10, 10 0, 0 0))')) AS area,
       round(ST_Distance(to_spherical_geography(ST_Point(-122.33, 47.61)),
                         to_spherical_geography(ST_Point(-122.68, 45.52))) / 1000) AS km_seattle_portland;
```

```text
 inside | area  | km_seattle_portland
--------+-------+---------------------
 true   | 100.0 |               234.0
(1 row)
```

## Prepared statements

`Prepared statement` — это запрос, сохранённый в сессии. Его запускают много раз с разными параметрами. Создаёт его `PREPARE`, запускает `EXECUTE`. Параметры отмечены знаком `?` и передаются после `USING` в том же порядке. `DESCRIBE INPUT` и `DESCRIBE OUTPUT` показывают типы параметров и результата, ими пользуются клиенты `JDBC` и `ODBC`. `DEALLOCATE PREPARE` удаляет запрос, а при выходе из сессии он удаляется сам.

```sql
PREPARE big_orders FROM
SELECT orderpriority, count(*) AS orders
FROM tpch.tiny.orders
WHERE orderstatus = ? AND totalprice > ?
GROUP BY orderpriority
ORDER BY orderpriority;

EXECUTE big_orders USING 'F', 300000;

EXECUTE big_orders USING 'O', 300000;

DESCRIBE INPUT big_orders;

DEALLOCATE PREPARE big_orders;
```

```text
PREPARE
  orderpriority  | orders
-----------------+--------
 1-URGENT        |     50
 2-HIGH          |     59
 3-MEDIUM        |     50
 4-NOT SPECIFIED |     39
 5-LOW           |     70
(5 rows)
  orderpriority  | orders
-----------------+--------
 1-URGENT        |     49
 2-HIGH          |     46
 3-MEDIUM        |     39
 4-NOT SPECIFIED |     44
 5-LOW           |     59
(5 rows)
 Position |    Type
----------+------------
        0 | varchar(1)
        1 | double
(2 rows)
DEALLOCATE
```

В классических базах `PREPARE` разбирает и планирует запрос один раз, и это важная оптимизация, особенно для массовых `INSERT`. В Trino её нет: разбор и план строятся при каждом `EXECUTE`. Для аналитической нагрузки это не критично, а команду добавили ради клиентов `JDBC` и `ODBC`.

## Итоги главы

- Оператор — это короткая запись функции.
- Логика с `NULL` трёхзначная: `NULL AND NULL` — это `NULL`, а `FALSE AND NULL` — `FALSE`.
- `count(x)` и `avg(x)` пропускают `NULL`, а `count(*)` считает все строки.
- Для сложных строк нужны `regexp_*`, а для сравнения Unicode-текста — `normalize`.
- `UNNEST` превращает вложенные массивы в строки, по одному уровню за раз.
- `JSON` можно читать как есть, без перехода на строгие столбцы.
- Агрегат считает одно значение на набор строк, окно оставляет все строки и добавляет столбец.
- Приближённые функции (`approx_distinct`) дешевле точных и подходят для аналитики, но не для бухгалтерии.
- `PREPARE` в Trino удобен для клиентов, но не ускоряет запрос.

## Ключевые термины

| Термин | Значение |
|---|---|
| скалярная функция (`scalar function`) | Берёт значения одной строки, возвращает одно значение |
| агрегатная функция (`aggregate function`) | Сжимает набор строк в одно значение |
| оконная функция (`window function`) | Считает по окну строк, не сжимая строки |
| `UNNEST` | Раскрывает массив или `map` в строки |
| `HyperLogLog` (`HLL`) | Алгоритм и тип для приближённого числа уникальных значений |
| `prepared statement` | Запрос с параметрами `?`, сохранённый в сессии |

## Что это значит на практике

- Помните про `NULL` в условиях и агрегатах: `WHERE x <> 5` не вернёт строки, где `x` пустой.
- Сравнивайте текст из разных систем после `normalize`, иначе одинаковые на вид строки не совпадут.
- Для дашбордов с уникальными пользователями берите `approx_distinct`, для финансовых отчётов — `count(DISTINCT ...)`.
- Держите в таблицах по дням `HLL` вместо сырых идентификаторов, если нужна только оценка уникальных значений за период.
- Не рассчитывайте, что `PREPARE` ускорит запрос в Trino.

## Практика в Trino

Запустите Trino по инструкции из [главы 2](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/). Блоки идут по порядку.

### Шаг 1. Создаём данные

Таблица с «кликами» и строкой параметров. Остальные задания используют встроенный `tpch.tiny`.

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch09;
DROP TABLE IF EXISTS memory.ch09.clicks;
CREATE TABLE memory.ch09.clicks AS
SELECT * FROM (VALUES
  (1, 'userid=1&device=mobile&ref=email'),
  (2, 'userid=2&device=desktop'),
  (3, 'userid=3&device=mobile&ref=ads'),
  (4, 'userid=4&ref=email')
) AS t(id, query_string);
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 4 rows
```

### Шаг 2. Проверяем

Должно быть 4 клика.

```sql
SELECT count(*) AS clicks FROM memory.ch09.clicks;
```

```text
 clicks
--------
      4
(1 row)
```

### Задания

**Задание 1.** Для каждого `orderstatus` посчитайте число заказов и их долю в процентах от всех (одна цифра после запятой). Подсказка: `sum(count(*)) OVER ()`.

<details><summary>Решение</summary>

```sql
SELECT orderstatus, count(*) AS orders,
       CAST(round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS double) AS share_pct
FROM tpch.tiny.orders
GROUP BY orderstatus
ORDER BY orderstatus;
```

```text
 orderstatus | orders | share_pct
-------------+--------+-----------
 F           |   7304 |      48.7
 O           |   7333 |      48.9
 P           |    363 |       2.4
(3 rows)
```

Окно `OVER ()` берёт сумму по всем группам уже после `GROUP BY`, поэтому доли в сумме дают 100%.

</details>

**Задание 2.** Для каждого `orderpriority` сравните точное число клиентов и `approx_distinct`. Посчитайте ошибку в процентах.

<details><summary>Решение</summary>

```sql
SELECT orderpriority,
       count(DISTINCT custkey) AS exact_customers,
       approx_distinct(custkey) AS approx_customers,
       CAST(round(100.0 * abs(approx_distinct(custkey) - count(DISTINCT custkey)) / count(DISTINCT custkey), 2) AS double) AS error_pct
FROM tpch.tiny.orders
GROUP BY orderpriority
ORDER BY orderpriority;
```

```text
  orderpriority  | exact_customers | approx_customers | error_pct
-----------------+-----------------+------------------+-----------
 1-URGENT        |             923 |              907 |      1.73
 2-HIGH          |             932 |              931 |      0.11
 3-MEDIUM        |             929 |              929 |       0.0
 4-NOT SPECIFIED |             921 |              912 |      0.98
 5-LOW           |             922 |              904 |      1.95
(5 rows)
```

Ошибка меньше 2%. Чем больше уникальных значений и данных, тем ценнее экономия памяти.

</details>

**Задание 3.** В таблице `memory.ch09.clicks` разберите `query_string` через `split_to_map` и посчитайте клики по устройствам. Если устройства нет, пишите `unknown`.

<details><summary>Решение</summary>

```sql
SELECT coalesce(element_at(split_to_map(query_string, '&', '='), 'device'), 'unknown') AS device,
       count(*) AS clicks
FROM memory.ch09.clicks
GROUP BY 1
ORDER BY 1;
```

```text
 device  | clicks
---------+--------
 desktop |      1
 mobile  |      2
 unknown |      1
(3 rows)
```

`element_at` возвращает `NULL` для отсутствующего ключа, а `coalesce` заменяет его на `unknown`.

</details>

## Вопросы для самопроверки

1. Почему `NULL AND NULL` даёт `NULL`, а не `TRUE`? Какой случай с `NULL` всё же даёт определённый ответ?
2. Чем `regexp_like` отличается от `LIKE`?
3. Зачем нужна `normalize` при сравнении строк и когда нужна форма `NFKC`?
4. Чем оконная функция отличается от `GROUP BY` и когда вы выберете окно?
5. Когда `approx_distinct` лучше `count(DISTINCT ...)`, а когда его нельзя использовать?
6. Чем `PREPARE` в Trino отличается от классической базы?

Предыдущая: [SQL в Trino](/book-summaries/engineering/trino-the-definitive-guide/08-using-sql/). Следующая: [Безопасность](/book-summaries/engineering/trino-the-definitive-guide/10-security/).
