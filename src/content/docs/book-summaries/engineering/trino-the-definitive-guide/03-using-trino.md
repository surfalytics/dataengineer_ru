---
title: "Trino: The Definitive Guide, глава 3: Работа с Trino"
head:
  - tag: title
    content: "Как работать с Trino: CLI, JDBC, Web UI и SQL | Инжиниринг Данных"
description: "Конспект главы 3 Trino: The Definitive Guide на русском. Trino CLI, JDBC и ODBC, клиентские библиотеки, Web UI, первые SQL-запросы и основные понятия."
sidebar:
  order: 3
  label: "3. Работа с Trino"
tags:
  - books
  - trino
---

**Главная мысль:** к Trino подключаются разными клиентами, и все они отправляют один и тот же SQL. Самый простой клиент — `Trino CLI`. Для BI есть `JDBC` и `ODBC`, для программ — клиентские библиотеки, а за сервером следит `Web UI`.

## О чём глава

В [главе 2](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/) вы запустили Trino. Теперь авторы показывают, как им пользоваться: `Trino CLI`, `JDBC driver`, `ODBC`, библиотеки, `Web UI` и первые SQL-запросы.

![Клиенты Trino: CLI, JDBC, ODBC, библиотеки и Web UI подключаются к coordinator, а он читает данные из catalog](/assets/trino-the-definitive-guide/ch03-clients.png)

Любой клиент говорит с `coordinator` по HTTP, а данные Trino берёт из `catalog`.

## Trino CLI

`Trino CLI` — это интерактивная оболочка для запросов и просмотра метаданных. Её берут из Maven Central как исполняемый JAR, причём версия должна совпадать с версией сервера или быть новее.

```bash
wget -O trino https://repo.maven.apache.org/maven2/io/trino/trino-cli/484/trino-cli-484-executable.jar
chmod +x trino
./trino --version
```

```text
Trino CLI 484
```

По умолчанию `CLI` идёт на `http://localhost:8080`, а другой сервер задают ключом `--server`. Если включена аутентификация, нужен `TLS`, то есть HTTPS, и порт обычно 443. В интерактивном режиме приглашение — `trino>`, команда `help` показывает список команд, а каждую команду заканчивают точкой с запятой.

### Первые команды

Посмотрим, какие данные подключены. Книга работает со схемой `tpch.sf1`, а мы берём маленькую `tiny`.

```sql
SHOW CATALOGS;
SHOW SCHEMAS FROM tpch;
SHOW TABLES FROM tpch.tiny;
DESCRIBE tpch.tiny.region;
```

```text
 Catalog 
---------
 jmx     
 memory  
 system  
 tpcds   
 tpch    
(5 rows)
       Schema       
--------------------
 information_schema 
 sf1                
 sf100              
 sf1000             
 sf10000            
 sf100000           
 sf300              
 sf3000             
 sf30000            
 tiny               
(10 rows)
  Table   
----------
 customer 
 lineitem 
 nation   
 orders   
 part     
 partsupp 
 region   
 supplier 
(8 rows)
  Column   |     Type     | Extra | Comment 
-----------+--------------+-------+---------
 regionkey | bigint       |       |         
 name      | varchar(25)  |       |         
 comment   | varchar(152) |       |         
(3 rows)
```

Внутренний `catalog` `system` есть всегда, а остальные зависят от настройки. Чтобы не писать полное имя, выберите `catalog` и `schema` командой `USE` или при запуске: `trino --catalog tpch --schema tiny`. Ключ `--debug` добавляет к ошибке полный стек Java.

```sql
-- не запускается: последний запрос нарочно падает с ошибкой
USE tpch.tiny;
SELECT count(name) AS nations FROM nation;
SELECT count(*) FROM foo;
```

```text
USE
 nations 
---------
      25 
(1 row)
Query 20261205_043753_00267_fuzp7 failed: line 1:22: Table 'tpch.tiny.foo' does not exist
LINE 1: SELECT count(*) FROM foo
                             ^
```

### Удобства

Длинный результат листает программа `less`; другую задают в `TRINO_PAGER`, пустое значение отключает листание. История команд лежит в `~/.trino_history` (путь меняет `TRINO_HISTORY_FILE`), по ней работают стрелки, поиск Ctrl-R и подсказки при вводе.

### Запуск без диалога

Для скриптов `CLI` выполняет запрос и выходит. Ключ `--execute` принимает запрос в строке, а `-f` читает команды из файла. При этом нужно писать полное имя таблицы или задать `--catalog` и `--schema`. Формат вывода задаёт `--output-format`, по умолчанию `CSV`.

```text
$ trino --execute 'SELECT nationkey, name, regionkey FROM tpch.tiny.nation ORDER BY nationkey LIMIT 3'
"0","ALGERIA","0"
"1","ARGENTINA","1"
"2","BRAZIL","1"
$ trino --output-format=JSON --execute '...'
{"nationkey":0,"name":"ALGERIA","regionkey":0}
{"nationkey":1,"name":"ARGENTINA","regionkey":1}
{"nationkey":2,"name":"BRAZIL","regionkey":1}
$ trino --output-format=VERTICAL --execute '...'
-[ RECORD 1 ]--------
nationkey | 0
name      | ALGERIA
regionkey | 0
-[ RECORD 2 ]--------
nationkey | 1
name      | ARGENTINA
regionkey | 1
-[ RECORD 3 ]--------
nationkey | 2
name      | BRAZIL
regionkey | 1
```

Кроме того, есть `ALIGNED`, `TSV`, варианты `CSV` с заголовком и без кавычек, а также `NULL`. На первой ошибке в файле `CLI` останавливается, а `--ignore-error` пропускает ошибки.

> **Пояснение:** в Trino 484 к форматам добавились `AUTO` и `MARKDOWN`.

## JDBC driver

`JDBC` — это стандартный API, через который Java-приложения работают с базами. Через него к Trino подключаются SQL-клиенты (DBeaver, SQuirreL SQL Client), отчёты и дашборды. Авторы отмечают, что `JDBC driver` Trino относится к типу 4 и говорит на родном протоколе Trino.

![Пять шагов подключения к Trino через JDBC: скачать JAR, добавить в classpath, зарегистрировать драйвер, настроить подключение, подключиться](/assets/trino-the-definitive-guide/ch03-jdbc-steps.png)

В любом инструменте шаги такие, как на схеме. Например, в DBeaver их скрывает мастер: File, New, Database Connection, затем иконка Trino (для Trino версии 350 и более ранних нужна иконка PrestoSQL). А в SQuirreL всё делают вручную.

JAR `trino-jdbc` берут из Maven Central и кладут в `classpath` приложения, часто в папку `lib`, а затем перезапускают приложение. При регистрации указывают класс `io.trino.jdbc.TrinoDriver` и шаблон URL `jdbc:trino://host:port/catalog/schema`. Больше ничего строго обязательного нет.

В SQuirreL подключение называется `alias`. Для него задают параметры:

| Параметр | Что значит |
|---|---|
| URL | `jdbc:trino://localhost:8080`. Если добавить `catalog` и `schema`, в запросах не нужны полные имена. |
| Username | Нужен всегда, даже без аутентификации: так Trino знает, кто выполняет запрос. |
| Password | Нужен только при настроенной аутентификации. |

Остальные свойства задают в интерфейсе приложения: `SSL` (`true` для HTTPS), `SSLTrustStorePath` и `SSLTrustStorePassword` для `truststore`, `user` и `password`. Свойство `applicationNamePrefix` задаёт имя приложения в поле source запроса. Его видно в `Web UI`, и по нему `resource group` распределяют ресурсы ([глава 12](/book-summaries/engineering/trino-the-definitive-guide/12-trino-in-production/)).

## ODBC и клиентские библиотеки

`ODBC` — аналогичный стандарт для приложений на C. Открытого `ODBC driver` для Trino нет: коммерческие продают Starburst и Simba. Через них работают Power BI, Tableau, SAS и Excel.

Команда Trino сама поддерживает `trino-python-client` и `trino-go-client`, а сообщество написало библиотеки для C, Node.js, R и Ruby. В примере на Python параметр `source` играет ту же роль, что `applicationNamePrefix`:

```python
"""Глава 3: клиентская библиотека trino (Python). Подключаемся, задаём source и смотрим свой запрос в system.runtime.queries."""
import trino

conn = trino.dbapi.connect(
    host="localhost", port=8086, user="demo",
    catalog="tpch", schema="tiny",
    source="ch03-demo",  # так запрос виден в Web UI, как applicationNamePrefix в JDBC
)
cur = conn.cursor()

cur.execute("SELECT regionkey, name FROM region ORDER BY regionkey")
for row in cur.fetchall():
    print(row)

cur.execute("SELECT DISTINCT \"user\", source FROM system.runtime.queries WHERE source = 'ch03-demo'")
print(cur.fetchall())
```

```text
[0, 'AFRICA']
[1, 'AMERICA']
[2, 'ASIA']
[3, 'EUROPE']
[4, 'MIDDLE EAST']
[['demo', 'ch03-demo']]
```

## Web UI

Каждый сервер Trino показывает `Web UI` по своему адресу и порту, например `http://localhost:8080`. При входе нужно ввести имя: пока аутентификации нет, подойдёт любое. Главная панель показывает нагрузку и список запросов. Эти данные нужны для мониторинга и настройки производительности ([глава 12](/book-summaries/engineering/trino-the-definitive-guide/12-trino-in-production/)). А новичку эта страница нужна, чтобы убедиться, что сервер работает и выполняет его запросы.

## SQL в Trino

Trino соответствует `ANSI SQL`: одни и те же запросы, функции и операторы работают для любого источника. Главный принцип проекта — не придумывать свой язык и не отходить от стандарта. Расширения появляются, только когда стандарт молчит, и тогда их делают по образцу похожих возможностей в стандарте и в других SQL-движках. Заметный пример — `lambda`-выражения ([глава 9](/book-summaries/engineering/trino-the-definitive-guide/09-advanced-sql/)).

Trino не привязан к одной версии стандарта и ориентируется на самую новую, но не все обязательные возможности уже реализованы. Если функция расходится со стандартом, её объявляют устаревшей и позже заменяют стандартной.

### Основные понятия

![Цепочка понятий Trino: connector, catalog, schema и table](/assets/trino-the-definitive-guide/ch03-names.png)

| Понятие | Что это |
|---|---|
| `connector` | Адаптер к источнику данных. У каждого `catalog` свой `connector`. |
| `catalog` | Настройки доступа к источнику; содержит `schema`. |
| `schema` | Способ организовать таблицы. |
| таблица | Неупорядоченный набор строк с именованными типизированными столбцами. |

### Первые примеры

Метаданные Trino лежат в `catalog` `system`, а команды `SHOW` и `DESCRIBE` показывают `catalog`, `schema`, таблицы и функции (`SHOW FUNCTIONS`). Дальше идёт стандартный SQL: фильтр `LIKE`, сортировка, `JOIN`, оператор `||` для склейки строк.

```sql
SELECT name FROM tpch.tiny.region ORDER BY name;

SELECT name FROM tpch.tiny.region
WHERE name LIKE 'A%'
ORDER BY name DESC;

SELECT nation.name || ' / ' || region.name AS location
FROM tpch.tiny.nation
JOIN tpch.tiny.region ON nation.regionkey = region.regionkey
WHERE region.name = 'AFRICA'
ORDER BY location;

SELECT cast(round(avg(totalprice)) AS integer) AS average_price
FROM tpch.tiny.orders;
```

```text
    name     
-------------
 AFRICA      
 AMERICA     
 ASIA        
 EUROPE      
 MIDDLE EAST 
(5 rows)
  name   
---------
 ASIA    
 AMERICA 
 AFRICA  
(3 rows)
      location       
---------------------
 ALGERIA / AFRICA    
 ETHIOPIA / AFRICA   
 KENYA / AFRICA      
 MOROCCO / AFRICA    
 MOZAMBIQUE / AFRICA 
(5 rows)
 average_price 
---------------
        141826 
(1 row)
```

> **Пояснение:** в книге средняя цена заказа на `tpch.sf1` равна 151220, у нас на `tiny` другое число.

Подробности — в [главе 8](/book-summaries/engineering/trino-the-definitive-guide/08-using-sql/) и [главе 9](/book-summaries/engineering/trino-the-definitive-guide/09-advanced-sql/).

## Итоги главы

- `Trino CLI` — исполняемый JAR той же версии, что сервер, или новее.
- В пакетном режиме `--execute` и `-f` запускают запросы из скриптов, а `--output-format` задаёт формат (по умолчанию `CSV`).
- Для `JDBC driver` обязательны класс, JDBC URL и JAR в `classpath`; имя пользователя нужно всегда.
- Открытого `ODBC driver` нет, коммерческие продают Starburst и Simba.
- `Web UI` показывает нагрузку и список запросов.
- Trino следует `ANSI SQL` и расширяет его, только когда стандарт молчит.
- Полное имя таблицы — `catalog.schema.table`.

## Ключевые термины

| Термин | Значение |
|---|---|
| `Trino CLI` | Терминальная оболочка для SQL и метаданных. |
| `JDBC` | Стандартный API Java для доступа к базам. |
| `ODBC` | Аналогичный стандарт для приложений на C. |
| клиентская библиотека | Пакет для языка, например `trino-python-client`. |
| `Web UI` | Страница сервера с нагрузкой и списком запросов. |
| `classpath` | JAR-файлы, которые видит Java-приложение. |
| `ANSI SQL` | Стандарт SQL, которому следует Trino. |

## Что это значит на практике

- Ставьте `CLI` той же версии, что и сервер.
- Для автоматизации используйте `--execute` или `-f` и явный формат: `CSV_HEADER` для файлов, `JSON` для программ.
- Задавайте осмысленный `source` или `applicationNamePrefix`: по нему администратор найдёт ваш запрос в `Web UI` и применит `resource group`.
- Если BI-инструмент умеет только `ODBC`, нужен платный `ODBC driver`.
- Когда запрос не работает, откройте `Web UI`: там видно, дошёл ли он до сервера.

## Практика в Trino

Запустите Trino в Docker и откройте `CLI`, как в [главе 2](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/). Блоки идут по порядку в одной сессии.

### Шаг 1. Таблица «страна и регион»

Создадим таблицу в `memory` и проверим, что в каждом регионе по пять стран.

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch03;
DROP TABLE IF EXISTS memory.ch03.nation_region;
CREATE TABLE memory.ch03.nation_region AS
SELECT n.nationkey, n.name AS nation, r.name AS region
FROM tpch.tiny.nation AS n
JOIN tpch.tiny.region AS r ON n.regionkey = r.regionkey;
SELECT region, count(*) AS nations FROM memory.ch03.nation_region GROUP BY region ORDER BY region;
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 25 rows
   region    | nations 
-------------+---------
 AFRICA      |       5 
 AMERICA     |       5 
 ASIA        |       5 
 EUROPE      |       5 
 MIDDLE EAST |       5 
(5 rows)
```

### Задания

1. Покажите страны, названия которых начинаются на `I`, в виде «страна / регион».
2. Сколько столбцов в каждой таблице схемы `tiny`? Используйте `information_schema`.
3. Для каждого `orderstatus` найдите число заказов и среднюю цену, округлённую до целого.

<details><summary>Решение 1</summary>

```sql
SELECT nation || ' / ' || region AS location
FROM memory.ch03.nation_region
WHERE nation LIKE 'I%'
ORDER BY location;
```

```text
      location      
--------------------
 INDIA / ASIA       
 INDONESIA / ASIA   
 IRAN / MIDDLE EAST 
 IRAQ / MIDDLE EAST 
(4 rows)
```

`LIKE 'I%'` оставляет четыре страны.

</details>

<details><summary>Решение 2</summary>

```sql
SELECT table_name, count(*) AS columns
FROM tpch.information_schema.columns
WHERE table_schema = 'tiny'
GROUP BY table_name
ORDER BY columns DESC, table_name;
```

```text
 table_name | columns 
------------+---------
 lineitem   |      16 
 orders     |       9 
 part       |       9 
 customer   |       8 
 supplier   |       7 
 partsupp   |       5 
 nation     |       4 
 region     |       3 
(8 rows)
```

`information_schema` есть в каждом `catalog`.

</details>

<details><summary>Решение 3</summary>

```sql
SELECT orderstatus, count(*) AS orders, cast(round(avg(totalprice)) AS integer) AS average_price
FROM tpch.tiny.orders
GROUP BY orderstatus
ORDER BY orderstatus;
```

```text
 orderstatus | orders | average_price 
-------------+--------+---------------
 F           |   7304 |        141796 
 O           |   7333 |        140240 
 P           |    363 |        174489 
(3 rows)
```

Статусов три.

</details>

## Вопросы для самопроверки

1. Почему версия `CLI` не должна быть старше версии сервера?
2. Зачем в `JDBC` имя пользователя, если аутентификации нет?
3. Чем `ODBC` отличается от `JDBC` с точки зрения цены?
4. Как `source` помогает администратору?
5. Почему Trino расширяет стандартный SQL редко?

Предыдущая: [Установка и настройка Trino](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/). Следующая: [Архитектура Trino](/book-summaries/engineering/trino-the-definitive-guide/04-architecture/).
