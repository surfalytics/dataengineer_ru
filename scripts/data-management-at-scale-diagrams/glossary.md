# Глоссарий книги Data Management at Scale, 2nd Edition (Piethein Strengholt)

Одна форма на термин. Формы взяты из глоссариев Data Contracts, Fundamentals of Data Engineering и Data Quality Fundamentals. Названия продуктов (Kafka, Azure Event Hubs, GraphQL) пишем как в оригинале.

| English | Как пишем | Не писать | Пояснение |
|---|---|---|---|
| data mesh | `data mesh` | — | Подход, где данными владеют доменные команды. Автор считает, что большинству компаний нужна не чистая `data mesh`, а гибрид. |
| data fabric | `data fabric` | — | Слой метаданных и автоматизации, который связывает данные из разных систем. Глава 9. |
| data-driven | `data-driven` | управляемый данными, дата-драйвен | Компания, которая принимает решения на основе данных. |
| data product | `data product` | продукт данных | Логический набор данных, которым владеет домен и который отдаёт другим доменам. Не одна таблица, а набор из нескольких физических хранилищ. |
| data domain | домен | доменная область | Область бизнеса, которой владеет команда. Здесь не доменное имя. Данные домена и их владелец. |
| domain-driven design | `domain-driven design` (`DDD`) | доменно-ориентированный дизайн | Подход из разработки ПО: делить систему по областям бизнеса. |
| bounded context | `bounded context` | ограниченный контекст | Граница, внутри которой термины имеют один смысл. |
| ubiquitous language | `ubiquitous language` | вездесущий язык, единый язык | Общий язык бизнеса и команды внутри `bounded context`. Данные `data product` называем в его терминах. |
| business capability | `business capability` | бизнес-возможность, бизнес-способность | Что компания умеет делать (например, «обработка заказов»). Из них собирают домены. |
| golden source | `golden source` | золотой источник | Приложение, которое считается главным и достоверным источником для набора данных. |
| source-aligned domain | `source-aligned domain` | — | Домен, который отдаёт данные системы-источника в исходном виде. |
| consumer-aligned domain | `consumer-aligned domain` | — | Домен, который готовит данные под нужды потребителей. |
| data provider | `data provider` | поставщик данных, провайдер данных | Домен, который отдаёт `data product`. Вторая сторона: `data consumer`. |
| data consumer | `consumer` | консьюмер, потребитель данных | Домен или система, которая использует `data product`. |
| landing zone | `landing zone` | посадочная зона | Окружение с типовыми правилами, сетью и безопасностью, где домены работают с данными. Название из облачных архитектур. |
| read-optimized | `read-optimized` | оптимизированный для чтения | Модель данных, удобная для потребителей: уже интегрированная, без сырых данных источника. |
| domain data store | `domain data store` (`DDS`) | — | Хранилище домена-потребителя для своих отчётов и моделей. Не путать с `data product`. Глава 11. |
| historization | историзация | — | Хранение прошлых версий данных вместе с датами действия. |
| data pipeline | `pipeline` | пайплайн | Цепочка шагов, которая перемещает и преобразует данные. |
| data contract | `data contract` | дата-контракт | Соглашение между `data provider` и `consumer` о схеме и условиях использования. Глава 8. |
| API contract | `API contract` | контракт API | Описание интерфейса: методы, формат, версии. |
| ESB | `ESB` (`enterprise service bus`) | — | Шина, через которую приложения обмениваются сообщениями. Автор предупреждает не делать из неё хранилище логики. |
| API gateway | `API gateway` | шлюз API | Единая точка входа для запросов к сервисам. |
| service choreography | `choreography` | хореография | Сервисы реагируют на события друг друга без главного. |
| event-driven architecture | архитектура на событиях (`event-driven`) | событийно-ориентированная | Системы обмениваются событиями, а не вызовами. Глава 6. |
| event | событие (`event`) | ивент | Запись о том, что что-то случилось в системе. |
| event broker | `event broker` | брокер событий | Посредник, который принимает события от `producer` и доставляет `consumer`. |
| event store | `event store` | хранилище событий | Хранилище событий для повторного чтения. Может быть `data product store`. |
| exactly-once | `exactly-once` | — | Гарантия: событие обработано одно и только один раз. |
| change data capture | `CDC` (`change data capture`) | захват изменений | Получение изменений из БД в виде событий. |
| data steward | `data steward` | — | Роль, которая следит за качеством и смыслом данных. |
| data owner | владелец данных (`data owner`) | — | Человек, который отвечает за набор данных. |
| trust boundary | `trust boundary` | граница доверия | Граница, за которой данные требуют новых проверок доступа. |
| knowledge graph | `knowledge graph` | граф знаний | Граф связей между объектами метаданных. Глава 9. |
| metalake | `metalake` | — | Авторское название: общий слой, где метаданные из разных систем собраны в одно место. |
| business metadata | бизнес-метаданные | — | Смысл данных для бизнеса: термины, владельцы. |
| data lineage | `lineage` | линидж | Путь данных от источника к потребителю. |
| master data | мастер-данные (`master data`) | мастерные данные | Данные об ключевых объектах: клиенты, товары. |
| master data management | `MDM` (`master data management`) | — | Управление мастер-данными. Глава 10. |
| reference data | справочные данные (`reference data`) | референсные данные | Списки допустимых значений: страны, коды, статусы. |
| golden record | `golden record` | золотая запись | Одна выверенная запись об объекте, собранная из нескольких источников. |
| surrogate key | `surrogate key` | суррогатный ключ | Искусственный ключ, не связанный с бизнесом. Противопоставлен `application key`. |
| integration hub | `integration hub` | хаб интеграции | Домен, который собирает данные из других доменов и публикует их заново. |
| data curation | `data curation` | курирование данных | Подготовка и выверка данных для общего использования. |
| semantic layer | `semantic layer` | семантический слой | Слой между данными и BI: общие метрики и термины. |
| self-service | `self-service` | самообслуживание | Пользователи сами находят и берут данные без помощи команды данных. |
| data marketplace | `data marketplace` | маркетплейс данных | Каталог `data product`, где потребитель находит и запрашивает данные. |
| blueprint | `blueprint` | — | Типовая схема решения, которую автор даёт в книге. |
| point-to-point | `point-to-point` | точка-точка | Прямые связи между приложениями. Ведёт к хаосу при росте числа систем. |
| data warehouse | `data warehouse` (`EDW` для корпоративного) | склад данных | Централизованное хранилище очищенных данных для отчётов. |
| data lake | `data lake` | — | Централизованное хранилище сырых данных, схема задаётся при чтении. В тексте допустимо «озеро» как короткая форма. |
| data strategy | `data strategy` | стратегия данных (как термин) | План культуры, организации, архитектуры и правил перехода к `data-driven`. |
| data governance | `data governance` | — | Власть и контроль над управлением данными. Глава 8. |
| DAMA-DMBOK | DAMA-DMBOK | — | Свод знаний ассоциации DAMA, 11 областей data management. |
| single version of the truth | `single version of the truth` | — | Попытка задать один смысл данных на всю компанию. |
| data proliferation | `data proliferation` | — | Рассеивание копий данных по многим местам. |
| data intensiveness | `data intensiveness` | — | Рост доли чтения по сравнению с записью. |
| big ball of mud | `big ball of mud` | — | Монолит с запутанными зависимостями. |
| DevOps / DataOps | `DevOps`, `DataOps` | — | Культура объединения разработки и эксплуатации; то же для данных. |
| vendor lock-in | `vendor lock-in` | — | Зависимость от одного поставщика. |
| feature store | `feature store` | — | Хранилище признаков для ML. |
| schema-on-read | `schema-on-read` | — | Схема задаётся при чтении, а не при записи. |
| microservice, microservices | микросервис (`microservice`) | — | Маленький независимый сервис со своими данными и процессом; вместо монолита. |
| service mesh | `service mesh` | сервисная сетка | Слой, который берёт на себя связь между сервисами: мониторинг, политики, прокси. |
| value stream | поток создания ценности (`value stream`) | — | Набор шагов, которые дают ценность клиенту. |
| business capability map | `capability map` | карта возможностей | Иерархия `business capability` уровней 1, 2, 3. |
| capability instance | экземпляр `capability` | — | Реализация одной `business capability` в конкретном контексте (например, в регионе). |
| subdomain | поддомен | — | Часть домена в DDD. Бывает core, generic, supporting. |
| common driveway | `common driveway` | общая подъездная дорога | Авторская метафора: единый стандартный выход данных из домена. |
| aggregate domain | `aggregate domain` | — | Домен, который собирает данные других доменов и отдаёт общий `data product`. |
| constructor domain | `constructor domain` | — | Домен-потребитель, который создаёт новые данные и становится `data provider`. |
| domain aggregate | `domain aggregate` | — | Набор объектов домена, который работает как один объект. Не путать с агрегацией данных. |
| data silo | `data silo` | силос данных | Изолированное хранилище, через которое раздают данные. |
| data sprawl | `data sprawl` | — | Разрастание данных без контроля. |
| system of record | `system of record` (`SOR`) | — | То же, что `golden source`. |
| syntactic transformation | синтаксическое преобразование | — | Фильтр, union, смена регистра, переименование поля. Факты не меняются. |
| domain topology | топология доменов | — | Способ группировать домены и связывать их между собой. |
| fully federated topology | полностью федеративная топология | — | Домены сами распространяют data products напрямую, центра нет. Пример: чистая `data mesh`. |
| governed topology | управляемая топология | — | Домены владеют данными, но data products идут через центральный слой. |
| hub-and-spoke | `hub-and-spoke` | — | Схема, где всё идёт через центральный узел. |
| peer-to-peer | `peer-to-peer` | точка-точка | Прямые связи между доменами без центра. |
| fine-grained / coarse-grained | мелкие домены / крупные домены | мелкозернистый, крупнозернистый | Размер домена: один процесс или десятки приложений. |
| value chain | цепочка создания ценности | — | Небольшая группа доменов, которые вместе дают одну ценность. |
| data management landing zone | `data management landing zone` | — | Зона с общими сервисами управления данными. Не зависит от доменов. |
| data landing zone | `data landing zone` | — | Зона, где домены работают с данными: приём, хранение, обработка, выдача. |
| cloud adoption framework | `cloud adoption framework` | — | Набор правил и blueprints облачного провайдера для построения landing zones. |
| data virtualization | `data virtualization` | виртуализация данных | Доступ к данным без копирования. |
| data catalog | `data catalog` | каталог данных | Реестр данных и метаданных. |
| data lakehouse | `data lakehouse` | — | Архитектура: гибкость data lake плюс управление и ACID хранилища. |
| architectural quantum | `architectural quantum` | — | Минимальная единица, которую разворачивают отдельно. Здесь: один data product с кодом и инфраструктурой. |
| computational governance | вычисляемое управление (`computational governance`) | — | Правила управления, которые платформа проверяет автоматически. |
| data as a product | «данные как продукт» (`data as a product`) | — | Образ мышления: владельцы данных отвечают за них как за продукт. |
| CQRS | `CQRS` (`Command Query Responsibility Segregation`) | — | Паттерн: записи и чтения идут в две разные модели данных. |
| command model | `command model` | — | Модель для записей (транзакций) в `CQRS`. |
| query model | `query model` | — | Модель для чтения в `CQRS`. |
| materialized view | `materialized view` | материализованное представление | Физическая копия подмножества данных внутри базы. |
| read replica | реплика для чтения | — | Копия данных, из которой только читают. |
| resource-oriented design | ресурсно-ориентированный дизайн (`resource-oriented design`) | — | Данные группируются по предметным областям в коллекции однотипных записей. |
| Data Vault | Data Vault | — | Метод моделирования хранилища: hub, link, satellite. |
| immutable | неизменяемые (`immutable`) | иммутабельные | Данные `data product` только читают, правят их в `golden source`. |
| input port | `input port` | входной порт | Способ, которым данные попадают в архитектуру `data product`. |
| output port | `output port` | выходной порт | Стандартный интерфейс, через который `consumer` читают данные. |
| data product architecture | архитектура `data product` | — | Набор компонентов домена для захвата, обработки и выдачи данных. |
| medallion layers | слои Bronze, Silver, Gold | — | Сырой, очищенный и готовый к потреблению слои озера данных. |
| point-in-time | `point-in-time` (полные снимки) | — | Хранение полной копии данных за каждую загрузку. |
| append-only | `append-only` | — | Только добавление новых и изменённых записей. |
| slowly changing dimension | `SCD` (`slowly changing dimension`) | — | Таблица с датами начала и конца действия значений. |
| snapshot | снимок (`snapshot`) | — | Полная копия набора данных на дату. |
| redelivery | повторная поставка | редоставка | Источник присылает данные заново, партиция перезаписывается. |
| data reconciliation | сверка данных (`reconciliation`) | — | Проверка, что при переносе дошли все данные. |
| schema drift | `schema drift` | дрейф схемы | Незаметное изменение схемы источника. |
| metamodel | метамодель (`metamodel`) | — | Схема того, как связаны домены, `data product`, владельцы и термины. |
| playbook | `playbook` | плейбук | Документ с целями, процессами, ролями и чек-листами команды. |
| de-identification | деидентификация (`de-identification`) | — | Токенизация, хеширование, маскирование чувствительных данных. |
| platform team | платформенная команда | — | Центральная команда, которая даёт доменам общие сервисы. |
| data element | элемент данных (`data element`) | — | Атомарная единица информации, связывает логический и физический уровни. |
| dogfooding | `dogfooding` | — | Домен сам пользуется своими `data product`. |
| service-oriented architecture | `SOA` | сервисно-ориентированная архитектура (без `SOA`) | Приложения общаются через сервисы и API, сложность прячется внутри. |
| REST | `REST` | — | Стиль веб-API: ресурсы и методы HTTP. |
| resource-oriented architecture | `ROA` | — | Правила REST: данные как коллекции ресурсов, названия существительные. |
| service provider | `service provider` | — | Приложение, которое отдаёт сервис. Пара: `consumer`. |
| service orchestration | `orchestration` | оркестрация (кроме общего слова «оркестрация» в пояснении) | Центральная координация вызовов сервисов. |
| business process management | `BPM` | — | ПО для долгих процессов. Хранит статусы, не данные. |
| canonical data model | `canonical data model` | — | Единая модель для всех сервисов. |
| composite API | `composite API` | составной API | API, который за один вызов делает цепочку запросов. |
| GraphQL | `GraphQL` | — | Слой над API: выбор нужных полей. |
| backend for frontend | `BFF` (`backend for frontend`) | — | Слой логики под конкретный клиент. |
| function as a service | `FaaS` | — | Облачные функции по требованию. `serverless` — то же без серверов для пользователя. |
| service registry | `service registry` | — | Реестр API и сервисов с владельцами и версиями. |
| developer portal | `developer portal` | — | Портал с документацией и списком API. |
| pub/sub | `pub/sub` | — | Публикация и подписка: асинхронная модель. |
| notification | уведомление (`notification`) | нотификация | Событие только со ссылкой на изменение. Состояние consumer берёт сам. |
| event-carried state transfer | `event-carried state transfer` | — | Событие несёт полное состояние объекта. |
| producer | `producer` | продюсер, издатель | Система, которая публикует события. |
| message queue | `message queue` | очередь сообщений | Очередь, где сообщение ждёт обработки и удаляется после подтверждения. |
| event stream | поток событий | — | Группа связанных событий: topic в Kafka, event hub в Azure, stream в Kinesis. |
| event sourcing / command sourcing | `event sourcing`, `command sourcing` | — | Хранить события или команды, чтобы воспроизвести состояние. |
| SEP / ESP / CEP | `SEP`, `ESP`, `CEP` | — | Простая, потоковая и сложная обработка событий. |
| change feed | `change feed` | — | Функция БД: каждое новое изменение запускает функцию. |
| dead letter queue | `dead letter queue` | очередь недоставленных | Очередь для сообщений, которые не удалось доставить. |
| backpressure | `backpressure` | обратное давление | Данные приходят быстрее, чем система успевает обработать. |
| schema registry | `schema registry` | реестр схем | Реестр схем и владельцев потоков событий. |
| eventual consistency | `eventual consistency` | согласованность в конечном счёте | Данные согласуются не сразу, а позже. |
| strong consistency | сильная согласованность (`strong consistency`) | — | События обработаны по порядку, все копии обновлены. |
| at-least-once / at-most-once | `at-least-once`, `at-most-once` | — | Доставка не меньше одного раза / не больше одного раза. |
| internal stream / business stream | внутренний поток / `business stream` | — | Поток внутри приложения / поток между доменами. |
| retention | срок хранения (`retention`) | ретеншн | Сколько платформа держит события. |
| batch processing | `batch` | пакетная обработка | Загрузка больших объёмов данных, накопленных за период. Дешевле и проще, хороша для сверки и аудита. |
| eventually consistent | `eventually consistent` | в конечном счёте согласованный | Копия данных догоняет источник с задержкой. |
| circuit breaker | `circuit breaker` | автоматический выключатель | Паттерн: останавливает повторяющийся сбой, чтобы он не пошёл каскадом. |
| queue-based load leveling | `queue-based load leveling` | — | Очередь перед API gateway как буфер от перегрузки. |
| business glossary | `business glossary` | бизнес-глоссарий | Список бизнес-терминов с определениями. Основа концептуальной модели. |
| taxonomy | таксономия (`taxonomy`) | — | Единые определения терминов вроде `entity` и `attribute`. |
| Architecture Review Board | `ARB` | — | Совет, который проверяет архитектурные решения. |
| Team Topologies | `Team Topologies` | — | Подход Скелтона и Паиса к организации команд. |
| stream-aligned team | `stream-aligned team` | — | Команда, выровненная по потоку бизнес-работы. Доменная команда. |
| enabling team | `enabling team` | — | Команда экспертов, которая помогает другим преодолеть препятствия. |
| complicated subsystem team | `complicated subsystem team` | — | Команда для сложных подсистем, где нужна глубокая экспертиза. |
| inner sourcing | `inner sourcing` | — | Команды одалживают друг другу людей, как в open source. |
| PI planning | `PI planning` | — | Общая встреча всех команд для планирования серии спринтов. |
| domain team | доменная команда | — | Команда, которая владеет доменом: владелец, разработчики, data engineers. |
| data platform team | команда платформы данных | — | Центральная команда, которая даёт доменам сервисы данных. |
| infrastructure team | команда инфраструктуры | — | Центральная команда, которая управляет инфраструктурой и облачными сервисами. |
| chief data officer | директор по данным (`chief data officer`, CDO) | — | Руководитель стратегии и практик управления данными. |
| application owner | владелец приложения | — | Отвечает за приложение, его интерфейсы и доступ. Также `data custodian`. |
| data creator | создатель данных | — | Внутренняя или внешняя сторона, которая создаёт данные по согласию владельцев. |
| business user | бизнес-пользователь | — | Заказчик со стороны бизнеса, формулирует требования. |
| data user | пользователь данных | — | Сотрудник, которому нужны данные для конкретной цели. |
| governance body | орган управления данными (`governance body`) | — | Группа, которая следит, что рамка работает. |
| RACI matrix | матрица `RACI` | — | Таблица: кто за какую задачу отвечает. |
| data contract application | `DCA` (`data contract application`) | — | Приложение, где хранятся все `data contract`. Играет роль `PDP` и `PAP`. |
| usage agreement | соглашение об использовании (`usage agreement`) | — | Часть `data contract`: цели, ограничения, фильтры. |
| data observability | `data observability` | наблюдаемость данных | Способность видеть свежесть, объём, качество и `lineage` данных. |
| classification | классификация | — | Категория данных: персональные имена, номер карты. |
| label | метка (`label`) | — | Уровень защиты: `Highly Confidential`, `Public`. |
| PII | `PII` | — | Персональные данные. |
| ACL | `ACL` | — | Права привязаны к объекту. |
| RBAC | `RBAC` | — | Права привязаны к роли. |
| ABAC | `ABAC` | — | Права зависят от набора атрибутов. |
| PEP / PDP / PIP / PAP | `PEP`, `PDP`, `PIP`, `PAP` | — | Точки применения, решения, информации и администрирования политик. |
| identity provider | `identity provider` (`IDP`) | — | Внешний источник атрибутов пользователя и аутентификации. |
| single sign-on | `SSO` | — | Один вход для многих приложений. |
| row-level security | `row-level security` (`RLS`) | — | Фильтр строк по правам пользователя. |
| column-level security | `column-level security` (`CLS`) | — | Скрытие или маскирование колонок. |
| data masking | маскирование (`data masking`) | — | Замена значений, чтобы скрыть исходные. |
| sidecar | `sidecar` | — | Слой доступа рядом с `data product`, где работает `PEP`. |
| entitlement management | `entitlement management` | — | Управление пакетами доступа и согласованием. |
| technical metadata | технические метаданные | — | Структура данных на этапе проектирования: схемы, форматы. |
| operational metadata | операционные метаданные | — | Данные об обработке во время работы: время, сбои, ID заданий. |
| social metadata | социальные метаданные | — | Как данные используют люди: клики, рейтинги, комментарии. |
| conceptual / logical / physical data model | концептуальная / логическая / физическая модель данных | — | Три уровня моделей: от бизнес-понятий до схем в базах. |
| ontology | онтология | — | Описание понятий предметной области и связей между ними. |
| data product element | `data product element` | — | Сущность метамодели: связывает термин глоссария и технический атрибут. |
| crowdsourcing | краудсорсинг | — | Сбор метаданных от всех, кто работает с данными. |
| DataOps | `DataOps` | — | Практика совместной автоматизации потоков данных между командами. |
| semantic web | семантическая сеть (`semantic web`) | — | Идея веба связанных данных (W3C). Стандарты: `RDF`, `OWL`, `SPARQL`, `SHACL`, `SKOS`. |
| scanner | сканер | — | Коннектор каталога, который сам читает источники и грузит метаданные. |
| master data store / MDM hub | `MDM hub` | мастер-хаб | Хранилище, где MDM собирает и выверяет мастер-данные. |
| consolidation style | стиль `consolidation` | — | `MDM hub` собирает данные из систем для аналитики. Источники не меняются. |
| registry style | стиль `registry` | — | Таблица перекрёстных ссылок. Самый простой стиль. |
| centralized style | стиль `centralized` | — | Хаб — единый бэкенд, выверенные данные пишутся обратно в источники. |
| coexistence style | стиль `coexistence` | — | Улучшения возвращаются в источники, данные живут в нескольких местах. Самый сложный. |
| master identifier | `master ID` | мастер-идентификатор | Единый номер мастер-записи, который связывает записи разных систем. |
| application key | `application key` | прикладной ключ | Бизнес-идентификатор из приложения. |
| deterministic GUID | детерминированный `GUID` | — | Один и тот же вход всегда даёт один и тот же `GUID`. |
| enterprise data | `enterprise data` | — | Данные с охватом всей компании. |
| domain data | `domain data` | — | Данные нескольких, но не всех доменов. |
| local data | `local data` | — | Данные одного домена или системы. |
| match and merge | сопоставление и слияние (`match and merge`) | — | Поиск дублей и сборка из них одной записи. |
| medallion | `medallion` (Bronze, Silver, Gold) | — | Слои данных в `lakehouse`. |
| MLOps | `MLOps` | — | Практика управления ML-проектом от идеи до production. Глава 11. |
| data drift | `data drift` | дрейф данных | Изменение данных, из-за которого падает качество модели. |
| center of excellence | центр компетенций (`center of excellence`, `COE`) | центр превосходства | Центральная команда, которая задаёт стандарты и обучение. |
| medallion architecture | `medallion architecture` | медальонная архитектура | Слои Bronze, Silver, Gold. |
| workspace | `workspace` | рабочее пространство | Верхний ресурс для управления аналитическими сервисами и ML. |
| copied data | copied data | — | Скопированные данные с тем же смыслом, что у источника. Глава 11. |
| integrated data | integrated data | — | Данные, объединённые и преобразованные под задачу. Глава 11. |
| lakehouse | `lakehouse` | — | Архитектура: хранилище на файлах озера данных с табличными возможностями хранилища. |
| computational data governance | `computational data governance` | — | Правила управления, которые выполняются автоматически. |
| CI/CD | `CI/CD` | — | Автоматическая сборка, проверка и выпуск изменений. |
| Infrastructure as Code | `IaC` (`Infrastructure as Code`) | — | Инфраструктура описана кодом. |
| RACI | `RACI` | — | Матрица ролей: кто делает, отвечает, консультирует, получает информацию. |
| data literacy | `data literacy` | — | Умение понимать и использовать данные. |
| metadata-driven pipeline | `metadata-driven pipeline` | — | Общий pipeline, который берёт настройки из метаданных при запуске. |
| enterprise architect | `enterprise architect` | корпоративный архитектор | Роль, которая выравнивает бизнес и IT. |
