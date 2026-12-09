---
title: "Trino: The Definitive Guide, глава 12: Trino в продакшене"
head:
  - tag: title
    content: "Как эксплуатировать и настраивать Trino | Инжиниринг Данных"
description: "Конспект главы 12 Trino: The Definitive Guide на русском. Web UI, настройка запросов, память, параллелизм, JVM и resource groups."
sidebar:
  order: 12
  label: "12. Trino в продакшене"
tags:
  - books
  - trino
---

**Главная мысль:** поставить `cluster` Trino и держать его в рабочем состоянии день и ночь — разные дела. Для второго нужно видеть, что делает `cluster` (`Web UI`), уметь настроить запросы, память, параллелизм и JVM, а разную нагрузку разделить на `resource group`.

## О чём глава

В [главе 2](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/) вы поставили Trino, в [главе 5](/book-summaries/engineering/trino-the-definitive-guide/05-production-deployment/) собрали боевой `cluster`, а [глава 11](/book-summaries/engineering/trino-the-definitive-guide/11-integrations/) подключила к нему инструменты. Теперь авторы показывают, как им управлять: мониторинг через `Web UI`, настройка SQL-запросов, память, параллелизм, сеть, JVM и `resource group`.

![Путь от симптома к настройке: смотрим в Web UI, правим запрос, память, параллелизм, JVM, затем делим нагрузку](/assets/trino-the-definitive-guide/ch12-tuning-map.png)

Схема показывает порядок: наблюдение, настройка от запроса к узлу, разделение нагрузки.

## Мониторинг в Trino Web UI

`Web UI` работает на `coordinator` каждого `cluster` и показывает данные из системных таблиц Trino. Сверху на главной странице сводка по `cluster`, снизу список запросов.

### Сводка по cluster

| Показатель | Что означает |
|---|---|
| Running / Queued / Blocked Queries | запросы всех пользователей: выполняются, ждут очереди по правилам `resource group`, не могут двигаться (нет `split` или ресурсов) |
| Active Workers | живые `worker`; добавленные и убранные попадают сюда через `discovery service` |
| Runnable Drivers, Reserved Memory | среднее число готовых `driver` и зарезервированная память |
| Rows/Sec, Bytes/Sec, Worker Parallelism | скорость обработки всеми запросами и суммарное процессорное время потоков |

### Список запросов

Запросы ищут по пользователю, источнику, ID, `resource group` и тексту SQL. Фильтр State выбирает состояние, а неудачные запросы делит по причине: внутренняя, внешняя, ресурсная или ошибка пользователя.

Возьмём ID `20220816_064437_00007_bm6vn`:

- `20220816_064437` — дата и время запуска по UTC;
- `00007` — счётчик: седьмой запрос с запуска `coordinator`;
- `bm6vn` — случайный идентификатор `coordinator`.

Счётчик и идентификатор сбрасываются при перезапуске `coordinator`. Рядом с ID видны пользователь, источник (`source`) и `resource group`. Источник — это клиент, например `trino-cli` или `trino-jdbc`. Его задают флагом `--source` в CLI или параметром строки JDBC. Поэтому давайте разным приложениям разные источники: по ним удобно искать запросы и писать правила для `resource group`.

Сетка чисел под ID не подписана:

| Значение | Что означает |
|---|---|
| Completed, Running, Queued Splits | сколько `split` закончено, идёт и ждёт |
| Wall Time | время выполнения без очереди; растёт, даже пока вы листаете результат |
| Total Wall Time | то же вместе с очередью: столько ждёт пользователь |
| CPU Time | сумма процессорного времени всех потоков, поэтому часто больше `wall time`: четыре CPU по секунде дают 4 секунды |

Состояния запроса:

- `RUNNING` и `FINISHED` понятны сами; `USER CANCELLED` — запрос остановил пользователь; `USER ERROR` — в SQL ошибка синтаксиса или смысла;
- `QUEUED` — запрос ждёт по правилам `resource group`;
- `PLANNING` — строится план запроса. Если это длится заметно долго, проверьте память и процессор `coordinator`;
- `BLOCKED` — запрос ждёт ресурсов или `split`. Входить в это состояние и выходить из него нормально. Но если запрос застрял, смотрите память и настройки. Причина может быть и в клиенте: если он не успевает читать результат, возникает `back pressure`.

![Состояния запроса в Web UI: очередь, планирование, выполнение, блокировка, завершение или ошибка](/assets/trino-the-definitive-guide/ch12-query-states.png)

### Детали запроса

Клик по запросу открывает `Query Details`. Чаще её открывают разработчики Trino и опытные пользователи: чтобы читать эту страницу, нужно знать внутреннее устройство Trino. Вверху видны ID и состояние, остальное на вкладках.

#### Overview

Главное здесь — `Stages` и `Tasks`. Запрос `SELECT count(*) FROM lineitem` состоит из двух `stage`. `Stage 0` — один `task` на `coordinator`: он собирает результаты и делает итоговую агрегацию. `Stage 1` распределён: его `task` на каждом `worker` читают данные и считают частичную агрегацию.

![Запрос count(*) состоит из двух stage: stage 1 читает данные на worker, stage 0 суммирует результат](/assets/trino-the-definitive-guide/ch12-count-stages.png)

Для каждого `stage` страница показывает время, память и число `task` по состояниям. Гистограммы времени по `task` показывают, равномерно ли загружены `worker`. В таблице `task` ID записан как `stage.task`: `1.2` — второй `task` первого `stage`. Числа складываются вверх: CPU всех `task` равен CPU их `stage`, а CPU всех `stage` равен CPU запроса.

#### Остальные вкладки

- **Live Plan** показывает план запроса в реальном времени со счётчиками: видно, где запрос застрял.
- **Stage Performance** — подробная картина после завершения запроса: в каждом `task` видна цепочка `operator`.
- **Splits** — время создания и обработки `split`.
- **JSON** — вся информация о запросе в JSON.

## Настройка SQL-запросов

SQL декларативен: пользователь говорит, какие данные нужны, а порядок шагов выбирают планировщик и `cost-based optimizer` (`CBO`, см. [главу 4](/book-summaries/engineering/trino-the-definitive-guide/04-architecture/)). Но если запрос работает хуже ожиданий, нужно понять: это один запрос-выброс или проблема у многих похожих. Начнём с одного запроса.

### Статистика таблиц

Сначала проверьте статистику таблиц: `connector` Hive и PostgreSQL умеют её собирать. Посмотреть статистику можно командой `SHOW STATS`, добавить — командой `ANALYZE`.

```sql
SHOW STATS FOR tpch.tiny.orders;
```

```text
  column_name  | data_size | distinct_values_count | nulls_fraction | row_count | low_value  | high_value 
---------------+-----------+-----------------------+----------------+-----------+------------+------------
 orderkey      |      NULL |               15000.0 |            0.0 |      NULL | 1          | 60000      
 custkey       |      NULL |                1000.0 |            0.0 |      NULL | 1          | 1499       
 orderstatus   |       3.0 |                   3.0 |            0.0 |      NULL | NULL       | NULL       
 totalprice    |      NULL |               14996.0 |            0.0 |      NULL | 874.89     | 466001.28  
 orderdate     |      NULL |                2401.0 |            0.0 |      NULL | 1992-01-01 | 1998-08-02 
 orderpriority |      42.0 |                   5.0 |            0.0 |      NULL | NULL       | NULL       
 clerk         |   15000.0 |                1000.0 |            0.0 |      NULL | NULL       | NULL       
 shippriority  |      NULL |                   1.0 |            0.0 |      NULL | 0          | 0          
 comment       |  727249.0 |               14995.0 |            0.0 |      NULL | NULL       | NULL       
 NULL          |      NULL |                  NULL |           NULL |   15000.0 | NULL       | NULL       
(10 rows)
```

Здесь видны число уникальных значений, доля `NULL`, минимум и максимум столбцов. Последняя строка с `NULL` в имени хранит число строк таблицы. Без статистики `CBO` не выберет хороший план: пример вы увидите в практике.

### Порядок join

`Join` — одна из самых дорогих операций, поэтому настройку начинают с него. Порядок смотрят через `EXPLAIN`. Правило: меньший вход должен быть на `build side` — это вход `hash join`, из которого строится хеш-таблица в памяти. Этот вход читают целиком и держат в памяти, поэтому он должен быть меньшим. Чтобы понять, верный ли порядок выбрал Trino, нужно знать данные, а иногда придётся запускать пробные запросы.

Если порядок неудачный, `CBO` обходят свойством `optimizer.join-reordering-strategy` в `config.properties` или `session property` `join_reordering_strategy` для одного запроса. Значения такие:

| Значение | Что делает |
|---|---|
| `AUTOMATIC` | решает `CBO` по стоимости |
| `ELIMINATE_CROSS_JOINS` | переставляет таблицы, только чтобы убрать `cross join`, иначе держит порядок из SQL: хороший компромисс |
| `NONE` | держит строго порядок таблиц из запроса |

```sql
SHOW SESSION LIKE 'join_reordering%';
SET SESSION join_reordering_strategy = 'ELIMINATE_CROSS_JOINS';
SHOW SESSION LIKE 'join_reordering%';
SHOW SESSION LIKE 'push_%aggregation%';
```

```text
           Name           |   Value   |  Default  |  Type   |                                     Description                                     
--------------------------+-----------+-----------+---------+-------------------------------------------------------------------------------------
 join_reordering_strategy | AUTOMATIC | AUTOMATIC | varchar | Join reordering strategy. Possible values: [NONE, ELIMINATE_CROSS_JOINS, AUTOMATIC] 
(1 row)
SET SESSION
           Name           |         Value         |  Default  |  Type   |                                     Description                                     
--------------------------+-----------------------+-----------+---------+-------------------------------------------------------------------------------------
 join_reordering_strategy | ELIMINATE_CROSS_JOINS | AUTOMATIC | varchar | Join reordering strategy. Possible values: [NONE, ELIMINATE_CROSS_JOINS, AUTOMATIC] 
(1 row)
                 Name                  | Value | Default |  Type   |              Description               
---------------------------------------+-------+---------+---------+----------------------------------------
 push_aggregation_through_outer_join   | true  | true    | boolean | Allow pushing aggregations below joins 
 push_partial_aggregation_through_join | true  | true    | boolean | Push partial aggregations below joins  
(2 rows)
```

### Настройка CBO и эвристик

По умолчанию `CBO` переставляет до 9 таблиц за раз. Для 20 таблиц он разобьёт поиск на три части: первые 9 таблиц, вторые 9, оставшиеся 2. Предел нужен, потому что число порядков растёт факториально. Его поднимает `optimizer.max-reordered-joins`, но тогда Trino тратит много ресурсов на оптимизацию, а цель `CBO` — не лучший план, а достаточно хороший.

> **Пояснение:** в Trino 484 `optimizer.max-reordered-joins` по умолчанию равно 8, а не 9. Свойство `push_aggregation_through_join` из книги теперь называется `push_partial_aggregation_through_join`; есть и `push_aggregation_through_outer_join`.

Кроме стоимости, Trino применяет эвристики: они не считают стоимость и не всегда дают лучший результат. Агрегации идут параллельно: их делят на части, раздают `worker` и собирают итог.

- **Частичная агрегация перед `join`** уменьшает данные до `join`. Включают её `optimizer.push-aggregation-through-outer-join` или `session property`. Итоговая агрегация всё равно идёт после `join`. Выгода зависит от данных: при очень селективном `join` быстрее агрегировать после него.
- **Частичная агрегация перед итоговой** видна в плане: `Aggregate[type = PARTIAL]` в `Fragment 1` на `worker` и `Aggregate[type = FINAL]` в `Fragment 0`.

```sql
EXPLAIN SELECT orderstatus, count(*) AS cnt FROM tpch.tiny.orders GROUP BY orderstatus;
```

```text
                                        Query Plan                                        
------------------------------------------------------------------------------------------
 Trino version: 484                                                                       
 Fragment 0 [HASH]                                                                        
     Output layout: [orderstatus, count]                                                  
     Output partitioning: SINGLE []                                                       
     Output[columnNames = [orderstatus, cnt]]                                             
     │   Layout: [orderstatus:varchar(1), count:bigint]                                   
     │   Estimates: {rows: 3 (42B), cpu: 0, memory: 0B, network: 0B}                      
     │   cnt := count                                                                     
     └─ Aggregate[type = FINAL, keys = [orderstatus]]                                     
        │   Layout: [orderstatus:varchar(1), count:bigint]                                
        │   Estimates: {rows: 3 (42B), cpu: 205.08k, memory: 42B, network: 0B}            
        │   count := count(count_0)                                                       
        └─ LocalExchange[partitioning = HASH, arguments = [orderstatus::varchar(1)]]      
           │   Layout: [orderstatus:varchar(1), count_0:bigint]                           
           │   Estimates: {rows: 15000 (205.08kB), cpu: 205.08k, memory: 0B, network: 0B} 
           └─ RemoteSource[sourceFragmentIds = [1]]                                       
                  Layout: [orderstatus:varchar(1), count_0:bigint]                        
                                                                                          
 Fragment 1 [tpch:orders:15000]                                                           
     Output layout: [orderstatus, count_0]                                                
     Output partitioning: HASH [orderstatus]                                              
     Aggregate[type = PARTIAL, keys = [orderstatus]]                                      
     │   Layout: [orderstatus:varchar(1), count_0:bigint]                                 
     │   Estimates: {rows: 15000 (205.08kB), cpu: ?, memory: ?, network: ?}               
     │   count_0 := count(*)                                                              
     └─ TableScan[table = tpch:tiny:orders]                                               
            Layout: [orderstatus:varchar(1)]                                              
            Estimates: {rows: 15000 (73.25kB), cpu: 73.25k, memory: 0B, network: 0B}      
            orderstatus := tpch:orderstatus                                               
                :: [[F], [O], [P]]                                                        
                                                                                          
                                                                                          
(1 row)
```

Частичная агрегация выгодна, когда у ключей группировки мало уникальных значений: данные сжимаются до передачи по сети. Хеш-таблица частичной агрегации занимает по умолчанию 16 MB, размер меняет `task.max-partial-aggregation-memory`. Если уникальных ключей очень много, агрегация только замедляет запрос.

## Управление памятью

Подобрать память непросто: на неё влияют число `worker`, память `coordinator` и `worker`, число и тип источников, форма запросов и число пользователей. Всё вместе — нагрузка (`workload`). Выберите отправную точку, потом смотрите и подстраивайте. Все значения — размеры внутри JVM, и настройка JVM должна их допускать.

Для мелких запросов лимит можно снизить, а параллелизм повысить; для крупных — наоборот. Размер запроса зависит от его формы (сколько в нём соединений таблиц, агрегаций и оконных функций) и от объёма входных данных. Память задают три свойства `config.properties`:

- `query.max-memory-per-node` — максимум одного запроса на одном `worker`; превышение убивает запрос с ошибкой `EXCEEDED_LOCAL_MEMORY_LIMIT`;
- `query.max-memory` — максимум одного запроса на всех `worker`, ошибка `EXCEEDED_GLOBAL_MEMORY_LIMIT`;
- `query.max-total-memory` — максимум всех выделений памяти одного запроса на весь `cluster`, поэтому он больше `query.max-memory`; превышение даёт ту же ошибку.

Пример из книги: один `coordinator` и десять одинаковых `worker` по 50 GB физической памяти.

```properties
# jvm.config
-Xmx38G

# config.properties
query.max-memory-per-node=16GB
memory.heap-headroom-per-node=9GB
query.max-memory=50GB
query.max-total-memory=60GB
```

![Пример памяти: 50 GB на worker, из них 38 GB heap, лимит запроса 16 GB на worker и 50 GB на cluster](/assets/trino-the-definitive-guide/ch12-memory-layout.png)

Расчёт такой:

- Около 12 GB уходит операционной системе и процессам вне JVM, например мониторингу, поэтому `heap` равен 38 GB.
- Авторы считают запросы средними и крупными и учитывают `data skew`. Лимит одного запроса на весь `cluster` — 50 GB.
- Число `partition` хеша не должно превышать число `worker`. Для 8 `partition` доля равна 50 / 8, около 6,25 GB на `worker`. Лимит на узел 16 GB больше доли примерно в 2,5 раза: это запас на перекос.

> **Пояснение:** число `partition` хеша в книге задаёт `query.initial-hash-partitions`, в Trino 484 его роль играет `query.max-hash-partition-count` (по умолчанию 100). Политика `query.low-memory-killer.policy` по умолчанию равна `total-reservation-on-blocked-nodes`.

Чтобы избежать взаимной блокировки по памяти, задают `query.low-memory-killer.policy`. `total-reservation` убивает самый крупный запрос на `cluster`, `total-reservation-on-blocked-nodes` — тот, что занимает больше всех памяти на заблокированных узлах.

Эти числа — допущения для старта, их правят по нагрузке. Если BI-инструмент создаёт много мелких запросов, обычно хватает добавить `worker`. Если подключили источник с огромными данными, лимиты придётся поднимать.

Все `worker` по рекомендации одинаковы (один образ VM или размер контейнера), поэтому смена памяти означает замену всех `worker`. А если нагрузки сильно различаются (быстрые `ad hoc` запросы и долгие тяжёлые процессы), им нужны разные настройки `worker` и мониторинга. Тогда лучше разделить их на разные `cluster`.

## Параллелизм `task`

Две настройки `config.properties` меняют чаще всего; остальные есть в документации.

- **`task.max-worker-threads`** — число потоков обработки; по умолчанию CPU × 2 (24 для двух шестиядерных процессоров). Если все потоки заняты, а процессор загружен слабо, значение можно увеличить. Повышайте понемногу: слишком большое число вредит из-за расхода памяти и переключения контекста.
- **`task.concurrency`** — параллелизм `operator`: `join` и агрегации делят данные локально и считают параллельно. Книга называет значение по умолчанию 16, в 484 оно зависит от числа CPU. При многих одновременных запросах высокое значение замедляет из-за переключения контекста, при малой нагрузке ускоряет.

## Планирование на worker

Настраивают число `split` на `task`, на узел и локальное планирование. Каждый `worker` обрабатывает ограниченное число `split`: по умолчанию 100, меняется `node-scheduler.max-splits-per-node`. Повышайте, если `worker` упёрлись в лимит, но недогружены. Можно поднять и `node-scheduler.max-pending-splits-per-task`: это очередь работы, из неё `worker` берут новую, когда закончат текущую. Значение не должно превышать лимит на узел.

> **Пояснение:** в Trino 484 `max-splits-per-node` по умолчанию равно 256, а `max-pending-splits-per-task` заменено на `node-scheduler.min-pending-splits-per-task` (по умолчанию 16).

## Сеть и exchange

На скорость влияют сеть внутри `cluster` и близость к источникам. Клиенты `exchange` запрашивают данные у `task` потоками: по умолчанию 25, меняет `exchange.client-threads`. Больше потоков ускоряет работу при большом `cluster` или высоком параллелизме: когда данных много, их быстрее забирают. Но каждый поток занимает память.

Данные лежат в буферах с обеих сторон, размеры задают отдельно, оба по умолчанию 32 MB: `sink.max-buffer-size` у источника и `exchange.max-buffer-size` у получателя. Больший буфер у источника повышает пропускную способность, у получателя — позволяет принять больше данных до `back pressure`.

## Настройка JVM

Файл `etc/jvm.config` (из [главы 2](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/)) содержит параметры запуска JVM. Для продакшена память увеличивают:

```properties
-server
-Xms64G
-Xmx64G
-XX:G1HeapRegionSize=32M
-XX:+ExplicitGCInvokesConcurrent
-XX:+ExitOnOutOfMemoryError
-XX:+HeapDumpOnOutOfMemoryError
-XX:-OmitStackTraceInFastThrow
-XX:ReservedCodeCacheSize=512M
```

`-Xmx` задаёт максимум памяти JVM, `-Xms` — начальный размер. Рекомендация: оба равны и составляют около 80% физической памяти, остальное нужно системе. Мелкие процессы вроде мониторинга можно держать рядом, но не тяжёлое ПО: Apache Spark и Trino не стоит ставить на одно железо.

При подозрении на проблемы со сборкой мусора (`GC`) включают отладочные флаги. Но долгая пауза `GC` при нормальной работе — редкость, и её нужно расследовать. Первый шаг обычно такой: обновить JVM и Trino, оба регулярно ускоряются.

> **Пояснение:** книга требует Java 17, Trino 484 работает на Java 25. Флаги вроде `-XX:+PrintGCDetails` в новых JVM удалены, журнал `GC` включает `-Xlog:gc*`.

Авторы предупреждают: настройка JVM сложна. Меняйте параметры понемногу и сначала на тестовых средах.

## Resource groups

`Resource group` ограничивает использование ресурсов. Настройка состоит из двух частей. Группа — именованный набор лимитов (CPU, память, число одновременных запросов, приоритеты очереди): изолированная часть `cluster`. `Selector` отправляет каждый входящий запрос в нужную группу.

Менеджер по умолчанию читает файл. Его включают в `etc/resource-groups.properties`, а группы и селекторы лежат в JSON; настраивать их нужно только на `coordinator`:

```properties
resource-groups.configuration-manager=file
resource-groups.config-file=etc/resource-groups.json
```

В JSON три ключа: `rootGroups`, `selectors` и необязательный `cpuQuotaPeriod`. Пример из двух групп и двух селекторов (проверен на Trino 484, файл `scripts/trino-code/ch12_resource-groups.json`):

```json
{
  "rootGroups": [
    {"name": "ddl", "maxQueued": 100, "hardConcurrencyLimit": 10, "softMemoryLimit": "10%"},
    {"name": "ad-hoc", "maxQueued": 50, "hardConcurrencyLimit": 1, "softMemoryLimit": "100%"}
  ],
  "selectors": [
    {"queryType": "DATA_DEFINITION", "group": "ddl"},
    {"group": "ad-hoc"}
  ]
}
```

![Селекторы отправляют DDL в группу ddl, остальные запросы в группу ad-hoc](/assets/trino-the-definitive-guide/ch12-resource-groups.png)

Когда группа достигает лимита запросов или памяти, новый запрос ждёт в очереди. Если очередь (`maxQueued`) полна, запрос отклоняется, и клиент получает ошибку. Группа `ad-hoc` берёт все не-DDL-запросы: один одновременно, до 50 в очереди, память до 100%. DDL-запросы короткие и лёгкие, поэтому у них своя группа с 10 запросами и 10% памяти: они не ждут за долгими `ad hoc` запросами.

Порядок селекторов важен: их проверяют сверху вниз, первое совпадение определяет группу, и совпасть должны все указанные условия. Если поменять селекторы местами, в `ad-hoc` попадёт всё, включая DDL, а `ddl` останется пустой.

### Свойства группы

| Свойство | Смысл |
|---|---|
| `name`, `maxQueued`, `hardConcurrencyLimit` | обязательные: имя, максимум в очереди, максимум одновременных запросов |
| `softMemoryLimit` | обязательное: максимум памяти запущенных запросов (GB или %); при достижении новые ждут |
| `softCpuLimit`, `hardCpuLimit` | необязательные лимиты CPU за период `cpuQuotaPeriod`: мягкий штрафует запросы, жёсткий отклоняет их до конца периода |
| `schedulingPolicy`, `schedulingWeight` | как выбирать запрос из очереди; вес работает вместе с политикой |
| `jmxExport`, `subGroups` | показ через JMX (по умолчанию `false`); вложенные группы |

### Политика планирования

- `fair` — очередь FIFO; подгруппы с очередями чередуются.
- `query_priority` — приоритет задаёт клиент через `session property` `query_priority`; у подгрупп та же политика.
- `weighted_fair` — подгруппу выбирают пропорционально `schedulingWeight`.

### Правила селекторов

В селекторе обязательно `group`. Последний селектор лучше оставить только с группой: он станет явным запасным вариантом. Остальные условия необязательны, значения могут быть регулярными выражениями: `user` (имя), `source` (например `trino-cli`), `queryType` (`DATA_DEFINITION`, `DELETE`, `DESCRIBE`, `EXPLAIN`, `INSERT`, `SELECT`) и `clientTags`. Источник и теги задают в CLI:

```bash
trino --user mfuller --source mfuller-cli
trino --user mfuller --client-tags adhoc-queries
```

## Итоги главы

- `Web UI` показывает состояние `cluster`, список запросов и детали каждого: `stage`, `task`, память и план.
- Настройку запроса начинают со статистики (`SHOW STATS`, `ANALYZE`) и порядка `join`: меньший вход должен быть на `build side`.
- Порядок `join` и эвристики можно менять через `session property`, но выигрыш зависит от данных: проверяйте на своих запросах.
- Память задают через `query.max-memory-per-node`, `query.max-memory` и `query.max-total-memory`; запрос выше лимита убивает ошибка `EXCEEDED_*_MEMORY_LIMIT`.
- `Heap` занимает около 80% памяти машины, лимиты памяти задают как допущение и правят по нагрузке.
- Параллелизм, число `split` и буферы `exchange` повышают постепенно.
- Разные нагрузки разделяют: `resource group` в одном `cluster` или отдельные `cluster`. Порядок селекторов важен.

## Ключевые термины

| Термин | Значение |
|---|---|
| `Web UI` | страница `coordinator` в браузере с состоянием `cluster` и запросов |
| `wall time` | реальное время выполнения, в отличие от `CPU time` |
| `back pressure` | запрос замедляется, когда получатель данных не успевает |
| `build side` | вход `hash join`, из которого строят хеш-таблицу |
| `partial aggregation` | частичная агрегация на `worker` перед итоговой |
| `GC` | сборка мусора в JVM |
| `resource group` | набор лимитов для группы запросов |
| `selector` | правило, которое отправляет запрос в `resource group` |

## Что это значит на практике

- Ставьте разный `source` каждому приложению и ETL-процессу: по нему удобно искать запросы в `Web UI` и писать правила `resource group`.
- Перед тюнингом проверьте `SHOW STATS` всех таблиц запроса. Без статистики `CBO` работает вслепую.
- Не меняйте память на глаз: запишите допущения и правьте по нагрузке.
- Правила `resource group` храните в git и проверяйте на тестовом `cluster`: ошибка в порядке селекторов отправит все запросы в одну группу.

## Практика в Trino

Запустите Trino 484: `docker run --name trino -d -p 8080:8080 trinodb/trino:484`, затем `docker exec -it trino trino`. Блоки идут по порядку.

### Шаг 1. Таблицы без статистики

Копируем две таблицы из `tpch.tiny` в `memory`. Этот `connector` не собирает статистику (`ANALYZE` даёт ошибку `This connector does not support analyze`), поэтому известно только число строк.

```sql
CREATE SCHEMA IF NOT EXISTS memory.ch12;
DROP TABLE IF EXISTS memory.ch12.orders_copy;
DROP TABLE IF EXISTS memory.ch12.customer_copy;
CREATE TABLE memory.ch12.orders_copy AS SELECT * FROM tpch.tiny.orders;
CREATE TABLE memory.ch12.customer_copy AS SELECT * FROM tpch.tiny.customer;
SHOW STATS FOR memory.ch12.orders_copy;
```

```text
CREATE SCHEMA
DROP TABLE
DROP TABLE
CREATE TABLE: 15000 rows
CREATE TABLE: 1500 rows
  column_name  | data_size | distinct_values_count | nulls_fraction | row_count | low_value | high_value 
---------------+-----------+-----------------------+----------------+-----------+-----------+------------
 orderkey      |      NULL |                  NULL |           NULL |      NULL | NULL      | NULL       
 custkey       |      NULL |                  NULL |           NULL |      NULL | NULL      | NULL       
 orderstatus   |      NULL |                  NULL |           NULL |      NULL | NULL      | NULL       
 totalprice    |      NULL |                  NULL |           NULL |      NULL | NULL      | NULL       
 orderdate     |      NULL |                  NULL |           NULL |      NULL | NULL      | NULL       
 orderpriority |      NULL |                  NULL |           NULL |      NULL | NULL      | NULL       
 clerk         |      NULL |                  NULL |           NULL |      NULL | NULL      | NULL       
 shippriority  |      NULL |                  NULL |           NULL |      NULL | NULL      | NULL       
 comment       |      NULL |                  NULL |           NULL |      NULL | NULL      | NULL       
 NULL          |      NULL |                  NULL |           NULL |   15000.0 | NULL      | NULL       
(10 rows)
```

### Шаг 2. Python-клиент: источник, ID запроса и лимит памяти

Скрипт задаёт `source`, читает свой запрос из `system.runtime.queries` (оттуда берёт данные `Web UI`) и ловит ошибку лимита памяти. `Session property` `query_max_memory_per_node` работает, хотя `SHOW SESSION` его не показывает.

```python
"""Глава 12: источник запроса, ID запроса и ошибка по лимиту памяти (Python-клиент trino)."""
import re

import trino
from trino.exceptions import TrinoQueryError


def connect(**kwargs):
    return trino.dbapi.connect(host="localhost", port=8086, user="demo", **kwargs)


# 1. Запрос с понятным источником (source) и тегом клиента (client_tags).
conn = connect(source="ch12-demo", client_tags=["adhoc-queries"])
cur = conn.cursor()
cur.execute("SELECT count(*) FROM tpch.tiny.orders")
print("строк в orders:", cur.fetchall()[0][0])

# ID запроса: YYYYMMDD_HHMMSS_счётчик_идентификатор-coordinator
query_id = cur.query_id
print("формат ID верный:", bool(re.fullmatch(r"\d{8}_\d{6}_\d{5}_\w{5}", query_id)))

# Тот же запрос в системной таблице: именно её показывает Web UI.
cur2 = connect().cursor()
cur2.execute(
    "SELECT \"user\", source, state, resource_group_id FROM system.runtime.queries WHERE query_id = ?",
    (query_id,),
)
print(cur2.fetchall())

# 2. Лимит памяти на узел: запрос завершается ошибкой, а не занимает всю память.
conn = connect(session_properties={"query_max_memory_per_node": "1MB"})
cur = conn.cursor()
try:
    cur.execute(
        "SELECT orderkey, count(*) AS lines FROM tpch.sf1.lineitem "
        "GROUP BY orderkey ORDER BY lines DESC, orderkey LIMIT 3"
    )
    cur.fetchall()
except TrinoQueryError as e:
    print("ошибка:", e.error_name)
```

```text
строк в orders: 15000
формат ID верный: True
[['demo', 'ch12-demo', 'FINISHED', ['global']]]
ошибка: EXCEEDED_LOCAL_MEMORY_LIMIT
```

### Задания

**Задание 1.** Сравните оценку числа строк после фильтра `orderstatus = 'F'` в `tpch.tiny.orders` с реальным числом строк.

<details>
<summary>Решение</summary>

`SHOW STATS FOR (SELECT ...)` оценивает результат запроса, а не таблицы.

```sql
SHOW STATS FOR (SELECT * FROM tpch.tiny.orders WHERE orderstatus = 'F');
SELECT count(*) AS real_rows FROM tpch.tiny.orders WHERE orderstatus = 'F';
```

```text
  column_name  | data_size | distinct_values_count | nulls_fraction | row_count | low_value  | high_value 
---------------+-----------+-----------------------+----------------+-----------+------------+------------
 orderkey      |      NULL |                  NULL |            0.0 |      NULL | 3          | 59975      
 custkey       |      NULL |                  NULL |            0.0 |      NULL | 1          | 1499       
 orderstatus   |       1.0 |                   1.0 |            0.0 |      NULL | NULL       | NULL       
 totalprice    |      NULL |                  NULL |            0.0 |      NULL | 874.89     | 408345.74  
 orderdate     |      NULL |                  NULL |            0.0 |      NULL | 1992-01-01 | 1995-05-27 
 orderpriority |      42.0 |                  NULL |            0.0 |      NULL | NULL       | NULL       
 clerk         |   15000.0 |                  NULL |            0.0 |      NULL | NULL       | NULL       
 shippriority  |      NULL |                  NULL |            0.0 |      NULL | 0          | 0          
 comment       |  354862.0 |                  NULL |            0.0 |      NULL | NULL       | NULL       
 NULL          |      NULL |                  NULL |           NULL |    7304.0 | NULL       | NULL       
(10 rows)
 real_rows 
-----------
      7304 
(1 row)
```

Оценка (`row_count`) равна реальному числу: у `tpch` точная статистика.
</details>

**Задание 2.** Выключите переупорядочивание (`join_reordering_strategy = 'NONE'`), выберите `join_distribution_type = 'PARTITIONED'` и поменяйте порядок таблиц в запросе. Какая таблица попадает на `build side`? Подсказка: в плане левый вход читает `Fragment 2`, а правый (`build side`) — `Fragment 3`.

<details>
<summary>Решение</summary>

```sql
SET SESSION join_reordering_strategy = 'NONE';
SET SESSION join_distribution_type = 'PARTITIONED';
EXPLAIN SELECT count(*)
FROM memory.ch12.orders_copy AS o JOIN memory.ch12.customer_copy AS c ON c.custkey = o.custkey;
EXPLAIN SELECT count(*)
FROM memory.ch12.customer_copy AS c JOIN memory.ch12.orders_copy AS o ON c.custkey = o.custkey;
```

Оставим фильтром только фрагменты и таблицы:

```bash
scripts/trino-code/trino-sql < scripts/trino-code/ch12_task2.sql | grep -oE "Fragment [23]|memory:ch12\.[a-z_]+"
```

```text
Fragment 2
memory:ch12.orders_copy
Fragment 3
memory:ch12.customer_copy
Fragment 2
memory:ch12.customer_copy
Fragment 3
memory:ch12.orders_copy
```

В первом запросе на `build side` попадает `customer_copy`, во втором — `orders_copy`: при `NONE` решает порядок из SQL. Второй вариант хуже, потому что хеш-таблица строится из большой таблицы.
</details>

**Задание 3.** Запустите тяжёлый запрос на `tpch.sf1.lineitem` с лимитом `query_max_memory_per_node` 10MB, затем 100MB. Что произойдёт?

<details>
<summary>Решение</summary>

```sql
SELECT orderkey, count(*) AS lines
FROM tpch.sf1.lineitem
GROUP BY orderkey
ORDER BY lines DESC, orderkey
LIMIT 3;
```

Лимит задаём флагом CLI, фильтр оставляет ошибку и результат:

```bash
for m in 10MB 100MB; do
  scripts/trino-code/trino-sql --session query_max_memory_per_node=$m < scripts/trino-code/ch12_task3.sql \
    | grep -oE "exceeded per-node memory limit of [0-9A-Z]+|^ +[0-9]+ \| +[0-9]+"
done
```

```text
exceeded per-node memory limit of 10MB
        7 |     7
       68 |     7
      129 |     7
```

При 10MB запрос убит ошибкой `EXCEEDED_LOCAL_MEMORY_LIMIT`, при 100MB ответ получен.
</details>

## Вопросы для самопроверки

1. Что значит ID `20220816_064437_00007_bm6vn` и что с ним происходит после перезапуска `coordinator`?
2. Почему `CPU Time` запроса часто больше `Wall Time`?
3. Почему меньший вход `join` должен быть на `build side`? Чем рискует запрос, если там большая таблица?
4. Чем различаются `query.max-memory-per-node`, `query.max-memory` и `query.max-total-memory`? Какие ошибки они дают?
5. Когда добавление `worker` решает проблему, а когда нужно менять память или делить `cluster`?
6. Что случится, если поменять селекторы в `resource-groups.json` местами?

Предыдущая: [Интеграция Trino с другими инструментами](/book-summaries/engineering/trino-the-definitive-guide/11-integrations/). Следующая: [Примеры из практики](/book-summaries/engineering/trino-the-definitive-guide/13-real-world-examples/).
