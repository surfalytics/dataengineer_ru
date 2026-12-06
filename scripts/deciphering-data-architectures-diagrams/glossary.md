# Глоссарий: Deciphering Data Architectures (James Serra)

Единые слова для всех глав. Правила: навык `book-summary`, раздел «Glossary first».
Колонка «Как пишем»: термин в обратных кавычках = оставляем английским; обычное слово = пишем по-русски.

| English | Как пишем | Не писать | Пояснение |
|---|---|---|---|
| data architecture | архитектура данных | — | Общий план: как данные собирают, хранят, обрабатывают и отдают |
| modern data warehouse (MDW) | `modern data warehouse` (`MDW`) | современное хранилище данных | Архитектура из озера и реляционного хранилища на облачных сервисах. Это термин книги, не просто «новое хранилище» |
| data fabric | `data fabric` | ткань данных, фабрика данных | Слой поверх `MDW`: `metadata catalog`, `data virtualization`, `real-time processing`, API, сервисы |
| data lakehouse | `lakehouse` | озерохранилище | Озеро с таблицами, транзакциями и `SQL`-доступом, как у хранилища |
| data mesh | `data mesh` | меш данных, сетка данных | Децентрализованная архитектура: данными владеют доменные команды. Это про организацию людей, не про технологию |
| architecture design session (ADS) | `architecture design session` (`ADS`) | сессия проектирования архитектуры | Встреча с заказчиком, на которой собирают требования и выбирают архитектуру |
| relational data warehouse (RDW) | реляционное хранилище данных (`RDW`) | — | Хранилище на реляционной базе. Структура задаётся до загрузки |
| data warehouse | хранилище данных (`data warehouse`), дальше «хранилище» | склад данных | Центральная система для аналитики |
| data lake | `data lake` | — | Хранилище сырых файлов любого формата |
| data lake layers | `raw layer`, `conformed layer`, `cleansed layer`, `sandbox layer` | — | Слои озера по степени очистки данных. Названия слоёв оставляем как в книге |
| data mart | `data mart` | — | Подмножество хранилища для одной темы или команды |
| operational data store (ODS) | `operational data store` (`ODS`) | — | Хранилище свежих детальных данных для оперативных решений |
| data hub | `data hub` | хаб данных | Место обмена данными между системами. В книге это не `data lake` |
| data silo | `data silo` | силос данных | Данные, закрытые внутри одной системы или команды |
| big data | `big data` | большие данные | Данные большого объёма, скорости и разнообразия |
| centralized / decentralized | централизованный / децентрализованный | — | Одна команда владеет данными, или каждая доменная команда |
| federated computational governance | `federated computational governance` | — | Принцип `data mesh`: общие правила, которые проверяются кодом |
| data domain | домен (`data domain`) | — | Часть бизнеса со своими данными и своей командой |
| data as a product | `data as a product` | — | Принцип `data mesh`: данные делают для потребителей, как продукт |
| data product | `data product` | продукт данных | Набор данных с владельцем, описанием и гарантиями качества |
| self-serve data platform | `self-serve data platform` | платформа самообслуживания | Платформа, на которой доменные команды сами строят `data product` |
| source-aligned / aggregated / consumer-aligned domain data | `source-aligned`, `aggregated`, `consumer-aligned` domain data | — | Три вида данных домена в `data mesh` |
| data virtualization | `data virtualization` | виртуализация данных | Запросы к данным в разных источниках без копирования |
| metadata catalog | `metadata catalog` | — | Каталог метаданных в `data fabric`. Он описывает и ищет данные |
| data catalog | каталог данных (`data catalog`) | — | Список данных организации с описаниями |
| data governance | `data governance` | — | Правила качества, доступа и безопасности данных |
| data steward | `data steward` | — | Роль: отвечает за качество и смысл данных домена |
| data marketplace | `data marketplace` | маркетплейс данных | Место, где команды находят и берут `data product` |
| data quality | качество данных | — | Точность, полнота и своевременность данных |
| data lineage | `lineage` | линидж | Путь данных от источника до отчёта |
| data sovereignty | `data sovereignty` | суверенитет данных | Закон страны, где лежат данные, действует на них |
| master data management | `MDM` (`master data management`) | — | Единые эталонные записи: клиент, товар |
| OLTP / OLAP | `OLTP` / `OLAP` | — | Транзакционная и аналитическая нагрузка |
| ETL / ELT | `ETL` / `ELT` | — | Преобразовать до загрузки или после неё |
| reverse ETL | `reverse ETL` | обратный ETL | Возврат данных из хранилища в рабочие системы |
| batch / real-time processing | `batch` / `real-time` processing | — | Пакетная и потоковая обработка. Книга говорит `real-time`, не `stream` |
| change data capture | `CDC` (`change data capture`) | захват изменений | Чтение изменений из источника |
| push / pull | `push` / `pull` | пуш, пулл | Источник отправляет данные сам, или система забирает их |
| lambda / kappa architecture | `lambda`-архитектура / `kappa`-архитектура | лямбда-архитектура | Две схемы совмещения `batch` и `real-time` |
| MPP / SMP | `MPP` / `SMP` | — | Много узлов с общей работой, или один сервер |
| schema on read / schema on write | `schema on read` / `schema on write` | — | Схему применяют при чтении, или при записи |
| normalization | нормализация (`3NF`) | — | Разбиение таблиц без повторов. Нужна для `OLTP` |
| dimensional modeling | `dimensional modeling` | размерное моделирование | Модель из фактов и измерений. Подход Kimball |
| star schema | `star schema` | звёздная схема | Таблица фактов и вокруг неё измерения |
| Data Vault | `Data Vault` | — | Модель из `hub`, `link` и `satellite` |
| Kimball / Inmon | подход Kimball / подход Inmon | — | Снизу вверх (витрины сначала) и сверху вниз (хранилище сначала) |
| slowly changing dimension | `SCD` (`slowly changing dimension`) | медленно меняющееся измерение | Тип 1 перезаписывает, тип 2 хранит историю, тип 3 хранит прошлое значение |
| common data model | `common data model` | — | Общая схема данных для отрасли |
| data layer / serving layer | `serving layer` | слой подачи | Слой, из которого данные читают потребители |
| semantic layer | `semantic layer` | семантический слой | Единые бизнес-определения над данными |
| self-service BI | `self-service BI` | самообслуживание | Аналитики сами строят отчёты |
| open table format | `open table format` (`Delta Lake`, `Iceberg`, `Hudi`) | — | Формат таблиц на файлах с транзакциями. Названия форматов не переводим |
| time travel | `time travel` | путешествие во времени | Чтение таблицы на прошлый момент |
| ACID | `ACID` | — | Свойства надёжной транзакции |
| DataOps | `DataOps` | — | `DevOps` для данных |
| total cost of ownership | `TCO` (`total cost of ownership`) | — | Полная стоимость владения |
| proof of concept (POC) | `proof of concept` (`POC`) | — | Малый пробный проект перед решением |
| on-prem / hybrid / multi-cloud | `on-prem` / `hybrid` / `multi-cloud` | — | Где живёт система: свои серверы, смесь, несколько облаков |
| open source vs cloud provider solutions | открытый код / решения облачного провайдера | опенсорс | Выбор платформы в главе 16 |
| use case | сценарий использования (`use case`) | юзкейс | Задача, ради которой строят систему |
| six Vs | шесть V: `volume`, `variety`, `velocity`, `veracity`, `variability`, `value` | — | Русское слово при первом упоминании: объём, разнообразие, скорость, достоверность, изменчивость, ценность |
| business intelligence (BI) | `business intelligence` (`BI`) | бизнес-аналитика | Сбор, анализ и использование данных для решений |
| traditional BI | традиционный `BI` | — | Отчёт делает IT по заявке |
| spreadmart | `spreadmart` | — | Таблицы Excel как неофициальная замена хранилища |
| data maturity | зрелость данных (`data maturity`) | — | Насколько компания развита в работе с данными |
| digital transformation | цифровая трансформация | — | Переход от ручных процессов к цифровым |
| predictive analysis | предиктивный анализ | — | Прогноз по историческим данным |
| structured / semi-structured / unstructured data | структурированные / полуструктурированные / неструктурированные данные | — | Таблицы БД; JSON, CSV, XML; письма и PDF |
| CRUD | `CRUD` | — | Создание, чтение, изменение, удаление данных в `OLTP`-системах |
| object storage | объектное хранилище (`object storage`) | — | Хранение файлов без таблиц. Основа `data lake` |
| compute engine | вычислительный движок (`compute engine`) | — | Часть, которая выполняет запросы. В `RDW` связана с хранилищем, в `data lake` её нет |
| HDFS | `HDFS` | — | Файловая система Hadoop. Первая технология озёр, обычно на своих серверах |
| audit trail | `audit trail` | — | Запись всех действий с данными |
| transactional storage layer | слой транзакционного хранения | — | Слой над озером в `lakehouse`: Delta Lake, Iceberg, Hudi |
| schema | схема | — | Формальная структура таблиц, полей, типов и ограничений |
| discovery | `discovery` | — | Первые час-два ADS: вопросы клиенту до разговора о продуктах |
| pre-call | `pre-call` | — | Предварительный звонок с account team или с клиентом |
| account team | `account team` | — | Коллеги, которые работают с клиентом |
| subject matter expert (SME) | `SME` | — | Эксперт по узкой теме |
| parking lot | `parking lot` | — | Отложенные темы на доске |
| stakeholders | `stakeholders` | — | Заинтересованные стороны проекта |
| blueprint | `blueprint` | — | Стартовая архитектура, результат ADS |
| RPO / RTO | `RPO` / `RTO` | — | Допустимая потеря данных и время восстановления |
| general availability (GA), preview | `GA`, `private preview`, `public preview` | — | Стадии выпуска продукта |
| single version of truth (SVOT) | единая версия правды (`single version of truth`, `SVOT`) | единый источник истины | Один согласованный взгляд на данные организации |
| enterprise data warehouse (EDW) | `enterprise data warehouse` (`EDW`), корпоративное хранилище | — | Хранилище всей компании |
| top-down approach | подход сверху вниз (`top-down`) | — | Сначала общий план хранилища, потом части |
| descriptive / diagnostic analytics | описательная (`descriptive`) / диагностическая (`diagnostic`) аналитика | — | Что случилось / почему |
| full extraction | полная выгрузка (`full extraction`) | полное извлечение | Каждый раз вся таблица |
| incremental extraction | инкрементальная выгрузка (`incremental extraction`) | — | Только изменения с прошлого раза |
| maintenance window | окно обслуживания | — | Время, когда пользователи отключены |
| staging area | `staging`-область | — | Промежуточная область хранилища для сырой выгрузки |
| data swamp | `data swamp` | болото данных | `Data lake` без организации и `governance` |
| predictive analytics | `predictive analytics` | — | Предсказание будущего по истории |
| prescriptive analytics | `prescriptive analytics` | — | Совет, какое действие предпринять |
| top-down / bottom-up approach | подход сверху вниз (`top-down`) / снизу вверх (`bottom-up`) | — | Сначала вопросы и модель, или сначала данные |
| Parquet | Parquet | — | Колоночный формат файлов для `big data`; без backticks как название формата |
| storage account | `storage account` | — | Единица хранения в облаке; обычно один на слой |
| access tiers (hot/cold/archive) | `hot`, `cold`, `archive` | — | Уровни хранения: цена хранения против цены чтения |
| source-aligned / consumer-aligned data lake | `source-aligned` / `consumer-aligned` `data lake` | — | Озеро данных источника и озеро, подготовленное для потребителей |
| golden source | `golden source` | — | Главная запись объекта после `MDM`, «лучшая версия правды» |
| near-duplicates | `near-duplicates` | — | Похожие, но не одинаковые записи об одном объекте |
| data federation | `data federation` | федерация данных | Единый вид на данные нескольких источников. Узкий вариант `data virtualization` |
| federated query | `federated query` | — | Один запрос, собирающий данные из нескольких источников |
| query pushdown | `query pushdown` | — | Передача части запроса (фильтр, агрегация) самому источнику |
| virtual sandbox | `virtual sandbox` | — | Изолированная среда для исследования данных без копирования |
| point-to-point | `point-to-point` | — | Прямые интерфейсы между парами систем |
| staging | `staging` | — | Промежуточная зона перед загрузкой в хранилище |
| OLAP cube | `OLAP cube` | — | Предварительно агрегированные данные по измерениям (время, регион, продукт). Многомерная модель |
| tabular cube | `tabular cube` | — | Табличная модель, быстрая как `OLAP cube`, но проще. В отрасли «куб» часто значит оба вида |
| operational data | операционные данные | — | Текущее состояние бизнеса. Живут в `OLTP` |
| analytical data | аналитические данные | — | История, собранная из операционных данных. Живут в `OLAP` и хранилище |
| control node / compute node | `control node` / `compute node` | узел управления | В `MPP`: control node делит запрос, compute node считает свою часть |
| scale up / scale out | `scale up` / `scale out` | — | Усилить один сервер, или добавить серверы |
| speed layer | `speed layer` | слой скорости, stream layer | В `lambda`: быстрый слой для свежих данных, возможно с ошибками |
| batch layer | `batch layer` | — | В `lambda`: надёжный слой, считает все данные по расписанию |
| presentation layer | `serving layer` | presentation layer | Единый вид: выбирает `batch layer` или `speed layer` |
| polyglot persistence | `polyglot persistence` | — | Разные хранилища для разных видов данных в одной системе |
| polyglot data store | `polyglot data store` | — | Разные хранилища в разных проектах организации |
| primary key / foreign key / natural key | `primary key` / `foreign key` / `natural key` | первичный ключ, внешний ключ | Ключи реляционной модели |
| surrogate key | `surrogate key` | суррогатный ключ | Искусственный ключ измерения |
| entity–relationship diagram | `ER-диаграмма` | — | Сущности и связи |
| history table | `history table` | — | Копия таблицы с колонками изменений |
| fact table / dimension table | `fact table` / `dimension table` | таблица фактов, таблица измерений | Факты — числа, измерения — описания |
| denormalization | `denormalization` | денормализация | Намеренный повтор данных |
| conformed dimensions | `conformed dimensions` | — | Измерения, одинаковые для всех `fact table` |
| hub / link / satellite | `hub`, `link`, `satellite` | хаб, сателлит | Таблицы `Data Vault` |
| corporate information factory (CIF) / enterprise data warehouse (EDW) | `CIF` / `EDW` | — | Центральное хранилище в `3NF` у Inmon |
| dependent / independent data mart | `dependent data marts` / `independent data marts` | — | Витрины у Inmon / у Kimball |
| cube | куб (`cube`) | — | Небольшая dimensional-модель с агрегатами |
| DW bus / EDW bus matrix | `DW bus` / `EDW bus matrix` | — | Шина и матрица связи процессов и измерений |
| mirrored OLTP | `mirrored OLTP` | — | Параллельная копия рабочей системы |
| database view | `database view` | — | Виртуальная таблица из SQL-запроса |
| operational analytics | операционная аналитика (`operational analytics`) | — | Данные из хранилища помогают в ежедневных решениях, а не только в долгосрочной стратегии |
| churn | отток клиентов (`churn`) | — | Клиент уходит от продуктов или услуг компании |
| lifetime value | `lifetime value` | пожизненная ценность | Прогноз чистой прибыли от клиента за всё время отношений |
| product qualified lead | `product qualified lead` | — | Потенциальный клиент, который уже пользовался продуктом |
| propensity score | `propensity score` | — | Вероятность, что пользователь купит продукт |
| latency tolerance | допустимая задержка (`latency tolerance`) | — | Сколько бизнес-процесс может ждать данные. Высокая допустимая задержка подходит для `batch` |
| center of excellence | `center of excellence` (`CoE`) | центр компетенций | Центр, где создают политики, стандарты и роли для `data governance` |
| data governance maturity model | модель зрелости `data governance` | — | Четыре уровня, от 0 (ничего нет) до 3 (полное управление) |
| EDW augmentation | `EDW augmentation` | — | Промежуточная архитектура: рядом с `EDW` строят `data lake` для big data |
| temporary data lake + EDW | `temporary data lake` + `EDW` | — | Промежуточная архитектура: `data lake` только готовит данные для `EDW` |
| all-in-one | `all-in-one` | — | Промежуточная архитектура: только `data lake`, без `RDW` |
| stepping stone | промежуточная архитектура | — | Шаг на пути к полному `MDW` |
| descriptive / diagnostic / predictive / prescriptive analytics | `descriptive`, `diagnostic`, `predictive`, `prescriptive` analytics | — | Что было, почему, что будет, что делать |
| data access policies | политики доступа (`data access policies`) | — | Правила: кто, к каким данным и когда получает доступ. Основа `data governance` |
| API | `API` | — | Единый вход к данным без привязки к месту хранения |
| service (in data fabric) | сервис | — | Универсальный блок кода, например очистка или загрузка, который могут взять другие команды |
| data fabric as a product | продукт | — | Весь `data fabric`, упакованный для продажи, например для здравоохранения |
| Delta Lake | `Delta Lake` | — | Транзакционный слой поверх `data lake`: файлы `Parquet` и `transaction log`. Название продукта |
| Delta Table | `Delta Table` | — | Таблица, разбитая на небольшие файлы, с журналом изменений |
| transaction log | `transaction log` | журнал транзакций | Журнал всех изменений таблицы |
| DML | `DML` | — | `INSERT`, `UPDATE`, `DELETE`, `MERGE` |
| small files problem / compaction | проблема мелких файлов / `compaction` | уплотнение | Слияние мелких файлов в крупные |
| schema enforcement | `schema enforcement` | — | Отклонение записи, не подходящей под схему |
| data skipping / predicate pushdown / column pruning | `data skipping`, `predicate pushdown`, `column pruning` | — | Приёмы ускорения запросов в `Delta Lake` |
| Z-order | `Z-order` | — | Раскладка данных для быстрого доступа (порядок Мортона) |
| relational serving layer | `relational serving layer` | реляционный слой подачи | Слой над озером, который связывает метаданные с данными |
| serverless | `serverless` | — | Вычисления с оплатой за запрос |
| data contract | `data contract` | контракт данных | Соглашение между производителем и потребителем: формат, схема, правила доступа |
| domain-driven design (DDD) | `domain-driven design` (`DDD`) | предметно-ориентированное проектирование | Проектирование системы по бизнес-доменам. Пришло из разработки ПО |
| pure data mesh | «чистый» `data mesh` | — | `Data mesh`, который полностью следует четырём принципам Дегани |
| application domain / business domain | домен приложения / бизнес-домен | — | Домен по одному приложению / по бизнес-возможности |
| customer 360 | `customer 360` | — | Единая очищенная картина клиента из разных источников |
| platform team | команда платформы | — | Центральная команда, которая строит платформу для доменов |
| hype cycle | `hype cycle` | цикл шумихи | Кривая зрелости технологий от Gartner |
| Mesh Type 1 / 2 / 3 | `Mesh Type 1`, `Mesh Type 2`, `Mesh Type 3` | — | Три топологии `data mesh` по книге |
| single source of truth | `single source of truth` | — | Одно согласованное место, которому доверяют все решения. Первый раз пишем «единый источник правды (`single source of truth`)» |
| hub-and-spoke | `hub-and-spoke` | — | Модель внедрения: `data mesh` как расширение централизованного решения |
| data quantum | `data quantum` | — | Логическая единица Дегани: данные, метаданные, код, политики и инфраструктура одного `data product` |
| domain ownership | `domain ownership` | — | Принцип 1 `data mesh`: домен владеет своими данными |
| conformed dimension | `conformed dimension` | — | Измерение с одним смыслом для всех таблиц фактов |
| PII | `PII` | — | Персональные данные |
| GUID | `GUID` | — | Глобально уникальный идентификатор |
| database administrator (DBA) | `DBA` (администратор базы данных) | — | Отвечает за работу, бэкапы и скорость системы |
| data scientist | `data scientist` | — | Строит модели и проводит A/B-тесты |
| data governance manager | менеджер `data governance` | — | Создаёт и проводит в жизнь политики работы с данными |
| data quality manager | менеджер качества данных | — | Следит за полнотой, согласованностью и точностью данных |
| data privacy officer | офицер по приватности данных | — | Следит за законами о персональных данных |
| data product owner | владелец `data product` (`data product owner`) | — | Роль домена в `data mesh`: отвечает за жизненный цикл и качество данных домена |
| domain team | команда домена | — | Команда, которая владеет данными своего домена |
| project champion / sponsor | спонсор проекта (`project champion`) | — | Руководитель, который защищает проект и добывает ресурсы |
| quick win | быстрая победа | — | Небольшой результат, который быстро видят пользователи |
| open source software (OSS) | открытый код (`OSS`) | опенсорс | ПО со свободным исходным кодом. В тексте пишем «открытый код» |
| cloud service provider (CSP) | облачный провайдер (`CSP`) | — | Azure, AWS, GCP |
| Infrastructure as a Service (IaaS) | `IaaS` | — | Провайдер даёт серверы, сеть и диски. ОС, приложения и данные ведёт клиент |
| Platform as a Service (PaaS) | `PaaS` | — | Провайдер ведёт платформу и ОС. Клиент ведёт приложения и данные |
| Software as a Service (SaaS) | `SaaS` | — | Провайдер ведёт всё. Клиент только пользуется |
| virtual machine (VM) | виртуальная машина (`VM`) | — | Сервер, который клиент настраивает сам в модели `IaaS` |
| egress fees | плата за исходящий трафик (`egress fees`) | — | Провайдер берёт деньги, когда данные уходят из его облака |
| service-level agreement (SLA) | `SLA` | — | Гарантия доступности сервиса |
| enterprise license agreement (ELA) | `ELA` | — | Договор с крупными скидками за обязательство потреблять |
| disaster recovery (DR) | `disaster recovery` (`DR`) | аварийное восстановление | Резервная копия системы в другом регионе |
| Hadoop | `Hadoop` | — | Открытый фреймворк для распределённых данных |
| MapReduce | `MapReduce` | — | Модель параллельной обработки: `Map` и `Reduce` |
| Databricks | Databricks | — | Облачная платформа на `Spark` |
| Snowflake | Snowflake | — | Облачное хранилище с раздельными `compute` и `storage` |
| compute and storage separation | разделение `compute` и `storage` | — | Вычисления и хранение масштабируются независимо |
