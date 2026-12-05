---
title: "Trino: The Definitive Guide, глава 5: Развёртывание в продакшене"
head:
  - tag: title
    content: "Как развернуть Trino в продакшене: cluster, RPM, Helm | Инжиниринг Данных"
description: "Конспект главы 5 Trino: The Definitive Guide на русском. Файлы конфигурации, launcher, cluster из coordinator и worker, RPM, облако, Helm chart, размер cluster."
sidebar:
  order: 5
  label: "5. Развёртывание в продакшене"
tags:
  - books
  - trino
---

**Главная мысль:** рабочий `cluster` Trino — это один `coordinator`, несколько `worker` и несколько небольших файлов конфигурации. Узлы Trino хранят состояние и работают параллельно, поэтому их берут крупными и немногими.

## О чём глава

После установки на одну машину ([глава 2](/book-summaries/engineering/trino-the-definitive-guide/02-installing-and-configuring/)) и [архитектуры](/book-summaries/engineering/trino-the-definitive-guide/04-architecture/) авторы переходят к `cluster`. Глава разбирает файлы конфигурации, `launcher`, установку вручную и из RPM, облако, Helm и выбор размера.

![Клиенты обращаются к coordinator, а он раздаёт task трём worker](/assets/trino-the-definitive-guide/ch05-cluster-roles.png)

Клиенты видят только `coordinator`, а `worker` выполняют его `task`.

## Файлы конфигурации

Все файлы лежат в директории `etc` внутри установки.

![Файлы в etc и их роли](/assets/trino-the-definitive-guide/ch05-config-files.png)

Файлы `catalog/*.properties` разберёт [глава 6](/book-summaries/engineering/trino-the-definitive-guide/06-connectors/).

### config.properties: роль сервера

Файл `etc/config.properties` решает, будет сервер `coordinator`, `worker` или оба сразу. В `cluster` нужен один `coordinator`, и лучше всего, если он только координирует. Конфигурации всех `worker` должны совпадать.

| Свойство | Что делает |
|---|---|
| `coordinator=true\|false` | По умолчанию `true`; `false` делает сервер `worker`. |
| `node-scheduler.include-coordinator` | Даёт работу самому `coordinator`. По умолчанию `true`. В больших `cluster` ставят `false`: ресурсы нужны ему для планирования и контроля запросов. |
| `http-server.http.port`, `http-server.https.port` | Порты HTTP и HTTPS (8080, 8443). Trino и между узлами, и с клиентами общается только по HTTP. |
| `discovery.uri` | Адрес `discovery service`, то есть `coordinator`, с портом, без слэша в конце. |

Свойства безопасности описаны в [главе 10](/book-summaries/engineering/trino-the-definitive-guide/10-security/).

### Логи

Необязательный файл `etc/log.properties` задаёт минимальный уровень логов для `logger`, то есть для пакетов и классов Java.

```properties
io.trino=INFO
io.trino.plugin.postgresql=DEBUG
```

Первая строка ставит для всех пакетов `io.trino` уровень `INFO`: он и так действует по умолчанию. Вторая включает отладку только для `connector` PostgreSQL. Уровни: `DEBUG`, `INFO`, `WARN`, `ERROR`. Авторы предупреждают: `DEBUG` очень многословен, поэтому включайте его только для нужного пакета.

В `var/log` три файла: `launcher.log` (старт и ошибки JVM), `server.log` (главный лог) и `http-request.log` (каждый HTTP-запрос от Web UI, CLI, JDBC и ODBC).

### node.properties

Файл `etc/node.properties` описывает один узел.

```properties
node.environment=production
node.id=ffffffff-ffff-ffff-ffff-ffffffffffff
node.data-dir=/var/trino/data
```

Имя среды `node.environment` обязательно и одинаково у всех узлов. Идентификатор `node.id` уникален и должен переживать перезапуски, поэтому его лучше задать: иначе при каждом старте он будет случайным.

### jvm.config

Файл `etc/jvm.config` — список ключей запуска JVM, по одному в строке, без кавычек.

```properties
-server
-Xmx4G
-XX:InitialRAMPercentage=80
-XX:MaxRAMPercentage=80
-XX:G1HeapRegionSize=32M
-XX:+ExplicitGCInvokesConcurrent
-XX:+ExitOnOutOfMemoryError
-XX:+HeapDumpOnOutOfMemoryError
-XX:-OmitStackTraceInFastThrow
-XX:ReservedCodeCacheSize=512M
-XX:PerMethodRecompilationCutoff=10000
-XX:PerBytecodeRecompilationCutoff=10000
-Djdk.attach.allowAttachSelf=true
-Djdk.nio.maxCachedBufferSize=2000000
-XX:+UnlockDiagnosticVMOptions
-XX:+UseAESCTRIntrinsics
```

Главный ключ — `-Xmx`: он задаёт максимальный `heap` (память кучи) процесса. После `OutOfMemoryError` JVM остаётся в неопределённом состоянии, поэтому Trino пишет дамп кучи и завершает процесс.

## Launcher

Команда `run` запускает Trino на переднем плане, а в продакшене его запускают демоном:

```text
$ bin/launcher start
Started as 48322
$ bin/launcher status
Running as 48322
```

Число 48322 — это PID, он меняется при каждом старте. Команда `stop` останавливает сервер корректно, `kill` убивает зависший процесс.

Опции `launcher` (`--etc-dir`, `--data-dir` и другие) меняют пути к файлам. Через них сервис из пакета RPM передаёт Trino свои пути.

> **Пояснение:** в Trino 484 `launcher` — готовый бинарный файл, Python не нужен, а опции пишутся с одним дефисом (`-etc-dir`). Trino 484 работает на Java 25.

## Установка cluster

Trino ставят на несколько машин вручную или через Ansible: архив и `etc` нужны на каждой. Конфигурация та же, что на одной машине, с тремя отличиями:

- `coordinator=true` на `coordinator` и `false` на `worker`;
- `node-scheduler.include-coordinator=false`;
- `discovery.uri` на всех узлах указывает на адрес `coordinator`.

Файл `coordinator`:

```properties
coordinator=true
node-scheduler.include-coordinator=false
http-server.http.port=8080
discovery.uri=http://<coordinator-ip-or-host-name>:8080
```

Файл `worker`:

```properties
coordinator=false
http-server.http.port=8080
discovery.uri=http://<coordinator-ip-or-host-name>:8080
```

На каждом узле выполняют `bin/launcher start`, сначала `coordinator`, потом `worker`.

Состав `cluster` проверяют запросом к `system.runtime.nodes`: в книге там три активных узла, `coordinator` и два `worker`. Статус узла отдаёт и REST API по адресу `/v1/info`.

## Установка из RPM

Пакет RPM из Maven Central ставят на CentOS, Red Hat Enterprise Linux и похожие системы: `sudo rpm -i trino-server-rpm-*.rpm --nodeps`. Флаг `--nodeps` нужен, потому что Python и Java из репозиториев обычно не подходят и их ставят отдельно. Пакет создаёт сервис, который стартует вместе с системой: `service trino [start|stop|restart|status]`.

Файлы лежат по стандарту Linux: библиотеки в `/usr/lib/trino/`, конфигурация в `/etc/trino`, логи в `/var/log/trino`. Как и архив, RPM ставит один узел, который работает и как `coordinator`, и как `worker`. Команда `rpm -e trino` удаляет всё, кроме логов.

> **Пояснение:** после версии 470 RPM-пакеты в Maven Central больше не публикуются. Для новых версий берите архив, образ Docker или Helm chart.

## Установка в облаке

Место запуска зависит от источников данных: нужна быстрая сеть до них. Trino работает на серверах, в виртуальных машинах, Docker и Kubernetes, в частных и публичных облаках.

Главное преимущество облака — динамический `cluster`: `worker` создают и удаляют по спросу. Организации управляют `cluster` через Concord или Terraform или пользуются поддержкой и продуктами компании Starburst.

## Helm chart для Kubernetes

Helm — популярный менеджер пакетов Kubernetes, и проект Trino поддерживает простой Helm chart. Шаги такие:

1. Создать Kubernetes-`cluster`. Trino нужно больше CPU и памяти, чем типичному stateless-приложению.
2. Добавить репозиторий: `helm repo add trino https://trinodb.github.io/charts/`.
3. Написать `myvalues.yaml`: память, `config.properties`, `catalog`, число `worker`.
4. Установить chart: `helm upgrade --install --values myvalues.yaml mycluster trino/trino`.
5. Открыть порт 8080 `coordinator` наружу (`port-forward`, `loadBalancer` или `ingress`).

Пример файла: пять `worker` и `catalog` `abyss` на `connector` `blackhole`.

```yaml
image:
  tag: "392"
server:
  workers: 5
additionalCatalogs:
  abyss: |-
    connector.name=blackhole
```

Изменения вносят в YAML и повторяют `helm upgrade`.

> **Пояснение:** книга ставит chart с `--version 0.8.0`. Для Trino 484 подходит версия chart 1.45.0 и `image.tag: "484"`.

## Размер cluster

Подбор размера сложен, поэтому его делают по циклу: шаги ниже повторяют и по данным мониторинга меняют размер и конфигурацию.

![Цикл подбора размера cluster](/assets/trino-the-definitive-guide/ch05-sizing-loop.png)


Trino не похож на типичное приложение из мелких stateless-узлов. `coordinator` и `worker` хранят состояние запросов, а много данных идёт от источников к `worker`, которые передают их друг другу и `coordinator`. Всё считается параллельно во многих потоках JVM. Поэтому узлы берут крупные: 16 vCPU и 64 GiB памяти и больше, и лучше меньше крупных, чем много мелких. Статичный `cluster` начинают минимум с четырёх `worker` и выделенного `coordinator`.

На скорость влияют CPU, память, сеть, источники, запросы и пользователи. Сочетание у каждого развёртывания своё, поэтому следите за `cluster` в Web UI ([глава 12](/book-summaries/engineering/trino-the-definitive-guide/12-trino-in-production/)).

## Итоги главы

- Конфигурация лежит в `etc`: `config.properties`, `node.properties`, `jvm.config`, `log.properties`, `catalog/*.properties`.
- Роль узла задаёт `coordinator=true|false`, а `worker` находят `coordinator` по `discovery.uri`.
- В `cluster` один `coordinator`, и в больших `cluster` ему запрещают работу `worker`.
- Ключ `-Xmx` задаёт память процесса, при `OutOfMemoryError` Trino пишет дамп и завершается.
- Состав `cluster` видно в `system.runtime.nodes`, по `/v1/info` и в Web UI.
- Узлы берут крупные (от 16 vCPU и 64 GiB), и начинают с четырёх `worker`.

## Ключевые термины

| Термин | Значение |
|---|---|
| `coordinator` | Узел, который принимает запросы и управляет выполнением. |
| `worker` | Узел, который выполняет `task`. |
| `discovery service` | Служба, через которую `worker` находят `coordinator`. |
| `launcher` | Скрипт `bin/launcher`, который запускает и останавливает сервер. |
| `heap` | Память кучи JVM, максимум задаёт `-Xmx`. |
| `Helm chart` | Пакет для установки Trino в Kubernetes. |

## Что это значит на практике

- Держите один `config.properties` для всех `worker` в git, Ansible или Helm.
- В продакшене ставьте `node-scheduler.include-coordinator=false` и задавайте `node.id`.
- Ставьте `cluster` рядом с данными: сеть до источников важна не меньше CPU.

## Практика в Trino

Запустите Trino в Docker: `docker run --name trino -d -p 8080:8080 trinodb/trino`, затем `docker exec -it trino trino`. Это один узел, он же `coordinator` и `worker`.

### Шаг 1. Смотрим узлы

Таблица `system.runtime.nodes` показывает все узлы `cluster`.

```sql
SELECT coordinator, state, node_version FROM system.runtime.nodes;
```

```text
 coordinator | state  | node_version 
-------------+--------+--------------
 true        | active | 484          
(1 row)
```

### Шаг 2. Считаем роли

Так проверяют, что `coordinator` один, а `worker` столько, сколько нужно.

```sql
SELECT count_if(coordinator) AS coordinators,
       count_if(NOT coordinator) AS workers,
       count(*) AS total_nodes
FROM system.runtime.nodes;
```

```text
 coordinators | workers | total_nodes 
--------------+---------+-------------
            1 |       0 |           1 
(1 row)
```

Здесь `workers = 0`: единственный узел сам считает данные.

### Задания

**Задание 1.** Выведите число строк в `lineitem`, `orders`, `partsupp` и `customer` из `tpch.tiny`, от большей таблицы к меньшей.

<details>
<summary>Решение</summary>

```sql
SELECT 'lineitem' AS table_name, count(*) AS row_count FROM tpch.tiny.lineitem
UNION ALL SELECT 'orders', count(*) FROM tpch.tiny.orders
UNION ALL SELECT 'partsupp', count(*) FROM tpch.tiny.partsupp
UNION ALL SELECT 'customer', count(*) FROM tpch.tiny.customer
ORDER BY row_count DESC;
```

```text
 table_name | row_count 
------------+-----------
 lineitem   |     60175 
 orders     |     15000 
 partsupp   |      8000 
 customer   |      1500 
(4 rows)
```

Больше всего строк в `lineitem`: запросы к таким большим таблицам дают основную нагрузку.

</details>

**Задание 2.** Выполните `SELECT count(*) AS lineitem_rows FROM tpch.tiny.lineitem`, затем найдите этот запрос в `system.runtime.queries` и посмотрите его состояние.

<details>
<summary>Решение</summary>

```sql
SELECT count(*) AS lineitem_rows FROM tpch.tiny.lineitem;

SELECT DISTINCT state
FROM system.runtime.queries
WHERE query = 'SELECT count(*) AS lineitem_rows FROM tpch.tiny.lineitem';
```

```text
 lineitem_rows 
---------------
         60175 
(1 row)
  state   
----------
 FINISHED 
(1 row)
```

Состояние `FINISHED` значит, что запрос завершился.

</details>

Файлы: `scripts/trino-code/ch05_*.sql`.

## Вопросы для самопроверки

1. Почему в большом `cluster` на `coordinator` ставят `include-coordinator=false`?
2. Чем конфигурация `worker` отличается от конфигурации `coordinator`?
3. Почему узлы Trino берут крупными?
4. Как проверить, что все `worker` присоединились к `cluster`?

Предыдущая: [Архитектура Trino](/book-summaries/engineering/trino-the-definitive-guide/04-architecture/). Следующая: [Подключение источников через connector](/book-summaries/engineering/trino-the-definitive-guide/06-connectors/).
