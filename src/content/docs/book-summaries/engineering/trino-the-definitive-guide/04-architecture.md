---
title: "Trino: The Definitive Guide, глава 4: Архитектура Trino"
head:
  - tag: title
    content: "Архитектура Trino: coordinator, worker, план запроса | Инжиниринг Данных"
description: "Конспект главы 4 Trino: The Definitive Guide на русском. Coordinator и worker, connector и SPI, stage и task, правила оптимизации, cost-based optimizer, статистика таблиц."
sidebar:
  order: 4
  label: "4. Архитектура Trino"
tags:
  - books
  - trino
  - architecture
---

**Главная мысль:** Trino — это `cluster` из одного `coordinator` и многих `worker`. `Coordinator` превращает SQL в план и раздаёт работу. `Worker` читают данные через `connector` и считают их параллельно. Быстрый запрос получается из хорошего плана. Для хорошего плана нужны правила оптимизации и статистика таблиц.

## О чём глава

В [главе 2](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/) Trino стоял на одной машине, а для больших данных так не работает. Эта глава показывает, как устроен рабочий `cluster` и что происходит с запросом. Она нужна, если вы ставите Trino сами ([глава 5](/book-summaries/engineering/trino-the-definitive-guide/05-production-deployment/)) или ищете причину медленного запроса ([глава 8](/book-summaries/engineering/trino-the-definitive-guide/08-using-sql/)).

Темы: `coordinator` и `worker`; `connector` и `SPI`; `stage`, `task`, `split`; правила оптимизации; `cost-based optimizer`; статистика таблиц.

![Кластер Trino: клиент, coordinator с discovery service, три worker и три источника данных](/assets/trino-the-definitive-guide/ch04-cluster.png)

На схеме клиент говорит только с `coordinator`. `Worker` читают источники и обмениваются данными друг с другом.

## `Coordinator` и `worker` в `cluster`

Trino — это распределённый движок SQL-запросов в стиле MPP (massively parallel processing). Он растёт не вверх, а вширь: вы добавляете узлы (`node`) и получаете больше мощности. На каждом узле работает один процесс Trino. Узлы, которые настроены работать вместе, образуют `cluster`.

Всё общение идёт по REST поверх HTTP или HTTPS. Роли такие:

| Роль | Что делает |
|---|---|
| `coordinator` | Принимает SQL, строит план, раздаёт `task`, следит за `worker`, отдаёт результат клиенту |
| `worker` | Выполняет `task`: читает данные из источников и обрабатывает их |
| `discovery service` | Работает внутри `coordinator`, через него `worker` входят в `cluster` |

### `Coordinator`

`Coordinator` — это центр управления установкой и единственный узел, к которому подключается клиент (CLI, JDBC, ODBC, Python-клиент). Он разбирает и анализирует запрос, строит план и превращает его в связанные `task` на `worker`. Результат `coordinator` забирает у `worker` и отдаёт клиенту через выходной буфер. Когда клиент прочитал буфер, `coordinator` просит у `worker` следующую порцию.

В каждом `cluster` должен быть `coordinator` и хотя бы один `worker`. Для разработки один процесс можно настроить на обе роли. Так работает наш Docker-сервер, и это видно в системной таблице:

```sql
SELECT coordinator, state FROM system.runtime.nodes;
```

```text
 coordinator | state  
-------------+--------
 true        | active 
(1 row)
```

Один узел, и он `coordinator`. Для разработки этого хватает.

### `Discovery service`

Каждый узел при старте регистрируется в `discovery service` и потом периодически шлёт `heartbeat`. Поэтому у `coordinator` есть свежий список `worker`. Если `worker` перестал слать эти сигналы, срабатывает детектор отказов, и этот узел больше не получает новых `task`. Сервис живёт в `coordinator` и использует его HTTP-порт, поэтому в настройках `worker` указывают адрес и порт `coordinator`.

### `Worker`

`Worker` выполняет `task` от `coordinator`: берёт данные из источников через `connector`, обменивается промежуточными данными с другими `worker` и передаёт итог `coordinator`. При старте он объявляет себя в `discovery service`, и `coordinator` начинает давать ему работу.

## Архитектура на основе `connector`

Разделение хранения и вычислений в Trino держится на `connector`. Он даёт единый интерфейс к любому источнику, который можно описать как таблицы, столбцы и строки с типами Trino.

Интерфейс называется `SPI` (service provider interface). Любой `connector` реализует три части:

- операции с метаданными (таблицы, представления, `schema`);
- деление данных на части для параллельного чтения и записи;
- источники и приёмники данных, которые переводят формат источника в формат движка.

Пример: любой `connector` для чтения реализует `listTables`, и Trino вызывает один метод у всех. Самому Trino не важно, берёт ли `connector` список из `information_schema`, из `metastore` или из API. Эти детали прячет `connector`.

![SPI: четыре интерфейса, которые реализует connector, и источник данных](/assets/trino-the-definitive-guide/ch04-spi.png)

На схеме `coordinator` использует три интерфейса: метаданные, статистику и расположение данных. `Worker` использует интерфейс потока данных. Это те же три части интерфейса, только статистика показана отдельно.

Готовых `connector` много: Hive, Iceberg, Delta Lake, MySQL, PostgreSQL, Kafka, Cassandra и другие (см. [главу 6](/book-summaries/engineering/trino-the-definitive-guide/06-connectors/) и [главу 7](/book-summaries/engineering/trino-the-definitive-guide/07-advanced-connector-examples/)). Через `SPI` можно написать свой, например для внутреннего источника компании. Так через SQL можно читать любой источник: это и есть `SQL-on-Anything`.

`Connector` — это плагин: сервер загружает его при старте, а настройки берёт из файла свойств `catalog`. Плагины дают не только `connector`, но и управление доступом, функции и типы.

## `Catalog`, `schema` и таблицы

Любой запрос идёт через описанную выше архитектуру. `Catalog` использует один `connector` для одного источника. Источник отдаёт в `catalog` одну или несколько `schema`, а в них лежат таблицы. Подробности есть в [главе 8](/book-summaries/engineering/trino-the-definitive-guide/08-using-sql/). Какие `catalog` есть в нашем Trino и какой `connector` за ними стоит, показывает системная таблица:

```sql
SELECT catalog_name, connector_name FROM system.metadata.catalogs ORDER BY catalog_name;
```

```text
 catalog_name | connector_name 
--------------+----------------
 jmx          | jmx            
 memory       | memory         
 system       | system         
 tpcds        | tpcds          
 tpch         | tpch           
(5 rows)
```

## Модель выполнения запроса

`Coordinator` получает текст, разбирает, анализирует и строит `query plan` — схему шагов обработки данных. Для этого он ходит в `connector` через `SPI`:

- `metadata SPI` даёт сведения о таблицах, столбцах и типах: по ним проверяют смысл запроса, типы и права доступа;
- `statistics SPI` даёт число строк и размеры таблиц для оптимизации по стоимости;
- `data location SPI` делит таблицу на логические `split`. `Split` — это самая маленькая единица работы и параллелизма.

Затем план делится на части, `plan fragment`. Во время выполнения каждый фрагмент становится `stage`. Несколько `stage` образуют дерево зависимостей, и их число растёт со сложностью запроса. `Stage` состоит из `task`, обычно многих, и каждая обрабатывает свой кусок данных. `Coordinator` раздаёт `task` разным `worker`.

![От SQL-текста до stage и task: разбор, план, распределённый план, task на worker](/assets/trino-the-definitive-guide/ch04-plan-stages.png)

Текст превращается в план, план делится на `stage`, а `stage` размножаются в `task` на `worker`.

`Split` — это описание куска данных, который может забрать `worker`. Что в нём, зависит от источника: у `Hive connector` это путь к файлу, смещение и длина.

`Task` начального `stage` читает данные через `connector`. Данные идут по движку как `page` — наборы строк в столбцовом формате. Внутри `task` `page` обрабатывают `operator`: фильтр отбрасывает строки, проекция добавляет вычисляемые столбцы. Цепочка `operator` называется `pipeline`. Последний `operator` кладёт `page` в выходной буфер, откуда их берёт `exchange` следующего `stage`. Всё идёт параллельно на разных `worker`.

`Task` — это фрагмент плана, который выполняется на одном `worker`. Для каждого `split` при этом создаётся `driver`: экземпляр `pipeline`, который обрабатывает этот `split`. Когда все `driver` закончили, `task` уничтожается. Примеры `operator`: сканирование, фильтр, `join`, агрегация.

![Task: два driver читают два split, page идут через output buffer к exchange следующего stage](/assets/trino-the-definitive-guide/ch04-task-driver.png)

Каждый `split` обслуживает свой `driver`, готовые `page` уходят в выходной буфер.

`Coordinator` получает у `connector` список `split`, планирует `task` и следит, где они работают. Пока есть `split`, он продолжает планировать, а когда они кончились, результат уходит клиенту.

## Планирование запроса

Авторы разбирают план на примере 4–1 (TPC-H): сумма заказов по странам и пять лучших. Мы запускаем его на `tpch.tiny` и округляем сумму: у `double` последние знаки зависят от порядка сложения.

```sql
USE tpch.tiny;

SELECT
    (SELECT name FROM region r WHERE regionkey = n.regionkey) AS region_name,
    n.name AS nation_name,
    round(sum(totalprice), 2) orders_sum
FROM nation n, orders o, customer c
WHERE n.nationkey = c.nationkey
  AND c.custkey = o.custkey
GROUP BY n.nationkey, regionkey, n.name
ORDER BY orders_sum DESC
LIMIT 5;
```

```text
USE
 region_name | nation_name |   orders_sum   
-------------+-------------+----------------
 AMERICA     | CANADA      | 1.0961803926E8 
 MIDDLE EAST | EGYPT       | 1.0641012038E8 
 MIDDLE EAST | IRAN        | 1.0423794776E8 
 AMERICA     | BRAZIL      |  9.820285419E7 
 AFRICA      | ALGERIA     |  9.742127473E7 
(5 rows)
```

В запросе есть неявный `CROSS JOIN` трёх таблиц, условия `WHERE`, `GROUP BY`, коррелированный подзапрос за названием региона (он как будто выполняется заново для каждой строки), сортировка и `LIMIT 5`.

### Разбор и анализ

Trino проверяет синтаксис, потом `analyzer` выясняет:

- какие это таблицы: имена повторяются в разных `schema`, например `sf10.orders` и `sf100.orders`;
- какой таблице принадлежит столбец: обычно пишут `totalprice` без таблицы;
- что значит `c.bonus`: столбец `bonus` таблицы `c` или поле `bonus` в столбце `c` типа `row`. Побеждает столбец таблицы.

Пользователь замечает `analyzer`, только когда запрос нарушает правила SQL или права доступа.

### Начальный план

SQL — декларативный язык: вы говорите, что хотите, а не как. Порядок шагов выбирают планировщик и оптимизатор. Эквивалентных планов (с одним результатом) много, а скорость у них различается в разы. Самый простой план повторяет структуру SQL (дерево читают от листьев вверх):

```text
Limit[5]
  Sort[orders_sum DESC]
    LateralJoin
      Aggregate[by nationkey; sum(totalprice)]
        Filter[c.nationkey = n.nationkey AND c.custkey = o.custkey]
          CrossJoin
            CrossJoin
              TableScan[nation]
              TableScan[orders]
            TableScan[customer]
      EnforceSingleRow[region_name]
        Filter[r.regionkey = n.regionkey]
          TableScan[region]
```

> **Пояснение:** в Trino 484 имена операций в плане другие, чем в книге: `TableScan` с фильтром стал `ScanFilter`, а `Filter` стал `FilterProject`. Идеи те же.

Оценим цену плана. Пусть N, O, C — число строк в `nation`, `orders`, `customer`. Два `CrossJoin` выдают N × O × C строк, а подзапрос по `region` и сортировка стоят куда меньше. Значит, цена не ниже Ω(N × O × C).

В магазине со 100 миллионами клиентов, 200 странами и миллиардом заказов `CrossJoin` этих трёх таблиц даст 20 квинтиллионов строк. `Cluster` из 100 узлов по миллиону строк в секунду на узел считал бы это больше 63 веков. На нашем `tpch.tiny` наивный план тоже плох:

```sql
-- Шаг: сколько строк даст наивный план из примера 4–1 (CrossJoin трёх таблиц)
SELECT
    (SELECT count(*) FROM tpch.tiny.nation) AS n_rows,
    (SELECT count(*) FROM tpch.tiny.orders) AS o_rows,
    (SELECT count(*) FROM tpch.tiny.customer) AS c_rows,
    (SELECT count(*) FROM tpch.tiny.nation) *
    (SELECT count(*) FROM tpch.tiny.orders) *
    (SELECT count(*) FROM tpch.tiny.customer) AS naive_rows;
```

```text
 n_rows | o_rows | c_rows | naive_rows 
--------+--------+--------+------------
     25 |  15000 |   1500 |  562500000 
(1 row)
```

Trino такой план не выполняет. Оптимизатор превращает его в эквивалентный план, который работает как можно быстрее.

## Правила оптимизации

![Цепочка правил: от CrossJoin к InnerJoin, затем порядок таблиц, TopN, partial aggregation и cost-based optimizer](/assets/trino-the-definitive-guide/ch04-optimizer-steps.png)

### `Predicate pushdown`

Самая важная и самая простая оптимизация: фильтр переносится ближе к источнику, чтобы данных стало меньше как можно раньше. В нашем запросе `Filter` над `CrossJoin` превращается в `InnerJoin` по `custkey` и более простой `Filter`. Вместо Ω(N × O × C) цена становится Θ(N × O). Но `CrossJoin` между `nation` и `orders` остаётся: общего условия у них нет.

### `Cross join elimination`

Без `cost-based optimizer` Trino соединяет таблицы в порядке из текста запроса. Исключение — таблицы без общего условия: это `cross join`. Он почти всегда не нужен: лишние строки потом всё равно отфильтруют, а само такое соединение может считаться так долго, что не закончится. Правило переставляет таблицы так, чтобы `cross join` не осталось, а остальной порядок не трогает: автор запроса сохраняет контроль. У нас порядок станет `nation`, `customer`, `orders`, и цена `join` упадёт до Θ(O).

### `TopN`

`LIMIT` обычно идёт после `ORDER BY`: без сортировки SQL не обещает, какие строки вернутся. Сортировать всё ради нескольких строк расточительно: Θ(row_count × log(row_count)) времени и Θ(row_count) памяти. Поэтому правило сворачивает `ORDER BY` и `LIMIT` в узел `TopN`. Он держит нужное число строк в куче и обновляет её по потоку. Время падает до Θ(row_count × log(limit)), память до Θ(limit).

### Partial aggregation

Нам нужна только сумма `totalprice` по странам, поэтому строки `orders` можно агрегировать до соединения. Результат неполный, отсюда «пред-агрегация», но в `join` идёт заметно меньше данных. В реальных планах это `partial aggregation`.

Пред-агрегация не всегда помогает: если она не уменьшает данные, она вредит. Поэтому перенос частичной агрегации ниже `join` по умолчанию выключен. Его включают `session property` `push_partial_aggregation_through_join` или настройкой `optimizer.push-partial-aggregation-through-join`.

В живом плане `TopN` выглядит так: сначала каждый `driver` оставляет свои пять строк (`TopNPartial`), потом последний фрагмент (`Fragment 0`) выбирает из них лучшие пять.

```text
Fragment 0 [SINGLE]
  TopN[5, orderBy = [acctbal DESC NULLS LAST]]
    RemoteSource[sourceFragmentIds = [1]]
Fragment 1 [SOURCE]
  TopNPartial[5, orderBy = [acctbal DESC NULLS LAST]]
    TopNPartial[5, orderBy = [acctbal DESC NULLS LAST]]
      TopNPartial[5, orderBy = [acctbal DESC NULLS LAST]]
        TableScan[tpch:tiny:customer]
```

Скрипт, который печатает такие планы, есть в практике ниже.

## Правила реализации

Правила выше оптимизируют план. Но в начальном плане есть и операция, которую Trino вообще не реализует: `lateral join`. Такое убирают правила реализации.

### Декорреляция lateral join

`Lateral join` можно реализовать циклом по строкам, но Trino делает иначе. Он декоррелирует подзапрос: поднимает коррелированные условия наверх и получает обычный `LEFT JOIN`. Запрос `SELECT (SELECT name FROM region ...) FROM nation` превращается в `nation LEFT OUTER JOIN region`.

Запросы не равны полностью. Если в `region` повторяется `regionkey`, исходный запрос падает, а `LEFT JOIN` вернёт больше строк. Чтобы сохранить смысл, Trino нумерует исходные строки, а после `join` проверяет, не размножилась ли какая-то. Если да, запрос прерывается. На данных без дублей оба варианта совпадают, мы проверили через `EXCEPT`.

### Декорреляция `semi-join` (`IN`)

`IN` с подзапросом может стоять в `WHERE` и в `SELECT`. Он не простой булев оператор вроде `EXISTS`: он возвращает `true`, `false` или `null`. Пример 4–7 ищет заказы, где страна клиента совпадает со страной поставщика товара: их можно слать напрямую и экономить на доставке.

Trino выполняет подзапрос один раз без коррелированного условия и соединяет результат с внешним запросом. Тонкость в двух вещах: `join` не должен размножить строки (для этого есть дедуплицирующая агрегация) и нужно сохранить трёхзначную логику `IN`. Агрегация использует то же разбиение, что и `join`, поэтому работает потоково: без передачи данных по сети и почти без памяти.

```sql
USE tpch.tiny;

-- коррелированный подзапрос и его замена на LEFT JOIN: разница должна быть пустой
SELECT count(*) AS different_rows
FROM (
    SELECT
        (SELECT name FROM region r WHERE regionkey = n.regionkey) AS region_name,
        n.name AS nation_name
    FROM nation n
    EXCEPT
    SELECT r.name AS region_name, n.name AS nation_name
    FROM nation n LEFT OUTER JOIN region r ON r.regionkey = n.regionkey
);

-- пример 4-7: IN с подзапросом (semi-join)
SELECT count(DISTINCT o.orderkey) AS orders_same_country
FROM lineitem l
  JOIN orders o ON o.orderkey = l.orderkey
  JOIN customer c ON o.custkey = c.custkey
WHERE c.nationkey IN (
    SELECT s.nationkey
    FROM part p
      JOIN partsupp ps ON p.partkey = ps.partkey
      JOIN supplier s ON ps.suppkey = s.suppkey
    WHERE p.partkey = l.partkey
);
```

```text
USE
 different_rows 
----------------
              0 
(1 row)
 orders_same_country 
---------------------
                6288 
(1 row)
```

## `Cost-based optimizer`

Правила выше смотрят на форму запроса. `Cost-based optimizer` (`CBO`) смотрит ещё и на форму данных.

### Что такое стоимость

Возьмём другой пример (4–8): четыре таблицы `nation`, `orders`, `customer`, `lineitem` и средняя цена по странам. Без оценок стоимости порядок `join` задаёт только текст запроса (авторы в шутку зовут такой оптимизатор синтаксическим). Достаточно поменять порядок условий в `WHERE`, и меняются порядок `join` и скорость. Аналитик не должен знать такие детали, а BI-инструменты вроде Superset и Tableau не пишут запросы под Trino. `CBO` делает так, чтобы оба варианта запроса получили один и тот же лучший план.

Проверим. При `join_reordering_strategy = NONE` в плане остаётся `CrossJoin` таблиц `orders` и `nation`:

```text
Fragment 1 [tpch:orders:15000]
  Aggregate[PARTIAL, keys = [nationkey, name]]
    InnerJoin[(orderkey = orderkey_8), distribution = PARTITIONED]
      InnerJoin[(nationkey = nationkey_5) AND (custkey = custkey_3), distribution = REPLICATED]
        CrossJoin[]
          ScanFilter[tpch:tiny:orders, dynamicFilters = {orderkey = #df, custkey = #df}]
          RemoteSource[sourceFragmentIds = [2]]
        RemoteSource[sourceFragmentIds = [3]]
      TableScan[tpch:tiny:lineitem]
```

> **Пояснение:** в книге `CBO` включают командой `SET SESSION join_reordering_strategy = 'AUTOMATIC'`. В Trino 484 это значение уже по умолчанию, а `NONE` нужно задавать самим, как в нашем скрипте.

По времени работы не важно, соединять `nation` с `customer` или наоборот: обе таблицы всё равно нужно обработать целиком. Но Trino считает ещё память и сеть: CPU, память и трафик вместе и есть `cost`.

### Стоимость `join`

Для соединения по равенству Trino использует расширенный `hash join`. Одна таблица — `build side`: из неё строят хеш-таблицу по столбцам условия. Другая — `probe side`: её строки ищут пару в хеш-таблице за константное время. Для параллелизма по умолчанию есть три уровня хеширования:

1. Обе таблицы делятся между `worker` по хешу столбцов условия. Строки с одинаковыми ключами попадают на один узел, и работа делится на число узлов.
2. На узле `build side` раскладывают по потокам, снова по хешу, потому что построить хеш-таблицу тяжело для CPU.
3. Куски таблицы от потоков собирают в двухуровневую хеш-таблицу. Потоки получают `probe side` пачками: это быстрее, чем делить её по хешу.

`Build side` хранится в памяти узла, поэтому она должна в неё поместиться и оставляет меньше памяти другим запросам. Это память `join`. Есть и цена сети: обе таблицы идут по сети. `CBO` выбирает, какая таблица станет `build`, и так управляет памятью. Иногда он может вообще не пересылать одну из таблиц по сети и так снижает цену сети. Для этого ему нужны размеры таблиц, то есть статистика.

### Статистика таблиц

Статистику таблиц и столбцов отдаёт `connector`: число строк, число уникальных значений, долю `NULL`, минимум и максимум, средний размер данных. `CBO` берёт то, что есть. Уже по числу строк он строит порядок для запроса 4–8: начинает с самой большой, `lineitem`, и добавляет `orders`, `customer`, `nation`. Тогда меньшая таблица всегда на `build side`. Но такой план не лучший: `lineitem` проходит по сети три раза. Другой план присоединяет к `lineitem` уже соединённые `orders`, `customer` и `nation`, и самая большая таблица идёт по сети один раз. Итог зависит от размеров таблиц и числа узлов.

В нашем Trino с `AUTOMATIC` получилось так: `lineitem` на стороне `probe`, а к ней присоединена цепочка малых таблиц.

```text
Fragment 1 [tpch:orders:15000]
  Aggregate[INTERMEDIATE, keys = [nationkey_5, name]]
    InnerJoin[(orderkey_8 = orderkey), distribution = PARTITIONED]
      Aggregate[PARTIAL, keys = [orderkey_8]]
        ScanFilter[tpch:tiny:lineitem, dynamicFilters = {orderkey_8 = #df}]
      InnerJoin[(custkey = custkey_3), distribution = REPLICATED]
        ScanFilter[tpch:tiny:orders, dynamicFilters = {custkey = #df}]
        RemoteSource[sourceFragmentIds = [2]]
```

### Статистика фильтров

Размеры таблиц — это не всё. Добавим условие `l.partkey = 638`. Раньше `lineitem` была самой большой, теперь после фильтра она одна из самых маленьких, и `CBO` ставит её на `build side`, чтобы она отфильтровала остальные таблицы. Число строк после фильтра он оценивает по статистике `connector`: числу уникальных значений и доле `NULL`. Если значения распределены равномерно, формула такая:

```text
строк после фильтра = строк до фильтра * (1 - доля NULL) / число уникальных значений
```

Формула точна только при равномерном распределении, но оптимизатору нужна оценка, а не точное число. Если товар покупают намного чаще других, оценка сильно промахнётся и план будет плохим. Тогда `CBO` приходится выключать. В будущем `connector` смогут отдавать гистограммы.

Проверим на нашем Trino: статистика таблицы, она же с фильтром, реальное число строк:

```sql
-- статистика, которую tpch connector отдаёт в Trino
SHOW STATS FOR (SELECT partkey, orderkey FROM tpch.tiny.lineitem);

-- та же таблица с фильтром: оптимизатор оценивает строки по формуле
SHOW STATS FOR (SELECT partkey, orderkey FROM tpch.tiny.lineitem WHERE partkey = 638);

-- memory connector знает только число строк
CREATE SCHEMA IF NOT EXISTS memory.ch04;
DROP TABLE IF EXISTS memory.ch04.orders_copy;
CREATE TABLE memory.ch04.orders_copy AS SELECT * FROM tpch.tiny.orders;
SHOW STATS FOR (SELECT custkey, totalprice FROM memory.ch04.orders_copy);

-- реальное число строк для partkey = 638
SELECT count(*) AS real_rows FROM tpch.tiny.lineitem WHERE partkey = 638;
```

```text
 column_name | data_size | distinct_values_count | nulls_fraction | row_count | low_value | high_value 
-------------+-----------+-----------------------+----------------+-----------+-----------+------------
 partkey     |      NULL |                2000.0 |            0.0 |      NULL | 1         | 2000       
 orderkey    |      NULL |               15000.0 |            0.0 |      NULL | 1         | 60000      
 NULL        |      NULL |                  NULL |           NULL |   60175.0 | NULL      | NULL       
(3 rows)
 column_name | data_size | distinct_values_count | nulls_fraction |     row_count      | low_value | high_value 
-------------+-----------+-----------------------+----------------+--------------------+-----------+------------
 partkey     |      NULL |                   1.0 |            0.0 |               NULL | 638       | 638        
 orderkey    |      NULL |    30.087500000000002 |            0.0 |               NULL | 1         | 60000      
 NULL        |      NULL |                  NULL |           NULL | 30.087500000000002 | NULL      | NULL       
(3 rows)
CREATE SCHEMA
DROP TABLE
CREATE TABLE: 15000 rows
 column_name | data_size | distinct_values_count | nulls_fraction | row_count | low_value | high_value 
-------------+-----------+-----------------------+----------------+-----------+-----------+------------
 custkey     |      NULL |                  NULL |           NULL |      NULL | NULL      | NULL       
 totalprice  |      NULL |                  NULL |           NULL |      NULL | NULL      | NULL       
 NULL        |      NULL |                  NULL |           NULL |   15000.0 | NULL      | NULL       
(3 rows)
 real_rows 
-----------
        29 
(1 row)
```

Оценка для `partkey = 638`: 60175 / 2000 = 30,09 строки, реально 29. Видна и разница между `connector`: `tpch` отдаёт полную статистику, а `memory` только число строк, и для такой таблицы `CBO` почти слеп.

### Статистика партиционированных таблиц

Особый случай — таблицы с `partition` в Hive/HDFS или в `lakehouse` на Iceberg и Delta Lake. Если фильтр стоит по ключу `partitioning`, Trino читает только нужные `partition`. Статистика хранится по `partition`, поэтому `CBO` видит только прочитанные и оценивает точнее. Так делает `Hive connector`.

### Перебор порядка соединений

`CBO` выбирает порядок `join`, и это сильно влияет на скорость по двум причинам. Первая: `hash join` несимметричен, важно, какая сторона `build`, а какая `probe`. Вторая: важно, рассылать данные всем или делить между узлами.

### `Broadcast` и `distributed join`

Каждый `worker` считает свою долю `join`, и данные для этого ходят по сети по-разному.

![Две стратегии: broadcast join копирует build на каждый worker, distributed join делит обе таблицы по хешу ключа](/assets/trino-the-definitive-guide/ch04-join-strategies.png)

**`Broadcast join`.** `Build side` рассылают всем `worker`, каждый получает полную копию. Результат верен, только если `probe side` поделена между узлами без копий, иначе строки в результате повторятся. Стратегия хороша при маленькой `build side` и тем лучше, чем больше `probe side`: её не нужно перераспределять.

**`Distributed join`.** Обе стороны делят между `worker`, и каждый получает свою долю, а не копию. Разбиение должно отправлять одинаковые ключи на один узел. Возьмём ключи `probe` = {4, 5, 6, 7, 9, 10, 11, 14} и `build` = {4, 6, 9, 10, 17}. Номер `worker` определяет `key mod 3`:

```sql
-- Distributed join: ключи делим по joinkey mod 3 между тремя worker
WITH keys(side, k) AS (
    VALUES ('probe', 4), ('probe', 5), ('probe', 6), ('probe', 7), ('probe', 9),
           ('probe', 10), ('probe', 11), ('probe', 14),
           ('build', 4), ('build', 6), ('build', 9), ('build', 10), ('build', 17))
SELECT
    k % 3 + 1 AS worker,
    array_join(array_agg(k ORDER BY k) FILTER (WHERE side = 'probe'), ',') AS probe,
    array_join(array_agg(k ORDER BY k) FILTER (WHERE side = 'build'), ',') AS build
FROM keys
GROUP BY k % 3
ORDER BY worker;
```

```text
 worker |  probe  | build 
--------+---------+-------
      1 | 6,9     | 6,9   
      2 | 4,7,10  | 4,10  
      3 | 5,11,14 | 17    
(3 rows)
```

После такого разбиения каждый узел считает свою часть `join` и не обменивается данными с другими. Плюс этой стратегии: она работает, когда обе стороны огромны и не помещаются в память одной машины. Минус: по сети идёт больше данных.

Выбор стратегии оценивают по стоимости вместе с порядком `join`. Порядок соединений и место фильтров меняют размер данных на каждом шаге, поэтому для одной пары таблиц лучшая стратегия зависит от порядка. Алгоритм перебора сложный, и книга его не разбирает. Тип `join` задаёт `session property` `join_distribution_type` (`BROADCAST`, `PARTITIONED`, `AUTOMATIC`). Вот планы на нашем Trino:

```text
== join_distribution_type = BROADCAST
Fragment 1 [tpch:orders:15000]
  Aggregate[PARTIAL]
    InnerJoin[(custkey = custkey_1), distribution = REPLICATED]
      ScanFilter[tpch:tiny:orders, dynamicFilters = {custkey = #df}]
      RemoteSource[sourceFragmentIds = [2]]
Fragment 2 [SOURCE]
  TableScan[tpch:tiny:customer]

== join_distribution_type = PARTITIONED
Fragment 1 [HASH]
  Aggregate[PARTIAL]
    InnerJoin[(custkey = custkey_1), distribution = PARTITIONED]
      RemoteSource[sourceFragmentIds = [2]]
      RemoteSource[sourceFragmentIds = [3]]
Fragment 2 [tpch:orders:15000]
  ScanFilter[tpch:tiny:orders, dynamicFilters = {custkey = #df}]
Fragment 3 [SOURCE]
  TableScan[tpch:tiny:customer]
```

`REPLICATED` в плане — это `broadcast join`. При `PARTITIONED` обе таблицы читают отдельные `stage` (2 и 3), а `join` идёт в `stage` 1 по хешу ключа.

## Работа со статистикой таблиц

Без статистики `CBO` почти ничего не может. Статистику даёт `connector`, ведь Trino не хранит данные. На момент книги её отдают Hive, Delta Lake, Iceberg и ряд `connector` для РСУБД, например PostgreSQL.

В `Hive connector` статистику собирают тремя способами: командой Trino `ANALYZE`, при записи через Trino и командой `ANALYZE` самого Hive. Trino и Hive хранят её в одном месте, `Hive Metastore`, поэтому если таблицу делят оба, они перезаписывают статистику друг друга. Другие `connector` хранят её в метаданных источника, например в файлах Iceberg.

### `ANALYZE` в Trino

`ANALYZE` считает статистику столбцов движком Trino и сохраняет её в `Hive Metastore`. Для таблицы с `partition` можно анализировать одну (вложенный массив нужен, когда ключей несколько). Это удобно с `ETL`: старые `partition` не пересчитываются.

### Статистика при записи

Если таблицы всегда пишет Trino, статистику можно собирать при записи: при `CREATE TABLE AS` и `INSERT SELECT` Trino считает её по ходу и сохраняет в `Hive Metastore`. Ручной `ANALYZE` не нужен, статистика не устаревает, а расходы по замерам авторов ничтожны.

### `ANALYZE` в Hive

Статистику можно собрать и командой `ANALYZE` в Hive, но тогда считает движок Hive, результат может отличаться, и с такой статистикой Trino может выбрать другой план. Обычно советуют считать статистику в Trino.

```sql
-- не запускается: нужен Hive connector и Hive Metastore, в нашем Docker их нет
ANALYZE datalake.ontime.flights;
ANALYZE datalake.ontime.flights WITH (partitions = ARRAY[ARRAY['01-01-2019']]);
-- в Hive: ANALYZE TABLE datalake.ontime.flights COMPUTE STATISTICS FOR COLUMNS;
```

Для сбора при записи в файл свойств `catalog` добавляют:

```properties
hive.collect-column-statistics-on-write=true
```

> **Пояснение:** `ANALYZE` работает только у `connector`, которые его поддерживают. На `memory` Trino 484 отвечает ошибкой `This connector does not support analyze`. Сбор при записи в `Hive connector` в новых версиях, по документации, включён по умолчанию.

### Просмотр статистики

`SHOW STATS FOR <table>` показывает статистику. Для части данных пишут запрос с условием: `SHOW STATS FOR (SELECT * FROM datalake.ontime.flights WHERE year > 2010)`. 

## Итоги главы

- `Cluster` Trino состоит из одного `coordinator` и многих `worker`. Общаются они по HTTP.
- `Coordinator` принимает SQL, строит план и раздаёт `task`. `Worker` читают данные и считают.
- `Connector` прячет детали источника за `SPI`.
- Запрос становится деревом `stage`. `Stage` состоит из `task`, `task` обрабатывает `split` в `driver`, а данные ходят как `page`.
- Начальный план повторяет SQL и может быть невыполнимо дорогим. Правила оптимизации и реализации делают его быстрым.
- `Predicate pushdown`, `cross join elimination`, `TopN` и `partial aggregation` сокращают данные раньше.
- `CBO` выбирает порядок `join` и тип распределения по стоимости: CPU, память, сеть. Без статистики он почти бессилен.

## Ключевые термины

| Термин | Значение |
|---|---|
| `coordinator` | Узел, который принимает запрос, строит план и раздаёт работу |
| `worker` | Узел, который выполняет `task` и читает данные |
| `stage` | Часть плана, которая выполняется на нескольких `worker` |
| `task` | Работа одного `stage` на одном `worker` |
| `split` | Единица данных и параллелизма для `task` |
| `cost-based optimizer` (`CBO`) | Выбор плана по стоимости из статистики |
| `broadcast join` | Копия `build side` идёт на каждый `worker` |
| `distributed join` | Обе стороны делятся по хешу ключа между `worker` |

## Что это значит на практике

- Медленный запрос начинайте с `EXPLAIN (TYPE DISTRIBUTED)`: видны число `stage`, тип `join` и место фильтров.
- Если `connector` не отдаёт статистику, план может быть плохим: проверяйте `SHOW STATS`.
- Если таблицу пишет только Trino, включайте сбор статистики при записи.
- При сильном перекосе значений помогают `session property` (`join_distribution_type`, `join_reordering_strategy`), а крайняя мера — выключить `CBO`.

## Практика в Trino

Запустите Trino 484. Данные берём из `tpch.tiny`, скрипты лежат в `scripts/trino-code/` (`ch04_*.sql`, `ch04_plan.py`).

### Шаг 1. Читаем планы

Скрипт печатает планы пяти запросов, только операторы. Номера фильтров заменены на `#df`: они меняются при каждом запуске. Проверьте: при `NONE` есть `CrossJoin`, при `BROADCAST` стоит `REPLICATED`, при `PARTITIONED` стоит `PARTITIONED`.

```python
"""Глава 4: читаем план запроса. EXPLAIN через Python-клиент, из плана оставляем только операторы."""
import re
import trino

OPERATOR = re.compile(r"^((?:[ │]*[├└]─ )|(?: {4}))(\w+(?:\[.*)?)$")
KEEP = re.compile(r"Fragment|Join\[|TopN|Aggregate\[|Sort\[|Limit\[|Scan|RemoteSource")


def plan(sql, props=None, kind="DISTRIBUTED"):
    conn = trino.dbapi.connect(host="localhost", port=8086, user="demo",
                               session_properties=props or {})
    cur = conn.cursor()
    cur.execute(f"EXPLAIN (TYPE {kind}) {sql}")
    out, stack = [], []
    for line in cur.fetchall()[0][0].splitlines():
        if line.startswith("Fragment"):
            out.append(line)
            stack = []
            continue
        m = OPERATOR.match(line)
        if not m:
            continue                                   # Layout, Estimates и прочие детали
        col, text = len(m.group(1)), m.group(2)
        while stack and stack[-1][0] >= col:           # поднимаемся к родителю
            stack.pop()
        keep = bool(KEEP.search(text))
        stack.append((col, keep))
        if keep:
            text = re.sub(r"#df_\d+", "#df", text.rstrip())   # номера фильтров меняются
            text = re.sub(r"\[(?:criteria|table|type|count|keys)\s*=\s*", "[", text)
            out.append("  " * sum(k for _, k in stack) + text)
    return "\n".join(out)


FOUR = """SELECT n.name AS nation_name, avg(l.extendedprice) AS avg_price
FROM tpch.tiny.nation n, tpch.tiny.orders o, tpch.tiny.customer c, tpch.tiny.lineitem l
WHERE n.nationkey = c.nationkey AND c.custkey = o.custkey AND o.orderkey = l.orderkey
GROUP BY n.nationkey, n.name"""

print("== 1. Стадии простого запроса")
print(plan("""SELECT n.regionkey, count(*) FROM tpch.tiny.customer c
JOIN tpch.tiny.nation n ON c.nationkey = n.nationkey GROUP BY n.regionkey"""))

print("\n== 2. TopN вместо Sort + Limit")
print(plan("SELECT name FROM tpch.tiny.customer ORDER BY acctbal DESC LIMIT 5"))

print("\n== 3. Порядок join: join_reordering_strategy = NONE")
print(plan(FOUR, {"join_reordering_strategy": "NONE"}))

print("\n== 4. Порядок join: join_reordering_strategy = AUTOMATIC")
print(plan(FOUR, {"join_reordering_strategy": "AUTOMATIC"}))

JOIN = ("SELECT count(*) FROM tpch.tiny.orders o JOIN tpch.tiny.customer c "
        "ON o.custkey = c.custkey")
for mode in ("BROADCAST", "PARTITIONED"):
    print(f"\n== 5. join_distribution_type = {mode}")
    print(plan(JOIN, {"join_distribution_type": mode}))
```

```text
== 1. Стадии простого запроса
Fragment 0 [HASH]
  Aggregate[FINAL, keys = [regionkey]]
    RemoteSource[sourceFragmentIds = [1]]
Fragment 1 [SOURCE]
  Aggregate[INTERMEDIATE, keys = [regionkey]]
    InnerJoin[(nationkey = nationkey_1), distribution = REPLICATED]
      Aggregate[PARTIAL, keys = [nationkey]]
        ScanFilter[tpch:tiny:customer, dynamicFilters = {nationkey = #df}]
      RemoteSource[sourceFragmentIds = [2]]
Fragment 2 [SOURCE]
  TableScan[tpch:tiny:nation]

== 2. TopN вместо Sort + Limit
Fragment 0 [SINGLE]
  TopN[5, orderBy = [acctbal DESC NULLS LAST]]
    RemoteSource[sourceFragmentIds = [1]]
Fragment 1 [SOURCE]
  TopNPartial[5, orderBy = [acctbal DESC NULLS LAST]]
    TopNPartial[5, orderBy = [acctbal DESC NULLS LAST]]
      TopNPartial[5, orderBy = [acctbal DESC NULLS LAST]]
        TableScan[tpch:tiny:customer]

== 3. Порядок join: join_reordering_strategy = NONE
Fragment 0 [HASH]
  Aggregate[FINAL, keys = [nationkey, name]]
    RemoteSource[sourceFragmentIds = [1]]
Fragment 1 [tpch:orders:15000]
  Aggregate[PARTIAL, keys = [nationkey, name]]
    InnerJoin[(orderkey = orderkey_8), distribution = PARTITIONED]
      InnerJoin[(nationkey = nationkey_5) AND (custkey = custkey_3), distribution = REPLICATED]
        CrossJoin[]
          ScanFilter[tpch:tiny:orders, dynamicFilters = {orderkey = #df, custkey = #df}]
          RemoteSource[sourceFragmentIds = [2]]
        RemoteSource[sourceFragmentIds = [3]]
      TableScan[tpch:tiny:lineitem]
Fragment 2 [SOURCE]
  ScanFilter[tpch:tiny:nation, dynamicFilters = {nationkey = #df}]
Fragment 3 [SOURCE]
  TableScan[tpch:tiny:customer]

== 4. Порядок join: join_reordering_strategy = AUTOMATIC
Fragment 0 [HASH]
  Aggregate[FINAL, keys = [nationkey_5, name]]
    RemoteSource[sourceFragmentIds = [1]]
Fragment 1 [tpch:orders:15000]
  Aggregate[INTERMEDIATE, keys = [nationkey_5, name]]
    InnerJoin[(orderkey_8 = orderkey), distribution = PARTITIONED]
      Aggregate[PARTIAL, keys = [orderkey_8]]
        ScanFilter[tpch:tiny:lineitem, dynamicFilters = {orderkey_8 = #df}]
      InnerJoin[(custkey = custkey_3), distribution = REPLICATED]
        ScanFilter[tpch:tiny:orders, dynamicFilters = {custkey = #df}]
        RemoteSource[sourceFragmentIds = [2]]
Fragment 2 [SOURCE]
  InnerJoin[(nationkey_5 = nationkey), distribution = REPLICATED]
    ScanFilter[tpch:tiny:customer, dynamicFilters = {nationkey_5 = #df}]
    RemoteSource[sourceFragmentIds = [3]]
Fragment 3 [SOURCE]
  TableScan[tpch:tiny:nation]

== 5. join_distribution_type = BROADCAST
Fragment 0 [SINGLE]
  Aggregate[FINAL]
    RemoteSource[sourceFragmentIds = [1]]
Fragment 1 [tpch:orders:15000]
  Aggregate[PARTIAL]
    InnerJoin[(custkey = custkey_1), distribution = REPLICATED]
      ScanFilter[tpch:tiny:orders, dynamicFilters = {custkey = #df}]
      RemoteSource[sourceFragmentIds = [2]]
Fragment 2 [SOURCE]
  TableScan[tpch:tiny:customer]

== 5. join_distribution_type = PARTITIONED
Fragment 0 [SINGLE]
  Aggregate[FINAL]
    RemoteSource[sourceFragmentIds = [1]]
Fragment 1 [HASH]
  Aggregate[PARTIAL]
    InnerJoin[(custkey = custkey_1), distribution = PARTITIONED]
      RemoteSource[sourceFragmentIds = [2]]
      RemoteSource[sourceFragmentIds = [3]]
Fragment 2 [tpch:orders:15000]
  ScanFilter[tpch:tiny:orders, dynamicFilters = {custkey = #df}]
Fragment 3 [SOURCE]
  TableScan[tpch:tiny:customer]
```

### Задания

1. Оцените по формуле `CBO` строки `lineitem` с `partkey = 200` и сравните с реальным числом.

<details><summary>Решение</summary>

```sql
-- Оценка CBO: строки до фильтра * (1 - доля NULL) / число уникальных значений
SELECT
    count(*) AS unfiltered_rows,
    count(DISTINCT partkey) AS distinct_partkeys,
    round(count(*) * 1.0 / count(DISTINCT partkey), 4) AS estimate,
    (SELECT count(*) FROM tpch.tiny.lineitem WHERE partkey = 200) AS real_rows
FROM tpch.tiny.lineitem;
```

```text
 unfiltered_rows | distinct_partkeys |       estimate        | real_rows 
-----------------+-------------------+-----------------------+-----------
           60175 |              2000 | 30.087500000000000000 |        34 
(1 row)
```

Оценка 30,09, реально 34. Распределение не совсем равномерное, но ошибка небольшая.

</details>

2. Сравните число строк `CrossJoin` таблиц `nation` и `orders` и `join` таблиц `customer` и `nation`.

<details><summary>Решение</summary>

```sql
-- Сколько строк даст неудачный порядок соединения, а сколько удачный
SELECT
    (SELECT count(*) FROM tpch.tiny.nation) * (SELECT count(*) FROM tpch.tiny.orders) AS cross_nation_orders,
    (SELECT count(*) FROM tpch.tiny.customer c JOIN tpch.tiny.nation n ON c.nationkey = n.nationkey) AS join_customer_nation;
```

```text
 cross_nation_orders | join_customer_nation 
---------------------+----------------------
              375000 |                 1500 
(1 row)
```

Без общего условия получается 375 000 строк, а внутреннее соединение выдаёт 1500. Поэтому `cross join elimination` важна.

</details>

3. Разделите ключи из книги между тремя `worker` по `key mod 3`.

<details><summary>Решение</summary>

Скрипт `ch04_task3.sql` уже запущен выше. Первый `worker` получает 6 и 9 с обеих сторон. Второй получает 4, 7, 10 у `probe` и 4, 10 у `build`. Третий получает 5, 11, 14 у `probe` и 17 у `build`: для 17 пары нет.

</details>

## Вопросы для самопроверки

1. Кто из `coordinator` и `worker` ходит в источники данных, и зачем нужен `discovery service`?
2. Чем `stage` отличается от `task`, и что такое `split`?
3. Почему начальный план примера 4–1 нельзя выполнять, и какие правила его чинят?
4. Когда `broadcast join` лучше `distributed join`, а когда наоборот?
5. Почему без статистики `CBO` почти бесполезен? Какие данные ему нужны?

Предыдущая: [Работа с Trino](/book-summaries/engineering/trino-the-definitive-guide/03-using-trino/). Следующая: [Развёртывание в продакшене](/book-summaries/engineering/trino-the-definitive-guide/05-production-deployment/).
