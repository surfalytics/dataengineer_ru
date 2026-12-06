# Глоссарий: Data Engineering with AWS, 2nd Edition (Gareth Eagar)

Единые слова для всех глав. Правила: навык `book-summary`, раздел «Glossary first».
Колонка «Как пишем»: термин в обратных кавычках = оставляем английским; обычное слово = пишем по-русски.
Названия сервисов AWS (Amazon S3, AWS Glue, Lake Formation, Athena, Redshift, Kinesis, DMS, DataBrew) пишем как в книге, без кавычек. Здесь только понятия.

| English | Как пишем | Не писать | Пояснение |
|---|---|---|---|
| data engineer | дата-инженер | инженер данных, датаинженер | Строит и поддерживает системы данных |
| data pipeline | `pipeline` | пайплайн | Цепочка шагов, которая двигает и меняет данные |
| data lake | `data lake` | озеро данных, дейталейк | Хранилище файлов любого формата, обычно в объектном хранилище |
| data lakehouse | `lakehouse` | озерохранилище | Озеро данных плюс возможности хранилища |
| transactional data lake | `transactional data lake` | транзакционное озеро данных | Озеро с ACID-таблицами (Hudi, Iceberg, Delta Lake, Lake Formation governed tables) |
| data warehouse | хранилище данных (`data warehouse`) | склад данных | Система для аналитики, например Redshift |
| data mart | `data mart` | витрина данных | Часть хранилища для одной бизнес-области |
| data mesh | `data mesh` | сетка данных, меш данных | Подход: домены сами владеют своими data products |
| data product | `data product` | продукт данных, дата-продукт | Набор данных с владельцем, описанием и гарантиями качества |
| data swamp | `data swamp` | болото данных | Озеро, где никто не знает, что лежит в данных |
| data lake zone | `zone` озера | зона озера без пояснения | Слой озера по степени обработки. Названия зон книги оставляем английскими |
| landing zone | `landing zone` | зона приземления, посадочная зона | Зона, куда данные приходят из источника без изменений |
| curated zone | `curated zone` | курируемая зона, вылизанная зона | Зона готовых наборов данных для потребителей |
| data catalog | каталог данных (`data catalog`) | — | Описание наборов данных: схема, владелец, место хранения |
| crawler | `crawler` | краулер, паук | Процесс Glue: смотрит в источник, выводит схему и создаёт таблицу в каталоге |
| schema on read | `schema on read` | — | Схема применяется при чтении, а не при записи |
| schema evolution | `schema evolution` | эволюция схемы | Изменение схемы таблицы со временем |
| data governance | `data governance` | — | Правила: кто и как работает с данными |
| data steward | `data steward` | стюард данных, управляющий данными | Роль, отвечающая за качество и описание набора данных |
| data lineage | `lineage` | линидж | Путь данных от источника до отчёта |
| data profiling | `data profiling` | профайлинг | Сбор статистики по набору данных |
| data consumer | `data consumer` | консьюмер данных | Человек или система, которые используют данные: аналитик, ML, BI |
| data producer | `data producer` | продюсер данных | Тот, кто создаёт или публикует данные |
| ad hoc query | `ad hoc`-запрос | адхок-запрос | Разовый запрос аналитика без заранее готового отчёта |
| self-service | `self-service` | самообслуживание | Потребитель сам находит и берёт данные без дата-инженера |
| data sharing | `data sharing` | шеринг данных | Доступ к данным другим командам или аккаунтам без копий |
| ingestion | `ingestion` | — | Загрузка данных из источника в озеро или хранилище |
| ETL / ELT | `ETL` / `ELT` | — | Преобразование до или после загрузки в приёмник |
| batch / streaming | пакетная / потоковая обработка (`batch` / `streaming`) | батч-обработка, стриминговая обработка | Данные порциями или непрерывно |
| change data capture | `CDC` (`change data capture`) | захват изменений | Передача изменений из базы-источника по журналу |
| job bookmark | `job bookmark` | закладка задачи | Функция Glue: помнит, какие данные job уже обработал |
| orchestration | `orchestration` | оркестровка | Запуск и порядок шагов `pipeline` |
| workflow | `workflow` (в Glue и Step Functions) | — | Цепочка job и триггеров. Общее слово «процесс» можно |
| DAG | `DAG` | — | Граф шагов без циклов, как в Airflow |
| serverless | `serverless` | бессерверный | Сервис без управления серверами |
| object storage | объектное хранилище (`object storage`) | — | Хранилище объектов, например S3 |
| columnar storage | колоночное хранение (`columnar`) | столбцовое хранение | Значения одного столбца лежат вместе |
| partition | `partition` | — | Часть данных в своей папке или области. В Redshift: распределение по узлам |
| sort key / distribution key | `sort key` / `distribution key` | — | Ключи таблицы Redshift: порядок строк и их размещение по узлам |
| MPP | `MPP` (`massively parallel processing`) | — | Запрос делится между многими узлами |
| denormalization | денормализация | — | Данные из нескольких таблиц в одной широкой |
| star schema | `star schema` | звёздная схема | Таблица фактов и таблицы измерений |
| fact table / dimension table | `fact table` / `dimension table` | таблица фактов, таблица измерений | Числа событий и их описание |
| materialized view | `materialized view` | материализованное представление | Результат запроса, сохранённый на диске |
| federated query | `federated query` | федеративный запрос | Запрос к другой системе без переноса данных |
| ACID | `ACID` | — | Атомарность, согласованность, изоляция, долговечность |
| upsert | `upsert` | апсерт | Вставка новой строки или обновление существующей |
| time travel | `time travel` | путешествие во времени | Чтение таблицы на момент в прошлом |
| compaction | `compaction` | уплотнение | Слияние мелких файлов в крупные |
| snapshot | snapshot | снапшот | Состояние таблицы на момент времени |
| vacuum | `vacuum` | — | Команда: очистить старые файлы или перераспределить место |
| hot / cold data | `hot` / `cold` data | горячие данные, холодные данные | Часто и редко используемые данные |
| PII | `PII` | — | Персональные данные |
| tag-based access control | управление доступом по тегам (`LF-tags`) | — | Права назначаются через теги Lake Formation |
| data scientist | дата-сайентист | специалист по данным, датасайентист | Строит модели машинного обучения и прогнозы |
| data analyst | дата-аналитик | — | Анализирует готовые данные, чтобы понять текущее состояние бизнеса |
| root user | `root user` | корневой пользователь | Первая учётная запись аккаунта AWS, нужна для редких задач |
| IAM | IAM (Identity and Access Management) | — | Сервис AWS для пользователей и прав |
| MFA | `MFA` | — | Многофакторная аутентификация |
| sandbox account | `sandbox`-аккаунт | — | Изолированный аккаунт для экспериментов |
| least privilege | принцип наименьших привилегий | — | Пользователь получает только нужные права |
| Chief Data Officer | директор по данным (`Chief Data Officer`, CDO) | — | Руководитель направления данных |
| data product manager | `data product manager` | — | Отвечает за `data product` в `data mesh` |
| OLTP / OLAP | `OLTP` / `OLAP` | — | OLTP: частые мелкие записи и чтения. OLAP: отчёты по большим объёмам |
| enterprise data warehouse (EDW) | корпоративное хранилище данных (`EDW`) | корпоративный склад данных | Центральное хранилище очищенных, согласованных данных |
| snowflake schema | `snowflake schema` | схема снежинка | Нормализованные измерения в виде иерархии таблиц |
| shared-nothing | `shared-nothing` | — | У каждого узла свои процессор, память и диски |
| leader node / compute node | `leader node` / `compute node` | ведущий узел, вычислительный узел | Узлы Redshift: координатор и исполнители |
| row-oriented / column-oriented | строковое / колоночное хранение | столбцовое | Как значения лежат на диске |
| Hadoop / HDFS | Hadoop / `HDFS` | — | Фреймворк для кластеров и его распределённая файловая система |
| table format | формат таблиц (`table format`) | — | Delta Lake, Hudi, Iceberg: слой над файлами в озере |
| landing / clean / curated zone | `landing zone` / `clean zone` / `curated zone` | — | Зоны озера по степени обработки |
| technical / business catalog | технический / бизнес-каталог | — | Файлы к таблицам / владелец, описание, поиск |
| clean zone | `clean zone` | чистая зона | Зона озера для файлов после первой обработки и оптимизации |
| Change Data Capture log | журнал изменений (`CDC`) | — | Файл DMS со столбцом Op: I, U, D |
| buffer (Firehose) | буфер | — | Firehose копит записи до лимита размера или времени |
| tumbling window | `tumbling window` | кувыркающееся окно | Окно фиксированной длины без перекрытия |
| state machine | `state machine` | конечный автомат без пояснения | Описание процесса Step Functions на JSON (ASL) |
| layer (Lambda) | слой Lambda (`Lambda layer`) | — | ZIP с дополнительным кодом для функции |
| DPU | `DPU` | — | Data Processing Unit: единица мощности задания Glue |
| edge computing | `edge computing` | — | Вычисления ближе к пользователю, вне ядра облака |
| data quality | качество данных | — | Точность, полнота, согласованность, актуальность |
| anonymization | анонимизация | — | Необратимое удаление персональных данных |
| pseudonymization | псевдонимизация | — | Замена PII с возможностью вернуть значения |
| tokenization | `tokenization` | токенизация | Замена PII случайными токенами, пары хранятся в vault |
| encryption in transit / at rest | шифрование при передаче / при хранении | — | TLS между системами / данные на диске |
| authentication / authorization | аутентификация / авторизация | — | Кто вы / что вам можно |
| federated identity | `federated identity` | федеративная идентичность | Пользователя проверяет другая система |
| business catalog | бизнес-каталог | — | Каталог для поиска наборов людьми |
| technical catalog | технический каталог | — | Схемы и пути для движков (Glue Data Catalog) |
| IAM role / user / policy | IAM-роль / IAM-пользователь / IAM-политика | — | Сущности IAM |
| pass-through | `pass-through` | — | Право IAMAllowedPrincipals: Lake Formation не проверяет права |
| DQDL | DQDL | — | Язык правил Glue Data Quality |
| whiteboarding | сессия у доски (`whiteboarding`) | вайтбординг, вайтборд-сессия | Встреча, где команда рисует схему pipeline на доске |
| data standardization | стандартизация данных | — | Единые имена, типы и форматы колонок из разных источников |
| data owner | владелец данных | — | Бизнес-руководитель, который решает, можно ли использовать данные |
| executive sponsor | спонсор проекта | — | Руководитель высокого уровня, который поддерживает проект |
| BI tool | `BI`-инструмент | — | Программа для дашбордов и визуализаций, например Tableau |
| five Vs | пять V (`variety`, `volume`, `velocity`, `veracity`, `value`) | — | Пять характеристик источника данных |
| structured / semi-structured / unstructured data | структурированные / полуструктурированные / неструктурированные данные | — | Три типа данных по жёсткости схемы |
| schema | `schema` | — | Описание столбцов и их типов |
| replication instance | `replication instance` | — | Управляемый EC2 в DMS, который читает источник и пишет в приёмник |
| full load | полная загрузка (`full load`) | — | Режим DMS: копия всех таблиц |
| read replica | реплика для чтения (`read replica`) | — | Копия базы для чтения, без нагрузки на основную |
| shard | `shard` | — | Единица пропускной способности потока Kinesis |
| at-least-once / exactly-once | `at-least-once` / `exactly-once` | — | Гарантии доставки: минимум раз / ровно раз |
| Snowball | Snowball | — | Физическое устройство AWS для переноса больших объёмов данных |
| Apache Parquet | Parquet | — | Колоночный формат файлов с метаданными и сжатием |
| Hive partitioning | `partitioning` (в стиле Hive) | — | Папки `year=2020/` по значению столбца |
| data cleansing | очистка данных | клинсинг, зачистка | Исправление пропусков, дублей, типов и форматов |
| tokenization / hashing | `tokenization` / хеширование | токенизация | Замена PII на токен или хеш |
| normalization | нормализация | — | Данные разложены по узким таблицам со связями по ключам |
| data enrichment | обогащение данных | энричмент | Добавление данных извне или из других частей компании |
| pre-aggregation | предагрегация | — | Заранее посчитанные суммы и счётчики в новых таблицах |
| open table format (OTF) | `open table format` (`OTF`) | — | Iceberg, Hudi, Delta Lake: метаданные и порядок файлов дают ACID на объектном хранилище. Без слова open пишем «формат таблиц» |
| metadata (file) | метаданные | — | Схема, min/max и число строк внутри файла Parquet |
| data democratization | `data democratization` | демократизация данных | Данные доступны всё большему кругу людей быстро и недорого |
| data gravity | `data gravity` | гравитация данных | Чем больше набор данных, тем больше он притягивает пользователей и приложений и тем труднее его переносить |
| business user | бизнес-пользователь | — | Сотрудник, который использует данные для решений в своей работе |
| dashboard | дашборд | `dashboard`, панель | Страница с графиками и цифрами |
| labeled data | размеченные данные | лейблированные данные | Данные с уже известным правильным ответом |
| labeling | разметка | лейблинг | Присвоение данным правильных ответов |
| bias | смещение | bias, предвзятость | Перекос в данных, из-за которого модель ошибается для части людей |
| recipe | `recipe` | — | Набор шагов преобразования в Glue DataBrew |
| join | `join` | — | Соединение двух таблиц по ключу |
| capital case | заглавная первая буква | — | Каждое слово с большой буквы, остальное маленькими |
| slice | `slice` | слайс | Часть compute node со своей памятью и диском. Работает как отдельный исполнитель |
| Zone Maps | `Zone Maps` | карты зон | Минимум и максимум столбца для каждого блока 1 MB. Помогают пропускать блоки |
| distribution style | стиль распределения (`EVEN`, `KEY`, `ALL`, `AUTO`) | — | Как строки таблицы раскладываются по slices |
| data skew | `data skew` | перекос данных | Одни slices получают заметно больше строк, чем другие |
| external table | `external table` | — | Таблица в Redshift, которая указывает на данные в S3 через Glue Data Catalog |
| Redshift Spectrum | Redshift Spectrum | — | Движок Redshift, который читает файлы в S3 |
| Redshift Managed Storage | `RMS` (Redshift Managed Storage) | — | Хранилище RA3: локальный SSD плюс S3, данные двигаются сами |
| RPU | `RPU` (Redshift Processing Unit) | — | Единица мощности Redshift Serverless |
| storage class | класс хранения S3 | тип хранения | Standard, Infrequent Access, Glacier и другие |
| lifecycle rule | `lifecycle rule` | правило жизненного цикла | Правило S3: переносить или удалять объекты по возрасту |
| staging table | `staging table` | промежуточная таблица | Временная таблица для загрузки и слияния данных |
| dynamic data masking | `dynamic data masking` (`DDM`) | динамическое маскирование | Значения скрываются в момент запроса, в таблице лежат полные |
| zero-ETL | `zero-ETL` | — | Автоматическая репликация данных Aurora в Redshift без своего `pipeline` |
| elastic resize | `elastic resize` | эластичное изменение размера | Быстрое добавление или удаление узлов кластера |
| OLAP / OLTP | `OLAP` / `OLTP` | — | Аналитические запросы и транзакционные запросы |
| anti-pattern | `anti-pattern` | антипаттерн | Привычный, но вредный способ использования системы |
| warm data | `warm` data | тёплые данные | Данные, которые читают по запросу, не ждут миллисекунд |
| directed acyclic graph | `DAG` (граф без циклов) | ориентированный ациклический граф | Связи идут в одну сторону и не возвращаются назад |
| schedule-based / event-based pipeline | запуск по расписанию / `event-driven` pipeline | пайплайн по событию | Запуск по времени или в ответ на событие |
| manifest file | `manifest`-файл | манифест | Список файлов пакета с размером и хешем |
| hard failure / soft failure | жёсткий сбой / мягкий сбой | хард-ошибка, софт-ошибка | Жёсткий не проходит без вмешательства человека, мягкий проходит после повтора |
| upstream / downstream job | `upstream job` / `downstream job` | вышестоящая задача, нижестоящая задача | Задача, от которой зависят, и задачи, которые зависят от неё |
| retry | `retry` | ретрай, повтор без пояснения | Повторный запуск шага после сбоя |
| exponential backoff | `exponential backoff` (`backoff rate`) | экспоненциальная задержка | Пауза между повторами растёт с каждой попыткой |
| state (Step Functions) | `state` (`Task`, `Choice`, `Parallel`, `Pass`, `Wait`) | — | Один шаг `state machine` |
| Airflow Hook / Operator / Sensor / Connection | `Hook`, `Operator`, `Sensor`, `Connection` | хук, сенсор | Понятия Airflow: подключение, шаблон задачи, ожидание события, данные для входа |
| Amazon States Language | `ASL` | — | JSON-язык описания `state machine` |
| triggering criteria | `triggering criteria` | критерии запуска | Условие запуска Glue `workflow`: число событий и время ожидания |
| workgroup | `workgroup` | рабочая группа | Athena: группа запросов с общими лимитами, настройками и историей |
| CTAS | `CTAS` (Create Table As Select) | — | Запрос создаёт таблицу из результата SELECT, например в Parquet |
| view | `view` | — | Виртуальная таблица: запрос, который выполняется при чтении. «Представление» не пишем как термин, но слово в обычном смысле можно |
| bucketing | bucketing | бакетирование | Группировка строк в заданное число корзин по хэшу колонки |
| partition projection | partition projection | проекция партиций | Список `partition` вычисляется по шаблону, без чтения каталога |
| provisioned capacity | provisioned capacity | выделенная ёмкость | Athena: купленная мощность в DPU вместо оплаты за сканирование |
| reuse query results | `reuse query results` | — | Athena v3: повторное использование результата такого же запроса |
| business intelligence (BI) | `BI` | — | Инструмент для отчётов и визуализации данных |
| analysis | `analysis` | анализ (в смысле QuickSight) | Рабочая область автора: sheets и visuals |
| visual | `visual` | визуал | Один график, карта или таблица на sheet |
| sheet | `sheet` | — | Страница analysis с набором visuals |
| SPICE | `SPICE` | — | Встроенное in-memory хранилище и движок расчётов QuickSight |
| direct query | `direct query` | — | Режим: данные берутся из источника при каждом открытии |
| author / reader | автор / читатель | — | Роли пользователей QuickSight |
| KPI | `KPI` | — | Показатель выполнения цели |
| heat map | `heat map` | тепловая карта | Таблица, где значение показано цветом |
| ML Insights | `ML Insights` | — | Автоматические выводы, прогнозы и поиск аномалий в QuickSight |
| autonarrative | `autonarrative` | автонарратив | Текстовое описание visual простыми словами |
| anomaly detection | поиск аномалий (`anomaly detection`) | — | Поиск выбросов в данных |
| Q Topic | `Q Topic` | тема Q | Набор datasets и настроек для вопросов на естественном языке |
| paginated report | `paginated report` | — | PDF-отчёт с заданной вёрсткой страниц |
| machine learning | `ML` (машинное обучение) | — | Обучение модели на данных |
| artificial intelligence | `AI` | — | Машины для задач, где нужен человеческий интеллект |
| foundation model | `foundation model` | базовая модель, фундаментальная модель | Большая модель, на которой строят другие решения |
| large language model | `LLM` | большая языковая модель | Модель, которая понимает и пишет текст |
| hallucination | `hallucination` | галлюцинация | LLM выдумывает ответ |
| prompt | `prompt` | промпт | Запрос к модели |
| fine-tuning | `fine-tuning` | дообучение | Подгонка готовой модели под свои данные |
| hyperparameter tuning | `hyperparameter tuning` | — | Перебор параметров алгоритма |
| endpoint | `endpoint` | — | Адрес модели для запросов в реальном времени |
| batch transform | `batch transform` | — | Предсказания для целого набора данных в S3 |
| sentiment | тональность (`sentiment`) | сентимент | Позитивный, негативный, смешанный или нейтральный текст |
| entity | сущность (`entity`) | — | Имя, место, организация, дата в тексте |
| time series | временной ряд | — | Значения по времени |
| notebook | `notebook` | — | Интерактивная среда для кода |
| copy-on-write | `copy-on-write` (`COW`) | копирование при записи | Изменённые файлы переписываются целиком |
| merge-on-read | `merge-on-read` (`MOR`) | слияние при чтении | Изменения лежат отдельно и склеиваются при чтении |
| delete file | `delete file` | — | Маленький файл с записями, которые надо игнорировать |
| manifest / manifest list | `manifest` / `manifest list` | манифест | Файлы метаданных Iceberg |
| metadata.json | `metadata.json` | — | Главный файл метаданных Iceberg, новый на каждый commit |
| Z Ordering | `Z Ordering` | Z-упорядочивание | Сортировка файлов Delta Lake сразу по нескольким столбцам |
| shallow clone | `shallow clone` | поверхностная копия | Клон таблицы Delta Lake, который ссылается на файлы источника |
| Change Data Feed | `Change Data Feed` (`CDF`) | — | Журнал изменений таблицы Delta Lake |
| record key | `record key` | — | Часть primary key в Hudi |
| file group / file slice | `file group` / `file slice` | — | Раскладка файлов таблицы Hudi |
| record-level index | `record-level index` | — | Индекс Hudi: запись -> файл |
| commit | commit | — | Операция, которая изменила таблицу |
| data product owner | `data product owner` | владелец продукта данных | Роль в домене: отвечает за создание и качество data product |
| data platform owner | `data platform owner` | владелец платформы данных (как термин) | Роль в центральной команде: roadmap платформы |
| federated computational governance | `federated computational governance` | федеративное вычислительное управление | Общая группа задаёт правила, автоматика проверяет |
| SLA | SLA | — | Соглашение о качестве и сроках обновления данных |
| business glossary | `business glossary` | бизнес-глоссарий | Словарь единых бизнес-терминов для метаданных (DataZone) |
| metadata form | `metadata form` | — | Форма с обязательными полями метаданных (DataZone) |
| managed asset / unmanaged asset | `managed asset` / `unmanaged asset` | управляемый актив | Актив DataZone с правами через Lake Formation или без них |
| query federation | `query federation` | федерация запросов | Запрос к чужой системе без копирования данных (Athena, Starburst) |
| business data catalog | `business data catalog` | — | Каталог с бизнес-метаданными для поиска data products |
| data platform | платформа данных | — | Система, где команды загружают, обрабатывают, каталогизируют и обменивают данные |
| MVP / MLP | `MVP` | — | Минимально жизнеспособный продукт: рабочая платформа с нужными функциями |
| DataOps | `DataOps` | — | Agile-подход к платформам и data product на идеях DevOps |
| observability | `observability` | наблюдаемость | Дашборды, алерты и логи, чтобы видеть состояние системы и причины сбоев |
| Infrastructure as Code | `IaC` | — | Инфраструктура, описанная кодом и хранящаяся в репозитории |
| CI/CD | `CI/CD` | — | Автоматическая сборка, проверка и выкладка изменений |
| SDLF | `SDLF` | — | Serverless Data Lake Framework: open source проект AWS Professional Services |
| source control management | система контроля версий (`SCM`) | — | Хранит каждую версию файлов, например Git |
| build or buy | собрать или купить | — | Выбор: своя платформа из сервисов или платформа вендора |
| environment (dev, test/QA, production) | окружение | — | Копия инфраструктуры для разработки, тестов или работы. Обычно отдельный аккаунт AWS. «Среда» — только среда выполнения (Lambda, Spark, MWAA) |
| message queue | очередь (SQS) | — | Сообщения ждут, пока их заберёт обработчик |
| in flight | сообщения «в полёте» (`in flight`) | — | Сообщения, которые уже взяты из очереди, но ещё не удалены |
| visibility timeout | `visibility timeout` | — | Время, после которого неудалённое сообщение снова видно в очереди |
| mouthful of files | «горсть» файлов (`mouthful`) | — | Термин Netflix: пачка файлов нужного размера для одного Spark job |
| data story | `data story` | — | Термин Spotify: одна статистика пользователя, например top artist |
| FinOps | `FinOps` | — | Команда, которая вместе с финансами и бизнесом управляет расходами на IT |
| multi-cloud | `multi-cloud` | — | Использование нескольких облачных провайдеров |
| data platform engineer | инженер платформы данных | — | Строит центральную платформу и каталог, но не пишет ETL домена |
| generative BI | генеративный BI (`generative BI`) | — | BI с запросами и историями на естественном языке |
