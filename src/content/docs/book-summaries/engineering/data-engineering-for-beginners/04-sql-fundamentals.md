---
title: "Data Engineering for Beginners, глава 4: Основы SQL"
head:
  - tag: title
    content: "Основы SQL: SELECT, JOIN, оконные функции | Инжиниринг Данных"
description: "Конспект главы 4 Data Engineering for Beginners на русском. SELECT, WHERE, GROUP BY, JOIN, подзапросы, CTE, оконные функции и практика в DuckDB."
sidebar:
  order: 4
  label: "4. Основы SQL"
tags:
  - books
  - sql
  - data-engineering
---

**Главная мысль:** `SQL` — язык, на котором дата-инженер задаёт вопросы реляционной базе и поручает ей работу. Почти все задачи решают пять групп конструкций: выбор и фильтрация, агрегация, `JOIN`, подзапросы и оконные функции. Запрос должен быть не только верным, но и читаемым и быстрым.

## О чём глава

В [главе 3](/book-summaries/engineering/data-engineering-for-beginners/03-database-fundamentals/) мы разобрали, как устроены реляционные базы. Теперь книга учит работать с ними через SQL. Автор уверен, что SQL станет главным инструментом дата-инженера: для любой выгрузки, преобразования данных и `pipeline` нужны запросы. Мы пройдём `SELECT` и фильтры, агрегаты, четыре вида `JOIN`, подзапросы, `CTE`, операции над множествами, оконные функции и советы по чистому SQL.

![Порядок обработки SQL-запроса: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT](/assets/data-engineering-for-beginners/ch04-query-order.png)

Схема читается по стрелкам: сначала база берёт таблицы и отбрасывает строки, потом собирает и фильтрует группы, и только в конце сортирует и обрезает результат.

> **Пояснение:** книга использует SQL Server, у нас все примеры переписаны под DuckDB: это бесплатная база без установки сервера. Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org) и вставляйте блоки по порядку, в одной сессии. Отличия от SQL Server: `LIMIT` вместо `TOP` и явный `NULLS LAST` при сортировке.

## Что такое SQL и наши таблицы

`SQL` — это язык программирования для общения с данными в реляционных базах. Через него вы задаёте базе вопросы и отдаёте команды. Почти все примеры главы идут на двух таблицах: `customers` (клиенты) и `orders` (заказы). Заказ 104 ссылается на клиента 5, которого в `customers` нет: эта «сирота» нужна, чтобы показать разницу между видами `JOIN`.

```sql
CREATE TABLE customers (
    customer_id   INT PRIMARY KEY,
    customer_name VARCHAR,
    status        VARCHAR
);
INSERT INTO customers VALUES
    (1, 'Ada Herbert', 'Gold'), (2, 'Grace Turing', 'Gold'),
    (3, 'Alan Hopper', 'Bronze'), (4, 'Margaret Bill', 'Silver');

CREATE TABLE orders (
    order_id         INT PRIMARY KEY,
    customer_id      INT,
    total_amount     DECIMAL(10, 2),
    shipping_country VARCHAR,
    payment_method   VARCHAR,
    shipped_date     DATE
);
INSERT INTO orders VALUES
    (101, 1, 200.00, 'USA',    'Credit', '2025-01-02'),
    (102, 1, 100.00, 'UK',     'Credit', '2025-02-15'),
    (103, 2, 400.00, 'USA',    'Coupon', '2025-01-30'),
    (104, 5, 150.00, 'Canada', 'Credit', NULL);

SELECT * FROM orders;
```

```text
┌──────────┬─────────────┬───────────────┬──────────────────┬────────────────┬──────────────┐
│ order_id │ customer_id │ total_amount  │ shipping_country │ payment_method │ shipped_date │
│  int32   │    int32    │ decimal(10,2) │     varchar      │    varchar     │     date     │
├──────────┼─────────────┼───────────────┼──────────────────┼────────────────┼──────────────┤
│      101 │           1 │        200.00 │ USA              │ Credit         │ 2025-01-02   │
│      102 │           1 │        100.00 │ UK               │ Credit         │ 2025-02-15   │
│      103 │           2 │        400.00 │ USA              │ Coupon         │ 2025-01-30   │
│      104 │           5 │        150.00 │ Canada           │ Credit         │ NULL         │
└──────────┴─────────────┴───────────────┴──────────────────┴────────────────┴──────────────┘
```

## Базовые конструкции

### SELECT и AS

`SELECT` достаёт данные из таблицы: перечислите нужные столбцы или поставьте `*` для всех. Запрос читается так: `SELECT` говорит, что показать, а `FROM` — откуда взять. `AS` даёт столбцу временное имя — псевдоним (`alias`), чтобы вывод читался легче.

```sql
SELECT order_id, total_amount AS amount_paid
FROM orders;
```

```text
┌──────────┬───────────────┐
│ order_id │  amount_paid  │
│  int32   │ decimal(10,2) │
├──────────┼───────────────┤
│      101 │        200.00 │
│      102 │        100.00 │
│      103 │        400.00 │
│      104 │        150.00 │
└──────────┴───────────────┘
```

### WHERE и операторы сравнения

`WHERE` оставляет только те строки, которые подходят под условие. Так вы забираете из таблицы ровно те данные, которые нужны. В условиях работают операторы `=`, `<>` (или `!=`), `>`, `<`, `>=` и `<=`. Текстовые значения пишут в одинарных кавычках, например `'USA'`.

```sql
SELECT order_id, total_amount
FROM orders
WHERE total_amount > 100;
```

```text
┌──────────┬───────────────┐
│ order_id │ total_amount  │
│  int32   │ decimal(10,2) │
├──────────┼───────────────┤
│      101 │        200.00 │
│      103 │        400.00 │
│      104 │        150.00 │
└──────────┴───────────────┘
```

Ещё три оператора упрощают условия:

- `LIKE` ищет по шаблону. Знак `%` заменяет любое число символов, в том числе ноль, а `_` — ровно один символ.
- `IN` сверяет значение со списком и заменяет цепочку из `OR`.
- `BETWEEN` берёт диапазон, причём обе границы входят в него. Он удобен для дат.

```sql
SELECT order_id, payment_method FROM orders WHERE payment_method LIKE 'Credit%';
SELECT customer_name FROM customers WHERE customer_name LIKE '_da%';
SELECT customer_name, status FROM customers WHERE status IN ('Gold', 'Bronze');
SELECT order_id, shipped_date FROM orders
WHERE shipped_date BETWEEN '2025-01-01' AND '2025-01-31';
```

```text
┌──────────┬────────────────┐
│ order_id │ payment_method │
│  int32   │    varchar     │
├──────────┼────────────────┤
│      101 │ Credit         │
│      102 │ Credit         │
│      104 │ Credit         │
└──────────┴────────────────┘
┌───────────────┐
│ customer_name │
│    varchar    │
├───────────────┤
│ Ada Herbert   │
└───────────────┘
┌───────────────┬─────────┐
│ customer_name │ status  │
│    varchar    │ varchar │
├───────────────┼─────────┤
│ Ada Herbert   │ Gold    │
│ Grace Turing  │ Gold    │
│ Alan Hopper   │ Bronze  │
└───────────────┴─────────┘
┌──────────┬──────────────┐
│ order_id │ shipped_date │
│  int32   │     date     │
├──────────┼──────────────┤
│      101 │ 2025-01-02   │
│      103 │ 2025-01-30   │
└──────────┴──────────────┘
```

### Логические операторы и NULL

Логические операторы собирают составные условия. `AND` верно, только если верны оба условия, `OR` — если верно хотя бы одно, а `NOT` переворачивает условие. Кроме `TRUE` и `FALSE`, у условия есть третий исход, `UNKNOWN`: он появляется, когда в сравнении участвует `NULL`, а `WHERE` пропускает только `TRUE`.

`NULL` — это пропущенное или не записанное значение. Сравнивать его через `=` нельзя: для этого есть `IS NULL` и `IS NOT NULL`. У нас `NULL` в `shipped_date` означает, что заказ ещё не отгружен. Поэтому даже `shipped_date != '2025-01-02'` не вернёт заказ 104: сравнение с `NULL` даёт `UNKNOWN`.

```sql
SELECT order_id, shipping_country, payment_method
FROM orders
WHERE payment_method = 'Credit' AND shipping_country = 'USA';

SELECT order_id, payment_method FROM orders WHERE NOT payment_method = 'Credit';

SELECT order_id, shipped_date FROM orders WHERE shipped_date IS NULL;
```

```text
┌──────────┬──────────────────┬────────────────┐
│ order_id │ shipping_country │ payment_method │
│  int32   │     varchar      │    varchar     │
├──────────┼──────────────────┼────────────────┤
│      101 │ USA              │ Credit         │
└──────────┴──────────────────┴────────────────┘
┌──────────┬────────────────┐
│ order_id │ payment_method │
│  int32   │    varchar     │
├──────────┼────────────────┤
│      103 │ Coupon         │
└──────────┴────────────────┘
┌──────────┬──────────────┐
│ order_id │ shipped_date │
│  int32   │     date     │
├──────────┼──────────────┤
│      104 │ NULL         │
└──────────┴──────────────┘
```

### Сортировка и ограничение

`ORDER BY` сортирует результат по возрастанию (`ASC`, это значение по умолчанию) или по убыванию (`DESC`). Чтобы вернуть только первые строки, пишут `LIMIT`. В SQL Server для этого служит `TOP`: синтаксис зависит от базы. От базы зависит и место `NULL` при сортировке, поэтому мы пишем `NULLS LAST` явно.

```sql
SELECT order_id, total_amount FROM orders ORDER BY total_amount DESC LIMIT 2;
SELECT order_id, shipped_date FROM orders ORDER BY shipped_date DESC NULLS LAST;
```

```text
┌──────────┬───────────────┐
│ order_id │ total_amount  │
│  int32   │ decimal(10,2) │
├──────────┼───────────────┤
│      103 │        400.00 │
│      101 │        200.00 │
└──────────┴───────────────┘
┌──────────┬──────────────┐
│ order_id │ shipped_date │
│  int32   │     date     │
├──────────┼──────────────┤
│      102 │ 2025-02-15   │
│      103 │ 2025-01-30   │
│      101 │ 2025-01-02   │
│      104 │ NULL         │
└──────────┴──────────────┘
```

## Агрегатные функции

Агрегатная функция считает по набору строк одно значение. Их часто используют в отчётах, сводках и дашбордах. Это `COUNT` (число строк, `COUNT(*)` считает все), `SUM`, `AVG`, `MIN` и `MAX`.

```sql
SELECT COUNT(*)          AS orders_cnt,
       SUM(total_amount) AS revenue,
       AVG(total_amount) AS avg_order,
       MIN(total_amount) AS min_order,
       MAX(total_amount) AS max_order
FROM orders;
```

```text
┌────────────┬───────────────┬───────────┬───────────────┬───────────────┐
│ orders_cnt │    revenue    │ avg_order │   min_order   │   max_order   │
│   int64    │ decimal(38,2) │  double   │ decimal(10,2) │ decimal(10,2) │
├────────────┼───────────────┼───────────┼───────────────┼───────────────┤
│          4 │        850.00 │     212.5 │        100.00 │        400.00 │
└────────────┴───────────────┴───────────┴───────────────┴───────────────┘
```

> **Пояснение:** `COUNT(*)` считает все строки, а `COUNT(столбец)` пропускает `NULL`. Поэтому `COUNT(shipped_date)` вернёт 3, а `COUNT(*)` — 4.

### GROUP BY и HAVING

`GROUP BY` собирает строки с одинаковыми значениями в группы, и агрегат считается для каждой группы отдельно. Это как сказать базе: «сгруппируй данные по клиенту или по стране и дай итог по каждой группе». Автор предупреждает: каждый столбец в `SELECT`, который не стоит внутри агрегата, обязан быть и в `GROUP BY`.

`HAVING` фильтрует уже готовые группы по агрегату, а `WHERE` отбрасывает отдельные строки до группировки. Агрегаты в `WHERE` писать нельзя, поэтому для них нужен `HAVING`. На схеме порядка выполнения выше тоже видно: фильтр строк стоит до группировки, а фильтр групп — после.

```sql
SELECT shipping_country, COUNT(*) AS order_count
FROM orders
GROUP BY shipping_country
ORDER BY shipping_country;

SELECT customer_id, SUM(total_amount) AS total_spent
FROM orders
GROUP BY customer_id
HAVING SUM(total_amount) > 200
ORDER BY customer_id;
```

```text
┌──────────────────┬─────────────┐
│ shipping_country │ order_count │
│     varchar      │    int64    │
├──────────────────┼─────────────┤
│ Canada           │           1 │
│ UK               │           1 │
│ USA              │           2 │
└──────────────────┴─────────────┘
┌─────────────┬───────────────┐
│ customer_id │  total_spent  │
│    int32    │ decimal(38,2) │
├─────────────┼───────────────┤
│           1 │        300.00 │
│           2 │        400.00 │
└─────────────┴───────────────┘
```

Порог в 200 проходят клиент 1 (всего 300) и клиент 2 (400), а клиент 5 с 150 отсеян.

## JOIN: соединяем таблицы

Допустим, нужно узнать имя клиента, который сделал заказ. Имя лежит в `customers`, а заказ — в `orders`, поэтому без объединения таблиц не обойтись. `JOIN` соединяет строки по связанному столбцу, обычно по ID: это `foreign key` из главы 3. Книга разбирает четыре основных вида. В запросах ниже буквы `o` и `c` — это псевдонимы таблиц, они сокращают запись.

![Четыре вида JOIN на таблицах customers и orders: сколько строк даёт каждый](/assets/data-engineering-for-beginners/ch04-joins.png)

Сверху две таблицы, связанные по `customer_id`. Ниже для каждого вида `JOIN` указано, какие строки он оставляет.

`INNER JOIN` — самый частый вид. Он возвращает только строки, у которых есть пара в обеих таблицах. Alan и Margaret не попадут в результат, потому что у них нет заказов, а заказ 104 пропадёт, потому что клиента 5 нет.

```sql
SELECT o.order_id, c.customer_name, o.total_amount
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id
ORDER BY o.order_id;
```

```text
┌──────────┬───────────────┬───────────────┐
│ order_id │ customer_name │ total_amount  │
│  int32   │    varchar    │ decimal(10,2) │
├──────────┼───────────────┼───────────────┤
│      101 │ Ada Herbert   │        200.00 │
│      102 │ Ada Herbert   │        100.00 │
│      103 │ Grace Turing  │        400.00 │
└──────────┴───────────────┴───────────────┘
```

`LEFT JOIN` возвращает все строки левой таблицы, а там, где пары нет, ставит `NULL`. С ним находят клиентов, которые зарегистрировались, но ничего не купили, и, например, запускают для них рассылку.

```sql
SELECT c.customer_id, c.customer_name, o.order_id, o.total_amount
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
ORDER BY c.customer_id, o.order_id;
```

```text
┌─────────────┬───────────────┬──────────┬───────────────┐
│ customer_id │ customer_name │ order_id │ total_amount  │
│    int32    │    varchar    │  int32   │ decimal(10,2) │
├─────────────┼───────────────┼──────────┼───────────────┤
│           1 │ Ada Herbert   │      101 │        200.00 │
│           1 │ Ada Herbert   │      102 │        100.00 │
│           2 │ Grace Turing  │      103 │        400.00 │
│           3 │ Alan Hopper   │     NULL │          NULL │
│           4 │ Margaret Bill │     NULL │          NULL │
└─────────────┴───────────────┴──────────┴───────────────┘
```

`RIGHT JOIN` — зеркало `LEFT JOIN`: он сохраняет все строки правой таблицы. Автор использует его реже, но приводит сценарий. После миграции из старой системы у части заказов потерялись профили клиентов, и команде нужен список всех заказов, чтобы разобраться.

```sql
SELECT c.customer_name, o.order_id, o.total_amount
FROM customers c
RIGHT JOIN orders o ON c.customer_id = o.customer_id
ORDER BY o.order_id;
```

```text
┌───────────────┬──────────┬───────────────┐
│ customer_name │ order_id │ total_amount  │
│    varchar    │  int32   │ decimal(10,2) │
├───────────────┼──────────┼───────────────┤
│ Ada Herbert   │      101 │        200.00 │
│ Ada Herbert   │      102 │        100.00 │
│ Grace Turing  │      103 │        400.00 │
│ NULL          │      104 │        150.00 │
└───────────────┴──────────┴───────────────┘
```

`FULL OUTER JOIN` оставляет все строки обеих таблиц и ставит `NULL` с любой стороны, где пары нет. Он нужен для отчёта о расхождениях: видно и клиентов без заказов, и заказы без клиентов.

```sql
SELECT c.customer_name, o.order_id, o.total_amount
FROM customers c
FULL OUTER JOIN orders o ON c.customer_id = o.customer_id
ORDER BY c.customer_id NULLS LAST, o.order_id;
```

```text
┌───────────────┬──────────┬───────────────┐
│ customer_name │ order_id │ total_amount  │
│    varchar    │  int32   │ decimal(10,2) │
├───────────────┼──────────┼───────────────┤
│ Ada Herbert   │      101 │        200.00 │
│ Ada Herbert   │      102 │        100.00 │
│ Grace Turing  │      103 │        400.00 │
│ Alan Hopper   │     NULL │          NULL │
│ Margaret Bill │     NULL │          NULL │
│ NULL          │      104 │        150.00 │
└───────────────┴──────────┴───────────────┘
```

## Подзапросы и CTE

Допустим, нужен клиент с самым большим заказом. Простым запросом такую задачу не решить: сначала надо найти максимум, а потом клиента, который его сделал. Здесь помогает подзапрос (`subquery`) — запрос внутри другого запроса. Он возвращает промежуточный результат: максимум, отфильтрованный список или посчитанную метрику.

```sql
SELECT c.customer_name, o.order_id, o.total_amount
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.total_amount = (SELECT MAX(total_amount) FROM orders);
```

```text
┌───────────────┬──────────┬───────────────┐
│ customer_name │ order_id │ total_amount  │
│    varchar    │  int32   │ decimal(10,2) │
├───────────────┼──────────┼───────────────┤
│ Grace Turing  │      103 │        400.00 │
└───────────────┴──────────┴───────────────┘
```

База сначала выполняет внутренний запрос в скобках и получает наибольшую сумму, 400. Потом внешний запрос оставляет заказы с этой суммой, и ответом становится Grace Turing с заказом 103. Подзапрос хорош для быстрых разовых фильтров. Но если подзапрос сложный или повторяется несколько раз, запрос трудно читать.

Тогда берут `CTE` (`common table expression`) — именованный временный результат, который задают в начале запроса словом `WITH`. Логику пишут один раз и дальше вызывают по имени, поэтому запрос легче читать, отлаживать и поддерживать. Книга показывает это на среднем чеке: с подзапросами его пришлось бы считать в каждом запросе заново.

```sql
WITH avg_order AS (
    SELECT AVG(total_amount) AS average_amount FROM orders
)
SELECT o.order_id, o.total_amount
FROM orders o, avg_order a
WHERE o.total_amount >= a.average_amount;
```

```text
┌──────────┬───────────────┐
│ order_id │ total_amount  │
│  int32   │ decimal(10,2) │
├──────────┼───────────────┤
│      103 │        400.00 │
└──────────┴───────────────┘
```

Средний заказ равен 212,5, и выше него только заказ 103 на 400.

## Операции над множествами

Операции над множествами собирают результаты двух запросов в один и работают с ними как с математическими множествами: `UNION`, `INTERSECT`, `EXCEPT`. У запросов должно быть одинаковое число столбцов с совместимыми типами. Строки сравниваются по позиции столбцов, поэтому порядок столбцов важен.

- `UNION` возвращает все разные строки из обоих запросов, дубли убираются.
- `UNION ALL` оставляет все строки вместе с дублями. Он быстрее, потому что не ищет дубли.
- `INTERSECT` возвращает строки, которые есть в обоих запросах.
- `EXCEPT` возвращает строки первого запроса, которых нет во втором.

```sql
SELECT customer_id FROM customers UNION     SELECT customer_id FROM orders ORDER BY customer_id;
SELECT customer_id FROM customers INTERSECT SELECT customer_id FROM orders ORDER BY customer_id;
SELECT customer_id FROM customers EXCEPT    SELECT customer_id FROM orders ORDER BY customer_id;
SELECT COUNT(*) AS union_all_rows FROM (
    SELECT customer_id FROM customers UNION ALL SELECT customer_id FROM orders
);
```

```text
┌─────────────┐
│ customer_id │
│    int32    │
├─────────────┤
│           1 │
│           2 │
│           3 │
│           4 │
│           5 │
└─────────────┘
┌─────────────┐
│ customer_id │
│    int32    │
├─────────────┤
│           1 │
│           2 │
└─────────────┘
┌─────────────┐
│ customer_id │
│    int32    │
├─────────────┤
│           3 │
│           4 │
└─────────────┘
┌────────────────┐
│ union_all_rows │
│     int64      │
├────────────────┤
│              8 │
└────────────────┘
```

`INTERSECT` даёт клиентов с заказами (1 и 2), `EXCEPT` — клиентов без заказов (3 и 4). `UNION ALL` вернул 8 строк, а `UNION` — 5 разных ID.

## Оконные функции

Оконная функция (`window function`) считает по набору строк, связанных с текущей, но не схлопывает строки, как `GROUP BY`. Поэтому в результате остаётся каждая строка с деталями, а рядом лежит групповой итог. Книга делит их на три типа: ранжирование, агрегаты и функции значений.

![GROUP BY сжимает 8 строк в 2, а оконная функция оставляет все 8 строк и добавляет итог региона](/assets/data-engineering-for-beginners/ch04-group-vs-window.png)

Сверху `GROUP BY`: строки превращаются в одну на регион. Снизу окно: строк по-прежнему восемь, у каждой есть итог её региона.

Окно описывает конструкция `OVER (...)`. `PARTITION BY` делит строки на группы и начинает счёт заново для каждой, а `ORDER BY` задаёт порядок внутри группы.

### Ранжирование

Ранжирование ставит каждой строке место внутри группы. Оно отвечает на вопросы вроде «кто три лучших продавца в каждом регионе». Для примера возьмём таблицу продаж сотрудников.

- `ROW_NUMBER()` даёт уникальный номер, даже если значения равны.
- `RANK()` даёт равным значениям один ранг и пропускает следующие: после двух вторых мест идёт четвёртое. Так считают турниры: если двое поделили второе место, третьего нет.
- `DENSE_RANK()` тоже даёт равный ранг, но без пропусков: 1, 2, 2, 3.

```sql
CREATE TABLE staff_sales AS
SELECT * FROM (VALUES
    ('David', 'West', 900), ('Eve', 'West', 800), ('Frank', 'West', 800), ('Grace', 'West', 700),
    ('Bob', 'East', 600), ('Alice', 'East', 500), ('Charlie', 'East', 500), ('Hannah', 'East', 400)
) t(employee, region, sales);

SELECT employee, region, sales,
       ROW_NUMBER() OVER (PARTITION BY region ORDER BY sales DESC, employee) AS row_num,
       RANK()       OVER (PARTITION BY region ORDER BY sales DESC)           AS rnk,
       DENSE_RANK() OVER (PARTITION BY region ORDER BY sales DESC)           AS dense_rnk
FROM staff_sales
ORDER BY region DESC, sales DESC, employee;
```

```text
┌──────────┬─────────┬───────┬─────────┬───────┬───────────┐
│ employee │ region  │ sales │ row_num │  rnk  │ dense_rnk │
│ varchar  │ varchar │ int32 │  int64  │ int64 │   int64   │
├──────────┼─────────┼───────┼─────────┼───────┼───────────┤
│ David    │ West    │   900 │       1 │     1 │         1 │
│ Eve      │ West    │   800 │       2 │     2 │         2 │
│ Frank    │ West    │   800 │       3 │     2 │         2 │
│ Grace    │ West    │   700 │       4 │     4 │         3 │
│ Bob      │ East    │   600 │       1 │     1 │         1 │
│ Alice    │ East    │   500 │       2 │     2 │         2 │
│ Charlie  │ East    │   500 │       3 │     2 │         2 │
│ Hannah   │ East    │   400 │       4 │     4 │         3 │
└──────────┴─────────┴───────┴─────────┴───────┴───────────┘
```

![Сравнение ROW_NUMBER, RANK и DENSE_RANK при ничьей: у Eve и Frank по 800](/assets/data-engineering-for-beginners/ch04-rank-ties.png)

В регионе West у Eve и Frank по 800. `ROW_NUMBER` всё равно различает их, `RANK` пропускает место 3, а `DENSE_RANK` не оставляет дыр.

### Агрегатные функции в окне

`SUM`, `AVG` и другие агрегаты в окне тоже не схлопывают строки: каждая строка получает значение своей группы. Так удобно сравнить сотрудника со средним по региону и сохранить все детали.

```sql
SELECT employee, region, sales,
       SUM(sales) OVER (PARTITION BY region) AS total_region,
       AVG(sales) OVER (PARTITION BY region) AS avg_region
FROM staff_sales
ORDER BY region DESC, sales DESC, employee;
```

```text
┌──────────┬─────────┬───────┬──────────────┬────────────┐
│ employee │ region  │ sales │ total_region │ avg_region │
│ varchar  │ varchar │ int32 │    int128    │   double   │
├──────────┼─────────┼───────┼──────────────┼────────────┤
│ David    │ West    │   900 │         3200 │      800.0 │
│ Eve      │ West    │   800 │         3200 │      800.0 │
│ Frank    │ West    │   800 │         3200 │      800.0 │
│ Grace    │ West    │   700 │         3200 │      800.0 │
│ Bob      │ East    │   600 │         2000 │      500.0 │
│ Alice    │ East    │   500 │         2000 │      500.0 │
│ Charlie  │ East    │   500 │         2000 │      500.0 │
│ Hannah   │ East    │   400 │         2000 │      500.0 │
└──────────┴─────────┴───────┴──────────────┴────────────┘
```

В West итог региона равен 3200, а среднее 800.

### Функции значений: LAG и LEAD

Функции значений берут значение из другой строки, не соединяя таблицу саму с собой. `LAG()` смотрит на предыдущую строку. Можно задать, на сколько строк назад смотреть (по умолчанию на одну), и значение, которое вернётся, если такой строки нет. `LEAD()` смотрит на следующую. Они нужны, чтобы сравнивать месяц с предыдущим и искать тренды.

```sql
CREATE TABLE monthly_sales AS
SELECT * FROM (VALUES
    (DATE '2025-01-01', 1000), (DATE '2025-02-01', 1200), (DATE '2025-03-01', 1100)
) t(month_start, sales);

SELECT month_start, sales,
       LAG(sales)  OVER (ORDER BY month_start) AS prev_sales,
       LEAD(sales) OVER (ORDER BY month_start) AS next_sales
FROM monthly_sales;
```

```text
┌─────────────┬───────┬────────────┬────────────┐
│ month_start │ sales │ prev_sales │ next_sales │
│    date     │ int32 │   int32    │   int32    │
├─────────────┼───────┼────────────┼────────────┤
│ 2025-01-01  │  1000 │       NULL │       1200 │
│ 2025-02-01  │  1200 │       1000 │       1100 │
│ 2025-03-01  │  1100 │       1200 │       NULL │
└─────────────┴───────┴────────────┴────────────┘
```

У января нет предыдущего месяца, поэтому `LAG` там даёт `NULL`. У марта нет следующего, и `LEAD` даёт `NULL`.

## Лаба: SQL Server и первые запросы

Книга предлагает поставить бесплатный SQL Server Express и клиент SSMS, создать базу `RetailStoreDB`, построить таблицы через `CREATE TABLE`, наполнить их через `INSERT INTO` и прогнать запросы главы. Нам установка не нужна: те же команды работают в DuckDB, а таблицы уже созданы в начале главы.

> **Пояснение:** в книжном `CREATE TABLE Orders` стоит `FOREIGN KEY` на `customers`. Тогда вставка заказа 104 с несуществующим клиентом 5 завершилась бы ошибкой. Поэтому мы ключ не создаём.

## Чистый и быстрый SQL

Эффективный SQL даёт не только верный результат, но и быстрый ответ при малой нагрузке на базу. Автор советует пять привычек:

- **Пишите ясно.** Единый формат, ключевые слова заглавными, отступы, понятные имена таблиц и столбцов и никаких непонятных или слишком коротких псевдонимов.
- **Избегайте `SELECT *`.** Лишние столбцы тратят ввод-вывод и память и скрывают, что именно нужно запросу.
- **Фильтруйте и ограничивайте рано.** Фильтр до `JOIN` и агрегации уменьшает число обрабатываемых строк, а `LIMIT` не даёт обрабатывать лишнее.
- **Разбивайте сложную логику на `CTE` и подзапросы.** Так проще отлаживать и менять запрос, но следите за скоростью, если один `CTE` вызывают много раз.
- **Проверяйте.** Не считайте запрос быстрым, пока не прогнали его на большом объёме данных и не посмотрели, как база его выполняет (план выполнения).

## Итоги главы

- `SQL` — язык общения с реляционными базами, и он главный инструмент дата-инженера.
- `SELECT` выбирает столбцы, `WHERE` фильтрует строки, `AND`, `OR` и `NOT` объединяют условия.
- `NULL` проверяют только через `IS NULL`, а `ORDER BY` и `LIMIT` сортируют и обрезают результат.
- Агрегаты считают одно значение по группе, `GROUP BY` задаёт группы, `HAVING` фильтрует группы.
- `INNER`, `LEFT`, `RIGHT` и `FULL OUTER JOIN` по-разному обходятся со строками без пары.
- Подзапрос — запрос внутри запроса, а `CTE` даёт ему имя и делает код читаемым.
- `UNION`, `INTERSECT` и `EXCEPT` объединяют, пересекают и вычитают результаты запросов, а оконные функции считают по группе и сохраняют все строки.
- Чистый SQL: ясные имена, без `SELECT *`, ранние фильтры, проверка на большом объёме данных.

## Ключевые термины

| Термин | Значение |
|---|---|
| псевдоним (`alias`) | Временное имя столбца или таблицы, задаётся через `AS` |
| `NULL` | Пропущенное значение; ищется через `IS NULL` |
| агрегатная функция | Считает одно значение по набору строк: `COUNT`, `SUM`, `AVG`, `MIN`, `MAX` |
| `JOIN` | Соединение строк двух таблиц по связанному столбцу |
| подзапрос (`subquery`) | Запрос внутри другого запроса |
| оконная функция (`window function`) | Считает по связанным строкам, не сжимая их |

## Что это значит на практике

- Выбирайте только нужные столбцы и фильтруйте рано: в `pipeline` каждая лишняя строка стоит времени и денег.
- Проверяйте `NULL` явно: сравнение `= NULL` не находит ничего.
- Для поиска «потерянных» данных после миграции используйте `LEFT JOIN ... IS NULL` или `EXCEPT`.
- Для «топ N в группе» и сравнения с предыдущим периодом берите оконные функции, а не самосоединение.

## Практика в DuckDB

Таблицы из этой главы уже созданы выше, блоки идут по порядку в одной сессии. Все запросы главы лежат в `scripts/de-for-beginners-code/ch04_sql_examples.sql`.

### Шаг 1. Проверяем данные

```sql
SELECT (SELECT COUNT(*) FROM customers) AS customers_cnt,
       (SELECT COUNT(*) FROM orders)    AS orders_cnt,
       (SELECT COUNT(*) FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        WHERE c.customer_id IS NULL)    AS orphan_orders;
```

```text
┌───────────────┬────────────┬───────────────┐
│ customers_cnt │ orders_cnt │ orphan_orders │
│     int64     │   int64    │     int64     │
├───────────────┼────────────┼───────────────┤
│             4 │          4 │             1 │
└───────────────┴────────────┴───────────────┘
```

Должно быть 4 клиента, 4 заказа и 1 заказ-сирота.

### Задания

**1.** Найдите клиентов, которые не сделали ни одного заказа, двумя способами: через `LEFT JOIN` и через `EXCEPT`.

<details>
<summary>Решение</summary>

```sql
SELECT c.customer_name
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id;

SELECT customer_name FROM customers
WHERE customer_id IN (
    SELECT customer_id FROM customers EXCEPT SELECT customer_id FROM orders
)
ORDER BY customer_id;
```

```text
┌───────────────┐
│ customer_name │
│    varchar    │
├───────────────┤
│ Alan Hopper   │
│ Margaret Bill │
└───────────────┘
┌───────────────┐
│ customer_name │
│    varchar    │
├───────────────┤
│ Alan Hopper   │
│ Margaret Bill │
└───────────────┘
```

Оба запроса вернут Alan Hopper и Margaret Bill.
</details>

**2.** Покажите для каждого заказа его долю в сумме всех заказов своего клиента (в процентах, с одним знаком после запятой).

<details>
<summary>Решение</summary>

```sql
SELECT order_id, customer_id, total_amount,
       ROUND(100 * total_amount / SUM(total_amount) OVER (PARTITION BY customer_id), 1) AS share_pct
FROM orders
ORDER BY order_id;
```

```text
┌──────────┬─────────────┬───────────────┬───────────┐
│ order_id │ customer_id │ total_amount  │ share_pct │
│  int32   │    int32    │ decimal(10,2) │  double   │
├──────────┼─────────────┼───────────────┼───────────┤
│      101 │           1 │        200.00 │      66.7 │
│      102 │           1 │        100.00 │      33.3 │
│      103 │           2 │        400.00 │     100.0 │
│      104 │           5 │        150.00 │     100.0 │
└──────────┴─────────────┴───────────────┴───────────┘
```

Оконная `SUM` сохраняет все строки: у клиента 1 доли 66,7% и 33,3%.
</details>

**3.** Выведите самый дорогой заказ каждого клиента. Используйте `CTE` и `ROW_NUMBER`.

<details>
<summary>Решение</summary>

```sql
WITH ranked AS (
    SELECT order_id, customer_id, total_amount,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY total_amount DESC) AS rn
    FROM orders
)
SELECT order_id, customer_id, total_amount
FROM ranked
WHERE rn = 1
ORDER BY customer_id;
```

```text
┌──────────┬─────────────┬───────────────┐
│ order_id │ customer_id │ total_amount  │
│  int32   │    int32    │ decimal(10,2) │
├──────────┼─────────────┼───────────────┤
│      101 │           1 │        200.00 │
│      103 │           2 │        400.00 │
│      104 │           5 │        150.00 │
└──────────┴─────────────┴───────────────┘
```

Номер строки нельзя фильтровать в том же `SELECT`, поэтому ранжирование вынесено в `CTE`.
</details>

## Вопросы для самопроверки

1. Почему агрегат нельзя писать в `WHERE`, и чем тогда `HAVING` отличается от `WHERE`?
2. Почему `WHERE shipped_date = NULL` ничего не вернёт, и как правильно искать пропуски?
3. Когда вы выберете `LEFT JOIN`, а когда `INNER JOIN`? Приведите пример на данных клиентов и заказов.
4. Чем `UNION` отличается от `UNION ALL`, и почему второй быстрее?
5. В чём разница между `GROUP BY` и оконной функцией с `PARTITION BY`?
6. Что вернут `RANK` и `DENSE_RANK`, если двое делят второе место?

Предыдущая: [Основы баз данных](/book-summaries/engineering/data-engineering-for-beginners/03-database-fundamentals/). Следующая: [Проектирование баз данных](/book-summaries/engineering/data-engineering-for-beginners/05-database-design/).
