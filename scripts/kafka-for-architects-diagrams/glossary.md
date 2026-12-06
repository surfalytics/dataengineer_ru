# Глоссарий книги Kafka for Architects

Одна форма на термин. Формы взяты из глоссариев Data Contracts, Stream Processing with Apache Flink и DDIA. Названия продуктов (Kafka, Kafka Connect, Kafka Streams, ksqlDB, KRaft, ZooKeeper, Avro, Protobuf, Debezium, MirrorMaker) пишем как в оригинале.

| English | Как пишем | Не писать | Пояснение |
|---|---|---|---|
| topic | `topic` | топик | Именованный журнал событий в Kafka. Состоит из партиций. |
| partition | партиция (`partition`) | — | Часть `topic`. Внутри партиции порядок сообщений сохраняется. В DDIA это `shard`, но для Kafka используем «партиция». |
| offset | `offset` | оффсет | Номер сообщения внутри партиции. |
| offset commit | `offset commit` | коммит оффсета, закоммитить оффсет | Запись позиции, до которой `consumer` прочитал партицию. |
| broker | `broker` | — | Сервер Kafka, который хранит партиции и отдаёт их клиентам. Слово «брокер» в обычном смысле на страницах тоже встречается. |
| controller | `controller` | — | `broker` с особой ролью в `KRaft`: он управляет метаданными кластера. |
| producer | `producer` | продюсер | Клиент, который пишет сообщения в `topic`. |
| consumer | `consumer` | консьюмер | Клиент, который читает сообщения из `topic`. |
| consumer group | `consumer group` | консьюмер-группа, группа консьюмеров | Набор `consumer`, которые делят партиции `topic` между собой. |
| consumer lag | `consumer lag` | лаг консьюмера | Разница между последним `offset` в партиции и `offset` группы. |
| rebalance | `rebalance` | ребалансировка, ребаланс | Перераспределение партиций между `consumer` в группе. |
| leader / follower | `leader` / `follower` | слейв | Реплика партиции, которая принимает запись, и реплики, которые её копируют. |
| replication factor | `replication factor` | фактор репликации, коэффициент репликации | Сколько копий партиции хранит кластер. |
| ISR | `ISR` (`in-sync replicas`) | синхронные реплики | Реплики, которые не отстают от `leader`. |
| acks | `acks` | — | Настройка `producer`: сколько реплик должны подтвердить запись. |
| retention | `retention` | ретеншн | Как долго или сколько Kafka хранит данные `topic`. |
| log compaction | `log compaction` | сжатие лога, уплотнение лога | Режим, при котором для каждого ключа остаётся только последнее значение. |
| compacted topic | `compacted topic` | уплотнённый топик | `topic` с `log compaction`. Работает как таблица текущих значений. |
| compression | сжатие сообщений (`compression`) | — | Кодек для батчей (gzip, lz4, zstd). Не путать с `log compaction`. |
| tombstone | `tombstone` | надгробие, томбстоун | Сообщение с ключом и пустым значением. Удаляет ключ при `log compaction`. |
| tiered storage | `tiered storage` | многоуровневое хранилище | Старые сегменты лога уходят в дешёвое объектное хранилище. |
| rack awareness | `rack awareness` | — | Реплики партиции раскладываются по разным стойкам или зонам доступности. |
| partitioner | `partitioner` | партишенер | Код, который выбирает партицию для сообщения по ключу. |
| throughput | пропускная способность (`throughput`) | — | Сколько данных система обрабатывает за единицу времени. |
| latency | задержка (`latency`) | латентность | Время от записи сообщения до его чтения. |
| backpressure | `backpressure` | противодавление | Приём данных замедляется, когда получатель не успевает. |
| delivery semantics | гарантии доставки (`delivery semantics`) | — | `at-most-once`, `at-least-once`, `exactly-once`. |
| at-most-once | `at-most-once` | — | Сообщение приходит не больше одного раза, возможна потеря. |
| at-least-once | `at-least-once` | — | Сообщение приходит минимум один раз, возможны дубли. |
| exactly-once | `exactly-once` | ровно-один-раз | Результат такой, будто каждое сообщение обработано один раз. В Kafka: идемпотентный `producer` плюс транзакции. |
| fencing | `fencing` | фенсинг | Защита от «зомби»: старый экземпляр `producer` не может писать после замены. |
| poison pill | `poison pill` | ядовитая таблетка | Сообщение, которое `consumer` не может обработать и застревает на нём. |
| dead letter queue | `dead letter queue` | очередь мёртвых писем | `topic` для сообщений, которые не удалось обработать. |
| schema registry | `schema registry` | реестр схем | Сервис, который хранит схемы сообщений и проверяет совместимость. |
| schema evolution | `schema evolution` | эволюция схемы | Изменение схемы во времени. |
| backward compatibility | `backward compatibility` | — | Новая схема читает старые данные. Так и пишем, без «обратной совместимости». |
| forward compatibility | `forward compatibility` | — | Старая схема читает новые данные. |
| breaking change | `breaking change` | ломающее изменение | Изменение схемы, которое ломает читателей. |
| data contract | `data contract` | дата-контракт, датаконтракт | Соглашение между `producer` и `consumer` о схеме, смысле и качестве данных. |
| data product | `data product` | продукт данных | Набор данных с владельцем и гарантиями, например `topic` для других команд. |
| data mesh | `data mesh` | — | Подход, где данными владеют доменные команды. |
| event | событие (`event`) | ивент | Факт, который произошёл. В Kafka это сообщение в `topic`. |
| event-driven architecture | `EDA` | событийно-ориентированная архитектура | Сервисы общаются через события, а не через прямые вызовы. |
| event streaming | `event streaming` | — | Непрерывная запись, хранение и чтение потоков событий. |
| event sourcing | `event sourcing` | событийное хранение | Состояние хранится как журнал событий. Текущее состояние считают из него. |
| event-carried state transfer | `event-carried state transfer` | — | Событие несёт все данные, и получателю не нужно ходить за ними к источнику. |
| CQRS | `CQRS` | — | Раздельные модели для записи и чтения. |
| outbox | `outbox` (`transactional outbox`) | аутбокс | Событие пишется в таблицу той же транзакцией, что и данные, а потом уходит в Kafka. |
| dual write | `dual write` | двойная запись | Запись в базу и в Kafka двумя отдельными вызовами. Может разойтись. |
| CDC | `CDC` | — | Чтение изменений из журнала базы данных. |
| source connector / sink connector | `source connector` / `sink connector` | — | Коннектор Kafka Connect: тянет данные в Kafka или выгружает из неё. |
| SMT | `SMT` (`single message transform`) | — | Лёгкое преобразование одного сообщения внутри Kafka Connect. |
| changelog topic | `changelog topic` | — | `topic`, в который Kafka Streams пишет изменения локального состояния. |
| stateful / stateless | `stateful` / `stateless` операции | стейтфул, стейтлесс | Операция с состоянием (агрегация, join) и без состояния (фильтр). |
| windowing | `windowing` | оконная агрегация | Группировка событий по окнам времени. |
| stream processing | потоковая обработка (`stream processing`) | стрим-процессинг | Обработка событий по мере их прихода. |
| multi-tenancy | `multi-tenancy` | мультитенантность | Один кластер обслуживает много команд с изоляцией и квотами. |
| disaster recovery | `disaster recovery` (`DR`) | — | План и инструменты восстановления после потери площадки. |
| RPO / RTO | `RPO` / `RTO` | — | Допустимая потеря данных и допустимое время простоя. |
| active-active / active-passive | `active-active` / `active-passive` | — | Два режима работы двух кластеров или регионов. |
| request-response | `request-response` | запрос-ответ (как термин) | Стиль, в котором один сервис прямо вызывает другой и ждёт ответа. |
| publish-subscribe | `publish-subscribe` | паблиш-сабскрайб, издатель-подписчик | Producer публикует событие, а подписанные consumer получают его независимо. |
| eventual consistency | `eventual consistency` | согласованность в конечном счёте | Части системы какое-то время видят разное состояние, потом сходятся. |
| idempotency | идемпотентность (`idempotency`) | — | Повторная обработка сообщения не меняет результат. |
| commit log | `commit log` | журнал коммитов | Журнал, в который сообщения только дописываются. |
| replay | `replay` | реплей, повторное проигрывание | Повторное чтение сохранённых сообщений с нужного места. |
| fan-out | `fan-out` | веер | Одно событие получают много независимых consumer. |
| heartbeat | `heartbeat` | хартбит | Регулярный сигнал «я жив» от `broker` к `controller`. |
| content-based routing | `content-based routing` | маршрутизация по содержимому | Сообщение попадает в нужный `topic` в зависимости от его содержимого. |
| managed service | управляемый сервис (`managed service`) | — | Kafka в облаке: провайдер сам обслуживает кластер. |
| on-premises | `on-premises` | on-prem, у себя в дата-центре | Кластер работает на своих серверах компании. |
| segment | сегмент (`segment`) | — | Файл на диске `broker`, в котором лежит часть партиции. Один сегмент на партицию активный: в него пишут. |
| active segment | активный сегмент | — | Сегмент, в который идёт запись. Закрывается по размеру или возрасту. |
| header | заголовок (`header`) | — | Пара «ключ-значение» в сообщении с системной информацией: версия, `trace-id`, подпись. |
| key / value | ключ / значение | — | Ключ выбирает партицию. Значение — полезная нагрузка сообщения. |
| AsyncAPI | AsyncAPI | — | Спецификация в YAML или JSON для описания событийных взаимодействий. `channel` в Kafka — это `topic`. |
| CreateTime / LogAppendTime | `CreateTime` / `LogAppendTime` | — | Откуда берётся timestamp сообщения: от `producer` или от `broker`. |
| min.insync.replicas | `min.insync.replicas` | — | Сколько реплик (включая `leader`) должны быть в `ISR`, чтобы запись удалась. |
| serializer / deserializer | `serializer` / `deserializer` | сериализатор | Компонент, который превращает ключ и значение в байты и обратно. |
| batch | `batch` | пакет сообщений | Группа сообщений одной партиции, которую `producer` шлёт одним запросом. |
| listener | `listener` | слушатель | Адрес и порт `broker` для одного типа подключений. |
| quota | квота (`quota`) | — | Ограничение ресурсов клиента на `broker`. |
| throttling | `throttling` | троттлинг | `broker` задерживает ответы клиенту, который превысил квоту. |
| idempotence | идемпотентность (`idempotence`) | — | Повтор отправки не создаёт дубль. |
| sticky partitioning | `sticky partitioning` | липкое партиционирование | Сообщения без ключа целый `batch` идут в одну партицию, потом партиция меняется. |
| round-robin | `round-robin` | — | Партиции выбираются по кругу, ключ не учитывается. |
| client.id | `client.id` | — | Имя клиентского приложения в запросах к `broker`. |
| group coordinator | `group coordinator` | координатор группы | `broker`, который управляет участниками одной `consumer group`. |
| group leader | `group leader` | лидер группы | `consumer` группы, который считает назначение партиций. Не путать с `leader` партиции. |
| session timeout | `session.timeout.ms` | — | Сколько координатор ждёт `heartbeat`, прежде чем исключить `consumer`. |
| eager rebalance | `eager rebalance` | — | `rebalance` с полной остановкой: все партиции отзывают и раздают заново. |
| cooperative rebalance | `cooperative rebalance` | — | `rebalance` по частям: двигаются только нужные партиции. |
| static group membership | `static group membership` | статическое членство | `consumer` с `group.instance.id` возвращается без `rebalance`. |
| assignor | `assignor` (`RangeAssignor`, `RoundRobinAssignor`, `StickyAssignor`) | — | Стратегия, которая раздаёт партиции по `consumer`. |
| optimistic locking | `optimistic locking` | оптимистичная блокировка | Запись проходит, только если версия записи не изменилась с момента чтения. |
| idempotent consumer | идемпотентный `consumer` | — | Повторная обработка того же сообщения не меняет результат. |
| REST Proxy | `Confluent REST Proxy` | — | Шлюз: HTTP-запросы клиентов превращает в протокол Kafka. |
| point-to-point | `point-to-point` | точка-точка | Каждое сообщение получает ровно один `consumer`, потом оно уходит из очереди. |
| snapshot-based replication | репликация снимками (`snapshot-based replication`) | — | Копирование текущего состояния источника, без журнала изменений. |
| referenced message | ссылочное сообщение (`referenced message`) | — | В Kafka идёт ссылка, сам большой файл лежит во внешнем хранилище. |
| global ordering | глобальный порядок (`global ordering`) | — | Единый порядок всех сообщений `topic`. Kafka гарантирует порядок только внутри партиции. |
| exchange | `exchange` | — | Компонент RabbitMQ: принимает сообщения и по правилам раскладывает их по очередям. |
| stateless broker | `stateless broker` | — | `broker` Pulsar без собственных данных: хранение вынесено в BookKeeper. |
| smart endpoints / dumb pipes | `smart endpoints, dumb pipes` | — | Логика на клиентах, а `broker` только хранит и передаёт. Так устроена Kafka. |
| Kafka Connect | Kafka Connect | — | Инструмент интеграции: коннекторы переносят данные в Kafka и из неё без своего кода. |
| fact event / delta event | `fact event` / `delta event` | событие-факт, событие-дельта | Событие с полным состоянием сущности и событие только с изменёнными полями. Fact event ещё зовут `state event`. |
| composite / atomic / aggregate event | `composite event` / `atomic event` / `aggregate event` | составное событие, атомарное событие | Одно событие на группу связанных изменений, на одно изменение, и итоговое событие из нескольких. |
| subject | `subject` | субъект | Имя, под которым `schema registry` хранит версии схемы. Правила совместимости заданы на уровне `subject`. |
| subject name strategy | `TopicNameStrategy`, `RecordNameStrategy`, `TopicRecordNameStrategy` | — | Правило, по которому имя `subject` строится из `topic` и имени записи. |
| polyglot topic | `polyglot topic` | — | `topic` с несколькими типами событий. |
| magic byte | `magic byte` | — | Первый байт сообщения. 0 значит, что дальше идёт `schema ID`. |
| schema ID | `schema ID` | — | Номер версии схемы в реестре. Лежит в сообщении вместо самой схемы. |
| transitive compatibility | `transitive` режимы (`BACKWARD_TRANSITIVE`) | транзитивная совместимость | Проверка новой схемы против всех прошлых версий, а не только предыдущей. |
| strangler fig | `strangler fig` | душитель | Постепенная замена старой версии новой. |
| let it crash | `let it crash` | — | Подход: приложение падает на сообщении, которое не может обработать. |
| smart endpoints, dumb pipes | `smart endpoints, dumb pipes` | — | Вся логика на сервисах, канал только передаёт сообщения. |
| ESB | `ESB` (`enterprise service bus`) | — | Шина, которая передаёт сообщения и выполняет интеграционную логику. Считается антипаттерном. |
| service mesh | `service mesh` | — | Слой инфраструктуры, где сквозная логика вынесена в `sidecar`. |
| sidecar | `sidecar` | — | Контейнер-прокси рядом с контейнером бизнес-логики. |
| control plane | `control plane` | — | Компонент, который настраивает все `sidecar`. |
| correlation ID | `correlation ID` | — | Заголовок, по которому ответ связывают с запросом. |
| snapshot | `snapshot` | снапшот | Сохранённое состояние и позиция в Kafka `<topic, partition, offset>` (`event sourcing`, KRaft). В общем смысле (копия данных, бэкап, репликация снимками) пишем «снимок». |
| converter | `converter` | конвертер | Превращает `ConnectRecord` в байты Kafka и обратно. |
| ConnectRecord | `ConnectRecord` | — | Внутренняя модель данных Kafka Connect. |
| task / worker | `task` / `worker` | воркер | `task` — единица работы коннектора, `worker` — процесс Connect, где они идут. |
| idempotent producer | идемпотентный `producer` | — | Каждое сообщение пишется в партицию один раз даже при повторах. |
| isolation level | `isolation.level` | — | Настройка `consumer`: видеть ли незафиксированные транзакционные сообщения. |
| 2PC | `2PC` (двухфазная фиксация) | — | Протокол распределённой транзакции. Kafka его не поддерживает. |
| ACID | `ACID` | — | Атомарность, согласованность, изолированность, долговечность. |
| message relay | `message relay` | — | Процесс, который отправляет события из таблицы `outbox` в Kafka. |
| ETL / ELT | `ETL` / `ELT` | — | Извлечь, преобразовать, загрузить / извлечь, загрузить, преобразовать в целевой системе. |
| Kafka Streams | Kafka Streams | — | Java-библиотека потоковой обработки. Работает внутри приложения, отдельный кластер не нужен. |
| DSL | `DSL` | — | Высокоуровневые методы Kafka Streams: `filter`, `map`, `aggregate`, `join`. |
| KStream | `KStream` | — | Поток событий: каждая запись — отдельное событие. |
| KTable | `KTable` | — | Таблица: для каждого ключа хранится последнее значение. |
| GlobalKTable | `GlobalKTable` | — | Таблица, целиком копируемая в каждый `task`. Только чтение. |
| state store | `state store` | — | «Хранилище состояния» можно только как пояснение или в общем смысле. Локальное хранилище ключ-значение для `stateful` операций. По умолчанию RocksDB. |
| topology | `topology` | топология | Граф обработки: source-узлы, processing-узлы, sink-узлы. |
| Processor API | `Processor API` | — | Низкоуровневый API Kafka Streams для своей логики в узлах графа. |
| task | `task` | — | Слово «задача» в общем смысле можно. Единица распределения в Kafka Streams: партиции входа, `state store` и копия `topology`. |
| tumbling window | `tumbling window` | — | Окно фиксированного размера без пересечений. |
| hopping window | `hopping window` | — | Окно фиксированного размера с шагом, окна пересекаются. |
| session window | `session window` | — | Окно по активности: закрывается после паузы. |
| sliding window | `sliding window` | — | Окно join по разнице меток времени двух событий. |
| grace period | `grace period` | — | Сколько окно ждёт опоздавшие события после своего конца. |
| copartitioning | `copartitioning` | — | Условие join: у `topic` поровну партиций и одно правило ключа. |
| repartition topic | `repartition topic` | — | Служебный `topic`, который Kafka Streams создаёт после смены ключа. |
| selectKey | `selectKey` | — | Операция смены ключа события. |
| interactive queries | `interactive queries` | — | Запросы к `state store` приложения напрямую, без `topic`. |
| ksqlDB | ksqlDB | — | Движок потоковых SQL-запросов от Confluent на базе Kafka Streams. |
| push query / pull query | `push query` / `pull query` | — | Непрерывный запрос, который шлёт обновления, и разовый запрос к текущему состоянию. |
| Apache Flink | Apache Flink | — | Кластерный фреймворк потоковой и пакетной обработки. |
| event time | `event time` | — | Время события, записанное в нём самом, а не время записи в Kafka. |
| standby task | `standby task` | — | Копия `task` на другом `instance`, которая заранее держит готовое состояние. |
| control plane / data plane | `control plane` / `data plane` | плоскость управления, плоскость данных | Control plane управляет метаданными кластера. Data plane передаёт сами сообщения. |
| KRaft | KRaft | — | Реализация Raft в Kafka для метаданных. Заменяет ZooKeeper. |
| quorum | кворум (`quorum`) | — | Большинство голосующих контроллеров. Только оно может принять решение. |
| metadata log | `metadata log` | лог метаданных | Файл `__cluster_metadata` на контроллерах. Не обычный `topic`. |
| active controller | `active controller` | — | В режиме ZooKeeper: `broker`, который выполняет роль контроллера. В KRaft так же называют `leader` контроллер. |
| 2N+1 | правило `2N+1` | — | Чтобы пережить отказ N узлов, нужно 2N+1 голосующих. |
| vendor lock-in | `vendor lock-in` | привязка к вендору | Переход к другому провайдеру дорог или невозможен. |
| data gravity | `data gravity` | гравитация данных | Чем больше данных и сервисов в одном месте, тем труднее оттуда уйти. |
| hybrid deployment | гибридное развёртывание (`hybrid`) | — | Часть систем локально, часть в облаке. |
| authentication / authorization | аутентификация / авторизация | — | Проверка, кто пришёл, и проверка, что ему можно. |
| principal | `principal` | — | Проверенная идентичность клиента или `broker`. |
| ACL | `ACL` | — | Правило доступа: кто, что и над каким ресурсом может делать. |
| TLS / mTLS | `TLS` / `mTLS` | SSL (кроме имён настроек) | Шифрование канала. При `mTLS` сертификат есть и у клиента. |
| SASL | `SASL` | — | Слой аутентификации с механизмами `PLAIN`, `SCRAM`, `GSSAPI`, `OAUTHBEARER`. |
| keystore / truststore | `keystore` / `truststore` | — | Хранилище своих ключей и сертификатов и хранилище доверенных сертификатов. |
| E2EE | `E2EE` (`end-to-end encryption`) | — | `producer` шифрует данные, `consumer` расшифровывает. `broker` видит только шифротекст. |
| KMS | `KMS` | — | Сервис управления ключами шифрования. |
| event catalogue | каталог событий (`event catalogue`) | — | Таблица: событие, `producer`, `consumer`, смысл, владелец, данные. |
| event storming | `event storming` | — | Совместное моделирование процессов событиями на наклейках. |
| GitOps | `GitOps` | гитопс | Желаемое состояние кластера в Git, pipeline приводит кластер к нему. |
| drift | дрейф (`drift`) | — | Расхождение Git и реального кластера. |
| Admin API | `Admin API` | — | Программное управление `topic`, ACL и настройками кластера. |
| IaC | `IaC` | — | Infrastructure as code: Ansible, Puppet, Terraform. |
| Kubernetes operator | оператор Kubernetes (Strimzi, CFK) | — | Контроллер, который превращает CRD в ресурсы Kafka. |
| mock | `mock` | мок, моки | Заглушка клиента Kafka в unit-тесте. |
| Testcontainers | Testcontainers | — | Настоящая Kafka в Docker на время теста. |
| EmbeddedKafka | `EmbeddedKafka` | — | `broker` в памяти для тестов Spring. |
| percentile | перцентиль (P95, P99) | процентиль | Значение, в которое укладывается 95% или 99% сообщений. |
| rolling upgrade | `rolling upgrade` | поэтапное обновление | Обновление узлов по одному, без остановки кластера. |
| partition reassignment | переназначение партиций (`partition reassignment`) | — | Перенос партиций и реплик между `broker` инструментом `kafka-reassign-partitions.sh`. |
| Cruise Control | Cruise Control | — | Открытый инструмент LinkedIn для автоматической балансировки кластера Kafka. |
| under-replicated partition | `under-replicated partition` | недореплицированная партиция | Партиция, у которой в `ISR` меньше реплик, чем задано. |
| offline partition | `offline partition` | — | Партиция без `leader`: писать и читать нельзя. |
| metrics / alert | метрики (`metrics`) / алерт | — | Технические показатели системы и уведомление при выходе за порог. |
| JMX | `JMX` | — | Стандартный способ Java-программ отдавать метрики. |
| JMX exporter | `JMX exporter` | — | Java-агент, который переводит метрики JMX в формат Prometheus. |
| GC pause | пауза `GC` (`garbage collection`) | — | Остановка JVM на сборку мусора. Долгая пауза ломает ответы `broker`. |
| stretched cluster | `stretched cluster` | растянутый кластер | Один кластер, `broker` которого стоят на разных площадках. |
| durability / availability | надёжность данных (`durability`) / доступность (`availability`) | — | Компромисс настройки: не терять данные или не останавливаться. |
| unclean leader election | `unclean leader election` | — | Выбор `leader` из отстающей реплики: быстрее, но данные могут потеряться. |
| WebAssembly | WebAssembly (`WASM`) | — | Компактный бинарный формат: код на C, C++ или Rust запускается в браузере почти с нативной скоростью. |
| serverless | `serverless` | бессерверный | Модель, где платформа сама масштабирует ресурсы, а оплата идёт по факту использования. |
| FaaS | `FaaS` (`function-as-a-service`) | — | Маленькая функция запускается по событию и сразу завершается. Пример: AWS Lambda. |
| cold start | `cold start` | холодный старт | Задержка запуска функции, которую давно не вызывали. |
| edge | `edge` | — | Небольшой кластер рядом с источником событий: на заводе, в машине, в магазине. |
| Cluster Linking | `Cluster Linking` | — | Репликация между кластерами на уровне `broker` в Confluent Platform, без отдельных `consumer` и `producer`. |
| diskless topic | `diskless topic` | бездисковый топик | `topic`, данные которого лежат только в объектном хранилище, без локального диска `broker` (KIP-1150). |
| batch coordinator | `batch coordinator` | — | Компонент diskless Kafka: помнит, где лежит каждый `batch`, и выдаёт `offset`. |
| object storage | объектное хранилище (`object storage`) | — | Дешёвое хранилище файлов вроде Amazon S3 или Google Cloud Storage. |
| incremental learning | инкрементальное обучение (`incremental learning`) | — | Модель обновляет параметры по мере прихода данных, мелкими батчами. Ещё называют online learning. |
| concept drift | `concept drift` | дрейф концепции | Данные меняются, и старые закономерности перестают работать. |
| feature store | `feature store` | — | Хранилище готовых признаков для модели. В Kafka его роль играет `compacted topic`. |
| AI agent | `AI-агент` | — | Программа, которая наблюдает за событиями, держит контекст и сама принимает решения. |
| model server | `model server` | — | Сервис, который хранит модель и отвечает на запросы предсказаний. |
