# Figures

| Глава | Figure | Идея | Наш файл | Статус |
|---|---|---|---|---|
| 1 | 1.1, 1.2, 1.5 | Request-response против событий и publish-subscribe | ch01-request-vs-events.png | redrawn (три фигуры в одной) |
| 1 | 1.3, 1.4 | Producer, broker, consumer и KRaft controller | ch01-cluster.png | redrawn (две фигуры в одной) |
| 1 | 1.6 | Подтверждение и повторная отправка | — | skipped: передано одной фразой, подробно в главе 3 |
| 1 | 1.7 | Schema Registry: ID схемы в сообщении | — | skipped: та же идея на ch06-registry-flow.png, в главе 1 ссылка на главу 6 |
| 1 | 1.8 | Архитектура Kafka Connect | — | skipped: передано текстом, подробно в главе 7 |
| 1 | 1.9 | RoutingService: маршрутизация по содержимому | ch01-routing.png | redrawn |
| 2 | 2.1, 2.2, 2.3 | Producer, topics, partitions, consumer; драфт Customer 360 | ch02-cluster-overview.png | redrawn (три фигуры в одной) |
| 2 | 2.4, 2.5, 2.7, 2.8, 2.11 | Партиции, ключ задаёт партицию, экземпляры consumer | ch02-key-ordering.png | redrawn (фигуры вместе) |
| 2 | 2.6 | Все партиции у одного consumer | — | skipped: передано одной фразой в тексте |
| 2 | 2.9, 2.10 | Реплики, leader и follower | ch02-replication.png | redrawn |
| 2 | 2.12 | Пример сообщения: ключ, значение, заголовок | — | skipped: показано таблицей на странице |
| 2 | 2.13 | Batch и offset | — | skipped: передано текстом |
| 2 | 2.14 | Каталог партиции и файлы сегментов | — | skipped: передано текстом и перечнем файлов |
| 2 | 2.15, 2.16 | Compaction, до и после | ch02-compaction.png | redrawn (две фигуры вместе) |
| 3 | 3.1, 3.7 | Путь сообщения: serializer, partitioner, batch, leader, ack, retry | ch03-producer-flow.png | redrawn (две фигуры в одной) |
| 3 | 3.2 | Выбор версии протокола | — | skipped: передано одной фразой в тексте |
| 3 | 3.3 | Структура клиентского приложения | — | skipped: простая схема, хватает текста |
| 3 | 3.4, 3.5 | Запросы клиентов, репликация и порты listener | ch03-listeners.png | redrawn (две фигуры в одной) |
| 3 | 3.6 | Запрос и кэш метаданных | — | skipped: передано в тексте |
| 3 | 3.8 | Customer 360: ключи и партиции | ch03-key-partitioning.png | redrawn |
| 3 | — | acks=0, 1, all (наша схема) | ch03-acks.png | own |
| 4 | 4.1, 4.3 | Цикл чтения: poll, deserialize, process, commit | — | skipped: пять шагов переданы нумерованным списком |
| 4 | 4.2, 4.4, 4.5, 4.6, 4.10, 4.11 | Consumer group: партиция только у одного consumer, две группы читают независимо | ch04-consumer-groups.png | redrawn (шесть фигур в одной) |
| 4 | 4.7, 4.8, 4.9 | Поиск coordinator, JoinGroup, SyncGroup | ch04-join-protocol.png | redrawn (три фигуры в одной) |
| 4 | 4.12, 4.13, 4.14 | Range, RoundRobin и Sticky при сбое | ch04-assignors-failure.png | redrawn (сравнение RoundRobin и Sticky; Range описан в тексте) |
| 4 | 4.15 | Протокол rebalance нового поколения | — | skipped: обмен запросами передан текстом |
| 4 | 4.16 | Чтение с заданного offset | — | skipped: показано кодом ch04_seek.py |
| 4 | 4.17 | Итоговая конфигурация consumer Customer 360 | — | skipped: те же настройки перечислены списком |
| 4 | 4.18, 4.19 | Потерянное обновление и optimistic locking | — | skipped: показано кодом ch04_optimistic_lock.py |
| 4 | 4.20, 4.21 | Lag и auto.offset.reset | ch04-offsets-lag.png | redrawn (две фигуры в одной, наш пример с offset 21-27) |
| 4 | 4.22 | Сжатие на стороне producer | — | skipped: четыре шага переданы текстом |
| 4 | 4.23 | REST Proxy между клиентами и Kafka | — | skipped: простая схема из трёх блоков |
| 5 | — | Карта главы: где Kafka подходит и где нет | ch05-use-cases.png | own |
| 5 | 5.1, 5.2 | Два способа хранить состояние клиента: retention и compacted topic | ch05-profile-state.png | redrawn (две фигуры в одной) |
| 5 | 5.3, 5.4, 5.5 | Kafka Connect: source и sink connectors | ch05-kafka-connect.png | redrawn (5.4 и 5.5 — цикл poll, описан в тексте) |
| 5 | 5.6, 5.7 | Путь логов: приложение, Fluentd, Kafka, Elasticsearch, Kibana | — | skipped: цепочка из трёх шагов, хватает нумерованного списка |
| 5 | 5.8 | Приложение для поиска мошенничества: читает и пишет topics | — | skipped: простая схема, хватает текста |
| 5 | 5.9 | Ссылочное сообщение (файл во внешнем хранилище) | — | skipped: показано кодом ch05_large.py |
| 5 | 5.10 | Пакетная загрузка в DWH из consumer | — | skipped: передана текстом |
| 5 | 5.11 | Порядок событий от двух producer при разной сетевой задержке | — | skipped: передан примером с временем в тексте |
| 5 | 5.12 | Архитектура RabbitMQ (Exchange, bindings, queues) | — | skipped: описана в тексте |
| 5 | 5.13 | Архитектура Pulsar и сравнение с Kafka | ch05-kafka-vs-pulsar.png | redrawn (с добавленной схемой Kafka для сравнения) |
| 6 | 6.1, 6.12, 6.13 | Schema Registry: регистрация схемы, schema ID в сообщении, получение схемы | ch06-registry-flow.png | redrawn (три фигуры в одной) |
| 6 | 6.2, 6.3, 6.4 | Составной объект и события на целый объект, на сущность, на один атрибут | ch06-fact-delta.png | redrawn (идея fact и delta event) |
| 6 | 6.5 | Aggregate event из трёх событий | — | skipped: передано в тексте |
| 6 | 6.6, 6.7 | Pull state on notification и гонка с удалением | — | skipped: передано в тексте |
| 6 | 6.8, 6.9, 6.14, 6.15 | Backward и forward compatibility, порядок обновления | ch06-compat-order.png | redrawn (четыре фигуры в одной) |
| 6 | 6.10, 6.11 | Transform-сервис и параллельный pipeline при смене версии | — | skipped: передано в тексте |
| 6 | 6.16 | Схемы и правила миграции в библиотеке клиента | — | skipped: передано в тексте |
| 6 | 6.17 | Миграция compacted topic через MigrationService | ch06-migration.png | redrawn |
| 7 | 7.1-7.4 | smart endpoints, ESB, service mesh, sidecar, control plane | — | skipped: пересказано текстом, на карте паттернов отмечено одним блоком |
| 7 | 7.5-7.9 | request-response: correlation ID и три способа вернуть ответ | — | skipped: сравнение сделано таблицей в тексте и примером кода |
| 7 | 7.10-7.11 | CQRS | — | skipped: идея простая, описана текстом |
| 7 | 7.12 | snapshot в MongoDB | — | skipped: показано кодом ch07_snapshot.py |
| 7 | 7.13 | tiered storage | — | skipped: пересказано списком |
| 7 | — | Наша карта паттернов главы | ch07-pattern-map.png | drawn: новая схема |
| 7 | 7.14-7.20 | Kafka Connect: коннекторы, converter, SMT | ch07-connect-pipeline.png | redrawn (несколько фигур в одной) |
| 7 | 7.21-7.23 | Task для таблиц и партиций | — | skipped: пересказано текстом |
| 7 | 7.22 | update_time как offset | — | skipped: пересказано текстом |
| 7 | 7.24-7.25 | Транзакция read-process-write | ch07-transaction.png | redrawn |
| 7 | 7.26-7.27 | API транзакции и isolation level | — | skipped: показано кодом ch07_transactions.py |
| 7 | 7.28 | Transactional outbox | ch07-outbox.png | redrawn |
| 8 | 8.1 | Приложение OrderEnrichmentService: потоки, локальный и удалённый state store | — | skipped: идея передана текстом и схемой ch08-streams-tasks |
| 8 | 8.2, 8.3, 8.4 | ETL, ELT и потоковая обработка | — | skipped: сравнение дано таблицей |
| 8 | 8.5 | Kafka Streams-приложение в нескольких instance, один group.id | ch08-streams-tasks.png | redrawn (вместе с 8.10 и 8.11) |
| 8 | 8.6, 8.7 | Эскиз ODS до и после CustomerJoinService | — | skipped: передано текстом, итоговый дизайн на ch08-customer360 |
| 8 | 8.8 | OrderCountingService: счётчики по регионам в двух instance | — | skipped: передано текстом и скриптом ch08_state_changelog.py |
| 8 | 8.9 | Topology: source, processing, sink | — | skipped: простая схема, хватает текста |
| 8 | 8.10, 8.11 | Tasks и их перенос на другой instance при сбое | ch08-streams-tasks.png | redrawn (сбой описан в тексте) |
| 8 | 8.12 | Окна tumbling, hopping, session | ch08-windows.png | redrawn |
| 8 | 8.13, 8.14 | Copartitioning и repartition по selectKey | ch08-join-rekey.png | redrawn |
| 8 | 8.15 | Pipeline CustomerJoinService | ch08-customer360.png | redrawn |
| 8 | 8.16 | Запрос к state store на другом instance | — | skipped: передано текстом |
| 8 | 8.17, 8.18 | Архитектура ksqlDB | — | skipped: передано текстом и таблицей |
| 8 | 8.19, 8.20 | Customer 360 на Flink с Kafka и без | — | skipped: передано текстом |
| 8 | 8.21 | Архитектура Flink: Client, JobManager, TaskManager | — | skipped: передано текстом |
| 9 | 9.1, 9.5 | Control plane (контроллеры) и data plane (brokers), стрелки связи | ch09-planes.png | redrawn (две фигуры в одной) |
| 9 | 9.2 | Путь обновления метаданных: клиент, broker, leader контроллер, followers, commit | ch09-metadata-update.png | redrawn |
| 9 | 9.3 | Кворум контроллеров в двух и трёх ЦОД | — | skipped: показано таблицей и скриптом ch09_quorum.py |
| 9 | 9.4 | Metadata log, snapshot, кэш в памяти | — | skipped: передано в тексте |
| 9 | 9.6 | Kafka с ZooKeeper | — | skipped: сравнение дано таблицей |
| 9 | 9.7, 9.8, 9.9 | Три схемы гибридного развёртывания | ch09-hybrid.png | redrawn (три фигуры в одной) |
| 9 | 9.10 | Обзор функций безопасности | — | skipped: передано таблицей |
| 9 | 9.11 | Получение сертификата (4 шага) | — | skipped: передано списком шагов |
| 9 | 9.12, 9.13 | Шифрование на клиентах и в прокси | ch09-e2ee.png | redrawn (две фигуры в одной) |
| 10 | — (наша схема) | Путь проекта: процесс, каталог событий, требования, Git, тесты | ch10-requirements-flow.png | redrawn (наша схема к тексту главы) |
| 10 | — (текстовый пример 10.1.2) | Цепочка событий заявки на кредит | ch10-loan-events.png | redrawn (наша схема к примеру) |
| 10 | 10.1, 10.2, 10.3 | GitOps: push-pipeline, pull request, Kubernetes operator | ch10-gitops.png | redrawn (три фигуры в одной) |
| 10 | 10.4-10.12 | Unit и integration тесты: mock, EmbeddedKafka, Testcontainers, выделенный кластер | ch10-test-options.png | redrawn (девять фигур сведены в одну сравнительную схему) |
| 11 | 11.1 | Стек метрик: JMX exporter, Prometheus, Grafana, Alertmanager | ch11-metrics-stack.png | redrawn |
| 11 | таблицы 11.1, 11.2 | Два компромисса настройки: задержка и пропускная способность, надёжность и доступность | ch11-tuning-tradeoffs.png | redrawn (наша схема по двум таблицам) |
| 11 | 11.2 | Stretched cluster на трёх площадках | ch11-stretched-cluster.png | redrawn |
| 11 | 11.3, 11.4 | Active-passive и active-active | ch11-dr-modes.png | redrawn (две фигуры в одной) |
| 12 | 12.1 | Low-code платформа: сценарий, deploy, topics, схемы, Flink jobs | ch12-low-code-deploy.png | redrawn |
| 12 | 12.2 | WASM в браузере: компиляция и runtime рядом с JS | — | skipped: передано в тексте, схема ничего не добавляет |
| 12 | 12.3, 12.4 | Serverless (Lambda публикует в Kafka) и edge-кластер | ch12-runtimes.png | redrawn (две фигуры в одной) |
| 12 | 12.5 | Путь producer в diskless Kafka | ch12-diskless-produce.png | redrawn |
| 12 | 12.6, 12.7 | Готовая модель и инкрементальное обучение | ch12-ml-streaming.png | redrawn (две фигуры в одной) |
| 0 | — | Карта книги: 12 глав в трёх частях (обзор) | ch00-book-map.png | own |
