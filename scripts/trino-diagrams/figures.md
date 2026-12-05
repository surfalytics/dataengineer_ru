# Figures

| Глава | Figure | Идея | Наш файл | Статус |
|---|---|---|---|---|
| 0 | (наш) | Карта книги: 13 глав в трёх частях | ch00-book-map.png | redrawn |
| 1 | Figure 1-1 | Большие данные подавляют | — | skipped: картинка-метафора |
| 1 | Figure 1-2 | Логотип Trino | — | skipped: логотип |
| 1 | Figure 1-3 | SQL для разных источников | ch01-sql-on-anything.png | redrawn |
| 1 | Figure 1-4 | Одна точка доступа SQL ко всем источникам | ch01-sql-on-anything.png | redrawn (объединён с 1-3) |
| 1 | Figure 1-5 | Сайт trino.io | — | skipped: скриншот |
| 1 | (наш) | federated query | ch01-federated-query.png | redrawn |
| 1 | (наш) | разделение хранения и вычислений | ch01-compute-storage.png | redrawn |
| 1 | Table 1-1 | Столбцы набора о полётах | — | skipped: список столбцов |
| 2 | (в книге рисунков нет) | пути установки: Docker или архив | ch02-install-path.png | redrawn (наш) |
| 2 | (в книге рисунков нет) | каталоги установки | ch02-install-dir.png | redrawn (наш) |
| 2 | (в книге рисунков нет) | файл свойств, catalog, полное имя | ch02-catalog-file.png | redrawn (наш) |
| 3 | Figure 3-1 | DBeaver показывает столбцы tpch.sf1.customer | — | skipped: скриншот интерфейса |
| 3 | Figure 3-2 | SQuirreL SQL Client с запросами | — | skipped: скриншот интерфейса |
| 3 | Figure 3-3 | Web UI: общая информация о кластере | — | skipped: скриншот интерфейса |
| 3 | (наша схема) | Все способы подключения к Trino | ch03-clients.png | redrawn |
| 3 | (наша схема) | Пять шагов подключения через JDBC | ch03-jdbc-steps.png | redrawn |
| 3 | (наша схема) | connector, catalog, schema, table | ch03-names.png | redrawn |
| 4 | Figure 4-1 | Обзор кластера: coordinator и worker | ch04-cluster.png | redrawn |
| 4 | Figure 4-2 | Связь coordinator, worker и источников | ch04-cluster.png | redrawn (объединён с 4-1) |
| 4 | Figure 4-3 | Клиент, coordinator и worker при выполнении запроса | ch04-cluster.png | redrawn (объединён с 4-1) |
| 4 | Figure 4-4 | worker вместе обрабатывают данные | ch04-cluster.png | redrawn (объединён с 4-1) |
| 4 | Figure 4-5 | SPI: metadata, statistics, data location, data stream | ch04-spi.png | redrawn |
| 4 | Figure 4-6 | От SQL-текста к плану запроса | ch04-plan-stages.png | redrawn |
| 4 | Figure 4-7 | SPI при планировании | ch04-spi.png | redrawn (объединён с 4-5) |
| 4 | Figure 4-8 | План превращается в распределённый | ch04-plan-stages.png | redrawn (объединён с 4-6) |
| 4 | Figure 4-9 | coordinator раздаёт task worker | ch04-plan-stages.png | redrawn (объединён с 4-6) |
| 4 | Figure 4-10 | splits между task и worker | ch04-task-driver.png | redrawn |
| 4 | Figure 4-11 | Параллельные driver в task | ch04-task-driver.png | redrawn (объединён с 4-10) |
| 4 | Figure 4-12 | Broadcast join | ch04-join-strategies.png | redrawn (вместе с distributed join) |
| 4 | (наш) | Цепочка правил оптимизации | ch04-optimizer-steps.png | redrawn |
| 5 | (в книге рисунков нет) | роли в cluster | ch05-cluster-roles.png | redrawn |
| 5 | (наш) | файлы в etc | ch05-config-files.png | redrawn |
| 5 | (наш) | цикл подбора размера | ch05-sizing-loop.png | redrawn |
| 6 | Figure 6-1 | Trino и PostgreSQL через JDBC в connector | ch06-postgres-jdbc.png | redrawn |
| 6 | Figure 6-2 | Несколько JDBC-соединений к PostgreSQL | ch06-jdbc-connections.png | redrawn |
| 6 | Table 6-1 | Число строк orders в схемах tpch | — | skipped: заменена запуском запроса в тексте |
| 6 | (наш) | Query pushdown: что уходит в базу | ch06-pushdown.png | redrawn |
| 6 | (наш) | Hive connector: HMS и файлы | ch06-hive-connector.png | redrawn |
| 7 | Figure 7-1, Table 7-1, 7-2 | Ключ Accumulo; логический и физический вид данных | ch07-accumulo-mapping.png | redrawn |
| 7 | Figure 7-2, 7-3, 7-4 | Архитектура Accumulo, параллельное чтение worker | ch07-accumulo-parallel.png | redrawn (объединены) |
| 7 | Table 7-3, 7-4 | Индекс и значения Accumulo | — | skipped: пересечение индексов описано текстом |
| 7 | (наш) | Kafka topic в хранилище через CTAS и INSERT | ch07-kafka-ctas.png | redrawn |
| 7 | Figure 7-5 | Логический план federated query | ch07-federated-plan.png | redrawn |
| 7 | Figure 7-6 | Pushdown | — | skipped: та же идея, что ch06-pushdown.png; в главе 7 ссылка на главу 6 |
| 8 | Table 8-1 | Свойства таблиц Hive | — | skipped: таблица свойств, описана в тексте |
| 8 | Tables 8-2 – 8-14 | Типы данных, форматы времени | — | skipped: таблицы, пересказаны в тексте |
| 8 | (наш) | Имя таблицы и источник метаданных | ch08-name-hierarchy.png | redrawn |
| 8 | (наш) | Как работает view | ch08-view-flow.png | redrawn |
| 8 | (наш) | Порядок WHERE, GROUP BY, HAVING | ch08-clause-order.png | redrawn |
| 9 | (нет рисунков в главе) | Карта групп функций | ch09-function-map.png | redrawn (наша схема) |
| 9 | (нет рисунков в главе) | UNNEST раскрывает вложенные массивы | ch09-unnest.png | redrawn (наша схема) |
| 9 | (нет рисунков в главе) | GROUP BY сжимает строки, окно нет | ch09-window-vs-group.png | redrawn (наша схема) |
| 9 | (нет рисунков в главе) | HLL по дням и слияние | ch09-hll-merge.png | redrawn (наша схема) |
| 10 | Figure 10-1 | Сетевые соединения Trino, которые нужно защитить | ch10-network-connections.png | redrawn |
| 10 | Figure 10-2 | Аутентификация LDAP | ch10-ldap-auth.png | redrawn |
| 10 | Figure 10-3 | Шифрование данных в движении | — | skipped: передано таблицей «в движении и в покое» |
| 10 | Figure 10-4 | Шифрование данных в покое | — | skipped: передано той же таблицей |
| 10 | Figure 10-5, 10-6 | HTTPS между клиентом и сервером, клиентом и coordinator | ch10-tls-keystore.png | redrawn (объединены) |
| 10 | Figure 10-7 | HTTPS между узлами cluster | — | skipped: идея в тексте и конфигурации |
| 10 | Figure 10-8 | Сертификат от CA и цепочка в truststore | ch10-ca-chain.png | redrawn |
| 10 | Figure 10-9 | Аутентификация сертификатом (mutual TLS) | — | skipped: пошаговый поток описан в тексте |
| 10 | Figure 10-10 | Настройка безопасности источника | — | skipped: идея в тексте |
| 10 | Table 10-1 | Открытый и зашифрованный текст | — | skipped: иллюстрация |
| 10 | Table 10-2 | Свойства HTTPS | — | пересобрана таблицей на странице |
| 11 | Figure 11-1 | Архитектура Amazon Athena | ch11-athena.png | redrawn |
| 11 | (наш) | Карта интеграций вокруг Trino | ch11-integrations-map.png | redrawn |
| 11 | (наш) | Airflow, Trino и Superset в одном пайплайне | ch11-pipeline.png | redrawn |
| 12 | Figure 12-1 | Главная панель Web UI | — | skipped: скриншот, поля описаны таблицей |
| 12 | Figure 12-2 | Список запросов | — | skipped: скриншот |
| 12 | Figure 12-3 | Карточка запроса в списке | — | skipped: скриншот, поля описаны таблицей |
| 12 | Figure 12-4 | Вкладки Query Details | — | skipped: скриншот |
| 12 | Figure 12-5 | Stages запроса count(*) | ch12-count-stages.png | redrawn |
| 12 | Figure 12-6 | Список task | — | skipped: скриншот |
| 12 | Figure 12-7 | Live Plan | — | skipped: скриншот |
| 12 | Figure 12-8 | Stage Performance | — | skipped: скриншот |
| 12 | (наша) | Карта главы | ch12-tuning-map.png | redrawn |
| 12 | (наша) | Состояния запроса | ch12-query-states.png | redrawn |
| 12 | (наша) | Пример памяти worker и cluster | ch12-memory-layout.png | redrawn |
| 12 | (наша) | Selectors и resource groups | ch12-resource-groups.png | redrawn |
| 13 | (в книге нет рисунков) | Платформы запуска: bare-metal, VM, контейнеры | ch13-platforms.png | redrawn |
| 13 | (наш) | Одинаковые и разные cluster | ch13-multi-clusters.png | redrawn |
| 13 | (наш) | Миграция с Hive как первый сценарий | ch13-hive-migration.png | redrawn |
