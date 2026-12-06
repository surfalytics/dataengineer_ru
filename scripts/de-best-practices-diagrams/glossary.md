# Глоссарий: Data Engineering Best Practices (Richard J. Schiller, David Larochelle)

Единые слова для всех глав. Правила: навык `book-summary`, раздел «Glossary first».
Колонка «Как пишем»: термин в обратных кавычках = оставляем английским; обычное слово = пишем по-русски.
Формы взяты из глоссариев Fundamentals of Data Engineering, DataOps Way to Data Quality и Data Engineering Design Patterns.

| English | Как пишем | Не писать | Пояснение |
|---|---|---|---|
| software engineering best practice (SBP) | `SBP` (практика разработки) | — | Авторские 15 практик, пронумерованы: SBP 1 ... SBP 15. Писать «`SBP 5`» |
| shift left testing (SLT) | `shift-left testing` (`SLT`) | шифт-лефт тестирование | Тесты и проверки качества переносят на ранние этапы |
| non-functional requirements (NFR) | нефункциональные требования (`NFR`) | — | Скорость, надёжность, безопасность, стоимость. По SBP 9 их задают первыми |
| objectives and key results (OKR) | `OKR` | — | Цели и ключевые результаты. Основа SBP 3 |
| service level agreement | `SLA` | — | Соглашение об уровне сервиса |
| service level objective | `SLO` | — | Целевой уровень сервиса |
| business problem statement | постановка бизнес-задачи (`business problem statement`) | — | Описание задачи бизнеса. Глава 1 начинает с неё |
| data as a product | `data as a product` | — | SBP 4: данные делают для конечного пользователя, как продукт |
| data product | `data product` | продукт данных | Набор данных с владельцем, качеством и документацией |
| data product owner | владелец `data product` | — | Отвечает за `data product` |
| data engineer | дата-инженер | инженер данных, датаинженер | Строит и поддерживает системы данных |
| data pipeline | `pipeline` | пайплайн | Цепочка шагов, которая двигает и меняет данные |
| data journey | `data journey` | путешествие данных | Путь данных от источника до потребителя. Термин авторов |
| data journey journaling | `data journey journaling` | — | SBP 10: запись событий каждого шага пути данных |
| data journey pipeline | `data journey pipeline` | — | SBP 11: `pipeline`, который ведёт данные по всему пути |
| data mesh | `data mesh` | — | Подход: данными владеют доменные команды |
| data fabric | `data fabric` | ткань данных | Слой метаданных, который связывает источники. Часто встречается в книге |
| data lake | `data lake` | озеро данных | Большое хранилище сырых данных любого формата |
| data lakehouse | `lakehouse` | озерохранилище | Файлы озера плюс таблицы и транзакции хранилища |
| data swamp | `data swamp` | болото данных | `Data lake`, в котором никто не разберётся |
| data warehouse | хранилище данных (`data warehouse`) | склад данных | Центральная система для аналитики |
| data silo | `data silo` | силос данных | Данные, закрытые в одной команде или системе |
| medallion architecture | `medallion`-архитектура (`bronze`, `silver`, `gold`) | медальонная архитектура | Слои данных от сырых к готовым |
| data lineage | `lineage` | линидж | Откуда данные пришли и как менялись |
| metadata | метаданные | — | Данные о данных. Главная тема книги |
| data catalog | каталог данных (`data catalog`) | — | Реестр наборов данных с описаниями |
| data governance | `data governance` | — | Правила владения, доступа и качества данных |
| data steward | `data steward` | — | Человек, который отвечает за данные домена |
| data contract | `data contract` | контракт данных | Договор между поставщиком и потребителем данных |
| data quality | качество данных | — | Пригодность данных для задачи |
| data quality management (DQM) | управление качеством данных (`DQM`) | — | Сквозные проверки и процессы качества |
| quality gate | `quality gate` | ворота качества | Проверка, без которой данные не идут дальше |
| data observability | наблюдаемость данных | обсервабилити | Видимость состояния и здоровья данных |
| application performance monitoring (APM) | `APM` | — | Мониторинг приложений. Не путать с мониторингом данных |
| knowledge graph (KG) | `knowledge graph` (`KG`) | граф знаний | Данные как граф сущностей и связей. Отдельные главы |
| ontology | `ontology` | — | Формальное описание понятий и связей. Языки `RDF`, `OWL` |
| semantic layer | `semantic layer` | семантический слой | Общие определения метрик и понятий |
| data clean room (DCR) | `data clean room` (`DCR`) | чистая комната данных | Защищённая среда: стороны сравнивают данные, не раскрывая их |
| data wrangling | `data wrangling` | — | Очистка и приведение данных к нужному виду |
| data cleansing | очистка данных (`data cleansing`) | — | Исправление ошибок и дублей |
| ETL / ELT | `ETL` / `ELT` | — | Порядок: преобразовать и загрузить / загрузить и преобразовать |
| change data capture | `CDC` (`change data capture`) | захват изменений | Передача изменений из источника |
| batch / streaming | пакетная / потоковая обработка (`batch` / `streaming`) | — | Два режима обработки данных |
| orchestration | `orchestration` | — | Управление порядком и запуском задач `pipeline` |
| scalability | масштабируемость | скалируемость | Способность системы расти вместе с нагрузкой |
| high availability | высокая доступность (`high availability`) | — | Система работает почти без простоев |
| disaster recovery | `disaster recovery` | — | План восстановления после сбоя. Цели `RPO` и `RTO` |
| RPO / RTO | `RPO` / `RTO` | — | Допустимая потеря данных / допустимое время простоя |
| total cost of ownership | `TCO` (`total cost of ownership`) | — | Полная стоимость системы за срок жизни |
| run/manage phase | фаза `run/manage` (эксплуатация) | — | Этап жизни системы после запуска. Авторы часто о ней говорят |
| software development life cycle (SDLC) | `SDLC` (жизненный цикл разработки) | — | Этапы разработки ПО от идеи до эксплуатации |
| agile | `Agile` | — | Гибкая разработка. SBP 2 |
| scrum / kanban / sprint | `scrum` / `kanban` / `sprint` | — | Методы и циклы в Agile |
| DevOps / DataOps / MLOps | `DevOps` / `DataOps` / `MLOps` | девопс | Практики эксплуатации для кода, данных и ML |
| CI/CD | `CI/CD` | — | Автоматическая сборка, проверка и выпуск |
| test driven development (TDD) | `TDD` (`test driven development`) | — | Сначала тест, потом код |
| behavioral driven development (BDD) | `BDD` | — | Тесты описывают поведение системы словами бизнеса |
| user acceptance testing (UAT) | `UAT` (приёмочное тестирование) | — | Проверка системы пользователем перед выпуском |
| proof of concept (POC) | `POC` | — | Быстрая проверка идеи. Множественное число: `POC` |
| minimum viable product (MVP) | `MVP` | — | Самая малая версия, которую можно выпустить |
| general availability (GA) | `GA` | — | Выпуск для всех пользователей |
| infrastructure as code | `IaC` (`infrastructure as code`) | — | Инфраструктура описана кодом |
| FinOps | `FinOps` | — | Управление стоимостью облака |
| zero-trust | `zero-trust` | нулевое доверие | Не доверять никому по умолчанию |
| site reliability engineering (SRE) | `SRE` | — | Инженерия надёжности |
| premature optimization | преждевременная оптимизация (`premature optimization`) | — | SBP 7: не оптимизировать до измерений |
| dead code | мёртвый код (`dead code`) | — | SBP 14: его удаляют со временем |
| technical debt | технический долг | — | Цена быстрых решений |
| refactoring | рефакторинг | — | Улучшение кода без смены поведения |
| stakeholder | стейкхолдер | заинтересованная сторона | Человек, на которого влияет проект |
| ground truth | `ground truth` | — | Проверенный эталон для сверки |
| retrieval augmented generation (RAG) | `RAG` | — | LLM с поиском по своим данным |
| large language model (LLM) | `LLM` | — | Большая языковая модель |
| false facts | ложные факты (`false facts`) | — | Данные, которые выглядят верными, но потеряли контекст |
| anti-pattern | антипаттерн | — | Шаблон, которого нужно избегать |
| smart data | `smart data` | — | Данные, хранящие семантику, lineage и контекст |
| future-proof | `future-proof` | — | Решение, остающееся актуальным в будущем |
| raw ingest zone | `raw ingest zone` | — | Зона сырых данных до `bronze` |
| consumption zone | `consumption zone` | — | Зона метрик и аналитики после `gold` |
| Intelligence Age | Эпоха интеллекта | — | Термин авторов: после Информационной эпохи |
| data as a service | `DaaS` (`data as a service`) | — | Продажа данных как сервиса |
| use case | `use case` | — | Сценарий использования, от него ведут разработку |
| online transaction processing / online analytic processing | `OLTP` / `OLAP` | — | Транзакционная и аналитическая нагрузка |
| return on investment | `ROI` | — | Отдача от вложений |
| buy versus build | купить или построить | — | Главный выбор главы 2: готовый продукт или своя разработка |
| commercial off-the-shelf (COTS) | `COTS` (готовый коммерческий продукт) | — | Продукт, который покупают, а не пишут |
| vendor lock-in | `vendor lock-in` | — | Зависимость от одного поставщика |
| not invented here (NIH) | `NIH`-синдром | — | Тяга к своим решениям вопреки здравому смыслу |
| risk reserve | резерв на риски | — | Деньги на случай отказа от части решения |
| time to market (TTM) | `TTM` (время выхода на рынок) | — | Сколько времени до запуска |
| return on investment (ROI) | `ROI` | — | Отдача от вложений |
| master data management (MDM) | `MDM` | — | Управление мастер-данными |
| runbook | `runbook` | — | Рабочая инструкция по эксплуатации решения |
| glue code | `glue code` | клеевой код | Код, который склеивает системы |
| big rocks | `big rocks` (большие камни) | — | Метафора авторов: сначала самые тяжёлые решения |
| data immutability | неизменяемость данных | — | Данные не меняются после выпуска |
| schema-on-read / schema-on-write | `schema-on-read` / `schema-on-write` | — | Структуру задают при чтении / при записи |
| in-memory data store | `in-memory` хранилище | — | Данные лежат в оперативной памяти |
| data analytics aggregator | агрегатор данных | — | Сервис, который собирает данные многих компаний |
| event-driven architecture | `event-driven` архитектура | событийная архитектура | Системы общаются событиями |
| platform as a service / software as a service | `PaaS` / `SaaS` | — | Облачные платформы и приложения как услуга |
| vision | видение | — | Какое будущее хочет компания |
| vision statement | заявление о видении (`vision statement`) | — | Короткий лозунг, «флаг» видения |
| mission | миссия | — | Как организация идёт к видению |
| strategy | стратегия | — | Методы и цели, которые реализуют миссию |
| principles | принципы | — | Правила выбора при решениях |
| pattern | паттерн | — | Повторяемое решение внутри фреймворка |
| data zone | зона данных | — | `raw`, `bronze`, `silver`, `gold`, потребление |
| data mart | `data mart` | — | Срез данных под задачу |
| checkpoint | `checkpoint` | — | Транзакционная скобка с откатом и повтором |
| publish/subscribe | `Pub/Sub` | — | Публикация данных подписчикам |
| forensics | `forensics` | форензика | Доступ к данным для разбора сбоев и правок |
| CMDB | `CMDB` | — | База конфигурационных единиц |
| net promoter score | `NPS` | — | Индекс лояльности клиентов |
| dashboard | дашборд | — | Панель с состоянием системы и данных |
| data zone (raw, bronze, silver, gold, consumable) | зона (`raw`, `bronze`, `silver`, `gold`, `consumable`) | слой данных | Этап пути данных с своими правилами качества |
| domain ownership | владение доменом | — | Данные принадлежат бизнес-команде домена, а не центральному IT |
| self-serve data platform / self-service | `self-service` (платформа самообслуживания) | — | Потребитель сам находит и берёт данные |
| federated computational governance | `federated governance` | федеративное управление | Центр задаёт правила, домены их исполняют |
| data lens | `data lens` | линза данных | Исправление поверх неизменяемого источника. Термин авторов |
| correction / restatement | `correction` / `restatement` | — | Малое исправление / пересчёт с обработкой всех потребителей заново |
| entitlement | `entitlement` | — | Право доступа: видеть существование набора, содержимое или метаданные |
| fair use | `fair use` | — | Сколько данных можно взять за период |
| data profiling | профилирование данных | — | Проверка формы, полноты и правдоподобия данных |
| test first design (TFD) | `TFD` (`test first design`) | — | Сначала проверки данных, потом pipeline |
| audit trail | `audit trail` | — | След шагов pipeline для разбора ошибок |
| backtesting | `backtesting` | — | Проверка вывода на прошлых данных |
| first/second/third-order data | данные первого, второго и третьего порядка | — | Сами данные / метрики над ними / выводы (insights) |
| knowledge base | `knowledge base` | — | `knowledge graph` с данными-экземплярами |
| labeled property graph (LPG) | `LPG` | — | Граф с метками и свойствами (Neo4j) |
| SHACL | `SHACL` | — | Язык проверки форм данных в графе |
| RBAC / ABAC | `RBAC` / `ABAC` | — | Доступ по ролям / по атрибутам |
| release set | `release set` | — | Группа наборов, которые выпускают вместе |
| anomaly detection | обнаружение аномалий | — | Поиск данных, нарушающих норму |
| conceptual architecture | концептуальная архитектура | — | Верхний уровень рамки: одна страница `capabilities` |
| architecture framework | архитектурная рамка (`architecture framework`) | — | Три уровня: концептуальный, логический, физический |
| capability | `capability` (мн. `capabilities`) | — | Высокоуровневая возможность решения |
| data factory | `data factory` | фабрика данных | `Pipeline`, который выпускает данные как продукт |
| raw zone | зона `raw` | сырая зона | Приём данных как пришли |
| bronze zone | зона `bronze` | — | Нормализация и очистка |
| silver zone | зона `silver` | — | Классы данных и семантика |
| gold zone | зона `gold` | — | Мастер-данные |
| data class | класс данных | — | Модель данных зоны |
| delivery set | `delivery set` | — | То, что по контракту отдают потребителю |
| data gravity | `data gravity` | — | Большие наборы притягивают приложения и данные |
| due diligence | `due diligence` | — | Объективная оценка поставщика |
| job flow / workflow | `job flow` / `workflow` | — | Автоматические шаги / процесс с человеком |
| confidential compute | `confidential compute` | — | Алгоритм у данных, данные закрыты |
| LPG / RDF/OWL | `LPG` / `RDF/OWL` | — | Два вида графовых моделей |
| 4+1 view model | модель `4+1` | — | Пять взглядов на архитектуру |
| feature | функция | фича | Конкретная функция компонента. Логическая архитектура превращает возможности в функции |
| zone (raw, transformation, consumption) | зона (`raw zone`, `consumption zone`) | — | Этап пути данных. Зоны приёма, трансформации, потребления |
| single source of truth (SSOT) | `SSOT` (единый источник правды) | — | Роль `gold`-данных |
| reverse ETL | `reverse ETL` | обратный ETL | Выгрузка очищенных данных из хранилища в другие системы |
| micro-bulk | `micro-bulk` | — | Небольшие пачки: ни одна запись, ни один гигантский пакет |
| proof of technology / POC | `POC` | — | Быстрая проверка риска |
| RLS / CLS | `RLS` / `CLS` | — | Защита на уровне строк / столбцов |
| pub/sub | `pub/sub` | — | Публикация и подписка на сообщения |
| chargeback | распределение затрат (`chargeback`) | — | Счёт за ресурсы идёт владельцу домена |
| physical architecture | физическая архитектура | — | Третий уровень: развёрнутые технологии, процессы и роли |
| as-is / to-be | `as-is` / `to-be` | как будет | Текущее и целевое состояние архитектуры |
| blueprint | `blueprint` | чертёж | Шаблон решения из логической архитектуры (он же pattern) |
| blue/green deployment | `blue/green` | сине-зелёное развёртывание | Две копии среды: нагрузку переключают с одной на другую |
| failover | `failover` | — | Автоматическое переключение на резервную часть при сбое |
| ITIL | `ITIL` | — | Свод практик ИТ-эксплуатации. Здесь версия 4 |
| RFC (request for change) | `RFC` | — | Формальный запрос на изменение |
| ITSM | `ITSM` | — | Инструмент управления ИТ-сервисами, где ведут инциденты |
| MTTR / MTBF | `MTTR` / `MTBF` | — | Среднее время восстановления / среднее время между сбоями |
| incident / problem | инцидент / проблема (`problem`) | — | Инцидент — сбой. Проблема — его причина, найденная по ряду инцидентов |
| root cause | `root cause` | — | Корневая причина проблемы |
| forensic environment | `forensic`-среда | — | Среда для разбора и аудита |
| cold / warm environment | `cold` / `warm`-среда | холодная среда | Резервная production-среда, готовая к включению |
| production | `production` | продакшн | Среда, которой пользуются потребители |
| enterprise architect (EA) | `Enterprise Architect` (`EA`) | — | Роль: что, как и когда поставлять |
| chief engineer (CE) | `Chief Engineer` (`CE`) | главный инженер | Роль: видение продукта и архитектура решения |
| strangler pattern | `strangler pattern` | — | Постепенная замена компонентов за неизменным API |
| business as usual (BAU) | `business as usual` | — | Обычная поддержка после проекта |
| billing tags | `billing tags` | теги биллинга | Метки ресурсов для учёта стоимости |
| well-architected framework | `Well-Architected Framework` | — | Руководство облачного провайдера по архитектуре |
| Platform as a Service (PaaS) | `PaaS` | — | Облачная платформа, где инфраструктуру ведёт провайдер |
| microservice | `microservice` | — | Малый независимый сервис с одной функцией |
| functional requirements (FR) | функциональные требования (`FR`) | — | Что система делает. Парные к `NFR` |
| Gitflow | `Gitflow` | — | Схема веток в Git |
| canary deployment | `canary` | — | Трафик на новую версию растёт ступенями |
| configuration management database (CMDB) | `CMDB` | — | База конфигураций и связей между ними |
| mean time to restore (MTTR) | `MTTR` | — | Среднее время восстановления |
| profiling | профилирование | — | Измерение, где код тратит время |
| retrospective | ретроспектива | ретро | Встреча по итогам цикла |
| backlog | `backlog` | — | Список задач команды |
| Lean | `Lean` | — | Подход без потерь, поток ценности. Для средних и крупных компаний |
| Extreme Programming (XP) | `XP` | — | Метод Agile с упором на техническое качество |
| Agile manifesto (organizational) | манифест `Agile` | — | Свой документ организации о методологии |
| key performance indicator (KPI) | `KPI` | — | Узкий количественный показатель |
| Agile-fall | `Agile-fall` | — | Смесь Agile и waterfall |
| story points / velocity / burndown | story points / velocity / `burndown` | — | Метрики Agile |
| SecOps | `SecOps` | — | Безопасность, встроенная в операции |
| regression testing | регрессионное тестирование | — | Повторный прогон тестов после каждого изменения |
| system integration testing (SIT) | системное интеграционное тестирование (`SIT`) | — | Проверка связки компонентов, когда система физически развёрнута |
| unit test | модульные тесты | юнит-тесты | Проверка отдельной функции или компонента |
| acceptance test driven development (ATDD) | `ATDD` | — | `TDD` с тестами из критериев приёмки пользователя |
| developer test driven development (DTDD) | `DTDD` | — | `TDD` с тестами от желаемого результата разработчика |
| Gherkin | `Gherkin` | — | Синтаксис для сценариев `BDD`: «дано, когда, тогда» |
| living documentation | живая документация | — | Описание функций, которое проверяется тестами |
| deterministic profiling | детерминированное профилирование | — | Правила, а не модели |
| test data | тестовые данные | — | Заморожённые или сгенерированные наборы для тестов |
| synthetic transaction | синтетическая транзакция | — | Выдуманная запись, которая сохраняет тренд реальных данных |
| TestOps | `TestOps` | — | Оркестрация тестов как часть эксплуатации |
| blue/green | `blue/green` | — | Две среды: одна работает, другая готовится к переключению |
| pre-condition / post-condition | `pre-condition` / `post-condition` | — | Проверка перед шагом и после шага |
| center of excellence | центр компетенций | — | Группа обученных тестировщиков по единой методологии |
| ITIL / ITSM | `ITIL` / `ITSM` | — | Библиотека описаний IT-сервисов и управление ими |
| service level management (SLM) | управление уровнем сервиса (`SLM`) | — | Процесс, который держит SLA |
| data probe | `data probe` | зонд данных | Проверка контракта на границе стадии data factory |
| circuit breaker | `circuit breaker` | предохранитель | Останавливает downstream при нарушении |
| observability | наблюдаемость (observability) | обсервабилити | Состояние системы видно по внешним данным |
| metrics / logs / traces | метрики, логи, трейсы | — | Три опоры наблюдаемости |
| telemetry | телеметрия | — | Данные о работе системы |
| design by contract (DbC) | проектирование по контракту (`DbC`) | — | Pre/post-условия и инварианты |
| finite state machine | конечный автомат | — | Состояния и переходы по событиям |
| graceful degradation | плавная деградация | — | Система теряет часть функций, но не падает |
| inversion of control (IoC) | `IoC` | — | Событие запускает код, а не код вызывает код |
| OpenTelemetry | `OTel` (OpenTelemetry) | — | Открытый стандарт сбора телеметрии |
| continuous deployment | `continuous deployment` | непрерывное развёртывание | Малые частые выпуски |
| canary release | `canary release` | канареечный выпуск | Новая версия сначала у части пользователей |
| MTTR | `MTTR` | — | Среднее время восстановления |
| burn-in period | период обкатки | — | Срок после выпуска, в который можно откатить |
| rollback | откат | роллбек | Возврат к последней рабочей версии |
| Pareto principle | принцип Парето | — | 80% результата дают 20% действий |
| data service | сервис данных | — | Интерфейс, через который потребитель получает данные (глава 12) |
| facet | `facet` (грань) | — | Срез знаний, обход графа по заданным измерениям |
| taxonomy | таксономия | — | Иерархический список, результат обхода графа |
| defense in depth | `defense in depth` (замок и ров) | — | Доверие всем внутри защищённой зоны |
| ZTNA | `ZTNA` | — | Zero trust network access: доступ извне зоны безопасности |
| CISO | `CISO` | — | Директор по информационной безопасности |
| CDO | `CDO` | — | Директор по данным (chief data officer) |
| PII | `PII` | — | Персональные данные, позволяющие опознать человека |
| obfuscation / masking | обфускация / маскирование | — | Скрытие значений: необратимое для закона, обратимое для тестов |
| RASP | `RASP` | — | Reliability, availability, scalability, performance |
| Kiviat chart | лепестковая диаграмма (`Kiviat chart`) | — | Радар метрик на одном круге |
| walled garden | `walled garden` (sandbox) | — | Изолированная среда потребителя внутри сервиса |
| fan-out | `fan-out` | — | Один ответ источника раздаётся многим подписчикам |
| center of excellence (COE) | `COE` | — | Центр компетенций |
| checkpoint / replay | `checkpoint` / `replay` | — | Точка сохранения и повторный проход |
| DAG | `DAG` | — | Направленный граф задач без циклов |
| data wrangling / munging | `data wrangling` | — | Очистка сырых данных и приведение к удобному виду (уже есть в общем глоссарии) |
| data scientist | `data scientist` | — | Главный потребитель очищенных данных |
| swimlane | `swimlane` (коридор допустимых значений) | — | Коридор вокруг тренда |
| gap | пропуск | — | Нет ожидаемого значения в периоде |
| overstatement | `overstatement` | — | Точка пришла несколько раз за период |
| restatement | `restatement` | — | Источник повторно присылает данные |
| correction | `correction` | — | Тот же набор с исправленными значениями |
| data lens / data lensing | `data lens` / `data lensing` | линза данных | Поправка поверх сырого значения |
| stacked data point | `stacked data point` | — | Сырое значение плюс слои дельт |
| synthetic data | синтетические данные | — | Значения-заполнители с пометкой в метаданных |
| data calendar / event calendar | календарь данных / календарь событий | — | Фискальный, 4-5-4, 13 периодов; кампании, события |
| knowledge engineer | `knowledge engineer` (инженер знаний) | — | Специалист по OWL-RDF |
| RDF-OWL, SPARQL, SHACL/SHEX | `OWL-RDF`, `SPARQL`, `SHACL` | — | Стандарты семантических данных |
| publish/subscribe (pub/sub) | `pub/sub` | — | Издатель пишет в topic, потребители подписываются |
| publisher | `publisher` | — | Сторона, которая публикует данные |
| topic | `topic` | — | Именованный канал сообщений |
| digest mode | `digest mode` | — | Режим очереди с группировкой изменений |
| micro-batch | `micro-batch` | — | Небольшой пакет изменений |
| bulk delivery / bulk resync | `bulk`, `bulk resync` | — | Полная передача и полная повторная загрузка |
| trusted execution environment (TEE) | `TEE` | — | Доверенная среда исполнения |
| confidential computing | confidential computing | — | Вычисления, где данные защищены во время обработки |
| customer data platform (CDP) | `CDP` | — | Единое представление клиента |
| command and control | `command and control` | — | Система запуска и контроля доставки |
| notebook | ноутбук | — | Jupyter, Zeppelin. Первое упоминание: ноутбук (`notebook`) не нужно, пишем «ноутбук» |
| analyst workbench | `workbench` | верстак | Рабочее место аналитика: инструменты и проверки качества |
| additive measure | аддитивная мера | — | Складывается по всем осям: SUM, COUNT, MIN, MAX |
| non-additive measure | неаддитивная мера | — | Отношение, среднее, count distinct, медиана |
| semi-additive measure | полуаддитивная мера | — | Суммируется не по всем осям, например остаток по времени |
| calculation groups | `calculation groups` | — | Один расчёт для многих мер (Power BI) |
| data restatement | пересчёт (`restatement`) | рестейтмент | Исправление выпущенных производных данных |
| facet / faceted search | `facet` / фасетный поиск | — | Срез графа для поиска пересечением |
| machine learning operations (MLOps) | `MLOps` | — | Цикл оценки, настройки, выпуска и мониторинга моделей |
| drift / concept drift | `drift` | — | Уход качества модели из-за изменения данных или понятий |
| embedding | `embedding` | — | Числовое представление объекта со смыслом |
| prompt engineering | prompt engineering | промпт-инжиниринг | Настройка запросов к `LLM`. Отдельный запрос: prompt |
| hyperparameter | гиперпараметр | — | Настройка алгоритма до обучения |
| precision / recall | точность (`precision`) / полнота (`recall`) | — | Две метрики. `F1-score` их объединяет |
| smoke test | `smoke test` | дымовой тест | Простая проверка модели в production-среде |
| A/B test | A/B-тест | — | Сравнение двух моделей на раздельных потоках |
| model registry / model catalog | `model registry` / каталог моделей (`ML model catalog`) | — | Реестр: версии и стадии. Каталог шире |
| bias | смещение (`bias`) | — | Модель предпочитает один класс |
| cross-validation | `cross-validation` | кросс-валидация | Обучение и проверка на разных частях набора |
| hallucination | галлюцинации | — | Ответы `LLM` мимо фактов |
| knowledge engineering | инженерия знаний (`knowledge engineering`) | — | Авторская цель: дата-инженерия превращается в работу со знаниями |
| servant leadership | `servant leadership` | — | Стиль лидера, который учит и не ищет заслуг |
| vaporware | `vaporware` | — | Обещанное решение, которое не работает |
| citizen data scientist | `citizen data scientist` | — | Аналитик без глубокой подготовки в ML, работает через готовые data services |
| Graph-of-Thoughts (GoT) | `Graph-of-Thoughts` (`GoT`) | — | Запрос делят на подзадачи, а промежуточные ответы объединяют |
| Chain-of-Thought (CoT) | `Chain-of-Thought` (`CoT`) | — | Рассуждение цепочкой шагов |
| Tree-of-Thought (ToT) | `Tree-of-Thought` (`ToT`) | — | Рассуждение деревом ветвей |
| snowflake schema | `snowflake`-схема | схема снежинка | Нормализованная схема хранилища по Кимбаллу |
| property graph | `property graph` | — | Граф, где у узлов и рёбер есть свойства. Вид: `LPG` |
| sliding window | скользящее окно | — | Окно времени, которое сдвигается вдоль потока |
| firehose | `firehose` | — | Полный поток сообщений Twitter |
| semantic distance | семантическое расстояние | — | Число связей между двумя фактами в graph |
