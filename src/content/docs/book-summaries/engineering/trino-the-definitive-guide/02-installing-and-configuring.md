---
title: "Trino: The Definitive Guide, глава 2: Установка и настройка Trino"
head:
  - tag: title
    content: "Как установить и настроить Trino: Docker, архив, catalog | Инжиниринг Данных"
description: "Конспект главы 2 Trino: The Definitive Guide на русском. Запуск Trino в Docker, установка из архива, конфигурационные файлы, catalog tpch, bin/launcher."
sidebar:
  order: 2
  label: "2. Установка и настройка Trino"
tags:
  - books
  - trino
---

**Главная мысль:** Trino запускают за минуту в Docker или ставят из архива с тремя файлами настроек. Источник данных — это `catalog`.

## О чём глава

В [первой главе](/book-summaries/engineering/trino-the-definitive-guide/01-introducing-trino/) мы узнали, что такое Trino. Теперь установим его, подключим источник данных и выполним первые запросы.

![Два пути к работающему Trino: образ Docker или архив с настройкой etc и запуском через launcher](/assets/trino-the-definitive-guide/ch02-install-path.png)

## Trino в Docker

Команда запускает контейнер `trino-trial` из готового образа с демо-настройкой. Контейнер работает в фоне на порту 8080:

```bash
docker run -d -p 8080:8080 --name trino-trial trinodb/trino
```

CLI запускают внутри контейнера:

```bash
docker exec -it trino-trial trino
```

Если CLI пишет «server is still initializing», подождите и повторите команду. Для выхода из CLI введите `quit`. Настройки и `catalog` в образе уже есть, а свои файлы подключают как том: папку `etc` монтируют в `/etc/trino`.

```bash
docker stop trino-trial    # остановить
docker start trino-trial   # запустить снова
docker rm trino-trial      # удалить контейнер
docker rmi trinodb/trino   # удалить образ
```

## Установка из архива

### Java и Python

Trino написан на Java и требует `JVM`: в книге это Java 17 LTS (17.0.3 или новее). Кроме того, скрипту запуска нужен Python.

> **Пояснение:** так в книге (около Trino 413). В образе Trino 484 стоит Java 25 LTS, а `bin/launcher` — bash-скрипт без Python.

### Установка

Релизы лежат в Maven Central в формате `tar.gz`.

```bash
wget https://repo.maven.apache.org/maven2/io/trino/trino-server/392/trino-server-392.tar.gz
tar xvzf trino-server-*.tar.gz
```

Распаковка создаёт каталог установки.

![Каталог установки Trino: lib, plugins, bin, etc, var](/assets/trino-the-definitive-guide/ch02-install-dir.png)

| Папка | Что лежит |
|---|---|
| `lib` | JAR-файлы сервера |
| `plugins` | Плагины, в том числе `connector` |
| `bin` | Скрипты запуска |
| `etc` | Настройки, создаёте вы |
| `var` | Логи, появляется при запуске |

`var` советуют вынести за каталог установки: так логи переживут обновление.

### Настройка

В `etc` нужны три файла: настройки сервера, имя среды и флаги `JVM`. Первые два файла состоят из строк `ключ=значение`. Минимальный `config.properties` выглядит так:

```properties
coordinator=true
node-scheduler.include-coordinator=true
http-server.http.port=8080
discovery.uri=http://localhost:8080
```

Здесь один узел работает и как `coordinator`, и как `worker`. Имя среды задаёт `node.properties`, а флаги `JVM` (память `-Xmx4G`) лежат в `jvm.config`. Подробнее — [глава 5](/book-summaries/engineering/trino-the-definitive-guide/05-production-deployment/).

```properties
node.environment=demo
```

## Добавление источника данных

Данные из источника читает `connector`. Какой именно, задаёт свойство `connector.name`. Например, `Hive connector` показывает каждую базу Hive как `schema`. Если `catalog` назван `sitehive`, база — `web`, а таблица — `clicks`, то полное имя будет `sitehive.web.clicks`.

![Файл свойств задаёт catalog, а catalog вместе с schema даёт полное имя таблицы](/assets/trino-the-definitive-guide/ch02-catalog-file.png)

Файл в `etc/catalog` регистрирует `catalog`, и имя файла становится его именем. Для знакомства есть встроенный `connector` бенчмарка TPC-H, который генерирует таблицы. Его файл — `etc/catalog/tpch.properties`:

```properties
connector.name=tpch
```

Остальные свойства зависят от `connector`: [глава 6](/book-summaries/engineering/trino-the-definitive-guide/06-connectors/), [глава 7](/book-summaries/engineering/trino-the-definitive-guide/07-advanced-connector-examples/).

## Запуск Trino

Для первой проверки Trino запускают на переднем плане:

```bash
bin/launcher run
```

Успех виден по строке `SERVER STARTED` в логе, а остановить сервер можно через Ctrl-C. Дальше — [глава 3](/book-summaries/engineering/trino-the-definitive-guide/03-using-trino/).

## Итоги главы

- Быстрее всего попробовать Trino в готовом образе Docker.
- Для архива нужна `JVM`: в книге Java 17 LTS.
- В `etc` нужны `config.properties`, `node.properties` и `jvm.config`.
- Источник данных — файл в `etc/catalog`, имя файла задаёт имя `catalog`.
- `bin/launcher run` запускает сервер для проверки.

## Ключевые термины

| Термин | Значение |
|---|---|
| `JVM` | Среда запуска Java, нужная Trino |
| `launcher` | Скрипт `bin/launcher` запуска и остановки |
| `catalog` | Источник данных: файл в `etc/catalog` |
| полное имя | `catalog.schema.table` |

## Что это значит на практике

- Начинайте с Docker и держите свою папку `etc` в Git.
- Выносите `var` за каталог установки.
- Давайте `catalog` короткие имена: они войдут в каждый запрос.

## Практика в Trino

Запустите контейнер и CLI из главы.

### Шаг 1. Проверяем сервер

Проверим версию, узел, запрос из книги и список `schema` в `tpch`.

```sql
SELECT version() AS trino_version;
SELECT coordinator, state FROM system.runtime.nodes;
SELECT count(*) FROM tpch.sf1.nation;
SHOW SCHEMAS FROM tpch;
```

```text
 trino_version 
---------------
 484           
(1 row)
 coordinator | state  
-------------+--------
 true        | active 
(1 row)
 _col0 
-------
    25 
(1 row)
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
```

### Шаг 2. Полные имена и `USE`

`USE` выбирает `catalog` и `schema`, и после этого имя таблицы можно писать короче.

```sql
SHOW CATALOGS;
SELECT count(*) AS nations FROM tpch.tiny.nation;
USE tpch.tiny;
SELECT count(*) AS nations FROM nation;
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
 nations 
---------
      25 
(1 row)
USE
 nations 
---------
      25 
(1 row)
```

### Задания

**Задание 1.** Сколько таблиц в `tpch.tiny`? Подсказка: `information_schema.tables`.

<details><summary>Решение</summary>

```sql
SELECT count(*) AS tables_in_tiny
FROM tpch.information_schema.tables
WHERE table_schema = 'tiny';
```

```text
 tables_in_tiny 
----------------
              8 
(1 row)
```

</details>

**Задание 2.** Сравните число клиентов (`customer`) в `schema` `tiny` и `sf1`.

<details><summary>Решение</summary>

```sql
SELECT 'tiny' AS scale, count(*) AS customers FROM tpch.tiny.customer
UNION ALL
SELECT 'sf1', count(*) FROM tpch.sf1.customer;
```

```text
 scale | customers 
-------+-----------
 tiny  |      1500 
 sf1   |    150000 
(2 rows)
```

В `sf1` клиентов в 100 раз больше.

</details>

**Задание 3.** Сохраните страны Европы из `tpch.tiny` в таблицу `memory`.

<details><summary>Решение</summary>

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch02;
DROP TABLE IF EXISTS memory.ch02.europe_nations;
CREATE TABLE memory.ch02.europe_nations AS
SELECT n.name AS nation
FROM tpch.tiny.nation AS n
JOIN tpch.tiny.region AS r ON n.regionkey = r.regionkey
WHERE r.name = 'EUROPE';
SELECT nation FROM memory.ch02.europe_nations ORDER BY nation;
```

```text
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 5 rows
     nation     
----------------
 FRANCE         
 GERMANY        
 ROMANIA        
 RUSSIA         
 UNITED KINGDOM 
(5 rows)
```

Запрос читает `tpch`, а пишет в `memory`.

</details>

Файлы: `scripts/trino-code/ch02_check.sql`, `ch02_names.sql`, `ch02_task1.sql`, `ch02_task2.sql`, `ch02_task3.sql`.

## Вопросы для самопроверки

1. Когда нужна установка из архива, а не Docker?
2. Почему `var` лучше вынести за каталог установки?
3. Какие файлы нужны перед запуском?

Предыдущая: [Введение в Trino](/book-summaries/engineering/trino-the-definitive-guide/01-introducing-trino/). Следующая: [Работа с Trino](/book-summaries/engineering/trino-the-definitive-guide/03-using-trino/).
