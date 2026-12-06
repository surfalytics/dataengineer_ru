# Glossary: Practical Data Engineering with Apache Projects

| English | Как пишем | Не писать | Пояснение |
|---|---|---|---|
| data pipeline | `pipeline` | пайплайн | Цепочка шагов, которая двигает и меняет данные |
| data lakehouse | `lakehouse` | озерохранилище, лейкхаус | Хранилище с таблицами поверх файлов в объектном хранилище |
| data lake | `data lake` | озеро данных, дейталейк | Файлы в объектном хранилище без слоя таблиц |
| medallion architecture | `medallion architecture` | медальонная архитектура | Три слоя таблиц: `bronze`, `silver`, `gold` |
| bronze / silver / gold layer | слой `bronze` / `silver` / `gold` | бронзовый, серебряный, золотой слой | Сырые, очищенные и готовые для отчётов данные |
| open table format | открытый формат таблиц | открытый файловый формат | Правила, по которым файлы выглядят как таблица. Здесь это Iceberg |
| catalog | каталог Iceberg | каталог файлов | Хранит указатель на текущие метаданные таблицы |
| REST catalog | `REST catalog` | рест-каталог | Каталог Iceberg с HTTP API |
| object storage | объектное хранилище | объектная база | Здесь это MinIO с S3 API |
| bucket | `bucket` | бакет | Контейнер для объектов в MinIO |
| snapshot | `snapshot` | снапшот | Версия таблицы Iceberg после коммита |
| time travel | `time travel` | путешествие во времени | Чтение таблицы на момент прошлого `snapshot` |
| schema evolution | `schema evolution` | эволюция схемы | Изменение колонок без перезаписи данных |
| partition | `partition` | партиция | Часть данных: в Spark для одного `task`, в Kafka часть `topic`, в Iceberg и ClickHouse часть таблицы на диске |
| append / overwrite | `append` / `overwrite` | аппенд, оверрайт | Режимы записи в таблицу: добавить или заменить |
| ingestion | загрузка данных (`ingestion`) | инжест, ингестия | Приём данных из источника в хранилище |
| transformation | преобразование (`transformation`) | трансформация без пояснения | Шаг, который меняет данные. В Spark это ленивый шаг |
| DataFrame | `DataFrame` | датафрейм | Распределённая таблица с именованными колонками |
| Spark job | `Spark job` | джоб, спарк-джоб | Запуск Spark-кода. Здесь запускается из `Airflow` |
| dashboard | дашборд | приборная панель | Страница с графиками в `Superset` |
| dataset (Superset) | `dataset` в `Superset` | — | Таблица или запрос, на которых строят `chart`. Не путать с набором данных |
| DAG | `DAG` | даг | Граф задач в `Airflow` |
| task | `task` | таск | Один шаг `DAG` |
| scheduler | `scheduler` | шедулер | Процесс `Airflow`, который запускает `DAG` по расписанию |
| topic | `topic` | топик | Именованный журнал событий в Kafka |
| producer | `producer` | продюсер | Клиент, который пишет события в `topic` |
| consumer | `consumer` | консьюмер | Клиент, который читает события из `topic` |
| consumer group | `consumer group` | консьюмер-группа | Группа `consumer`, которые делят `partition` |
| offset | `offset` | оффсет | Номер события в `partition` |
| Kafka Connect | `Kafka Connect` | — | Фреймворк для переноса данных в Kafka и из неё |
| connector | коннектор (`connector`) | — | Плагин `Kafka Connect`. Бывает `source connector` и `sink connector` |
| source / sink | `source` / `sink` | сорс, синк | Откуда читаем и куда пишем |
| change data capture | `CDC` (`change data capture`) | захват изменений данных | Чтение изменений из журнала базы, а не запросами к таблицам |
| Debezium | Debezium | дебезиум | Инструмент `CDC` для Postgres. Название продукта |
| write-ahead log | `WAL` (`write-ahead log`) | журнал предзаписи | Журнал Postgres. Debezium читает из него |
| logical decoding | `logical decoding` | логическое декодирование | Способ Postgres отдавать изменения строк из `WAL` |
| replication slot | `replication slot` | слот репликации | Отмечает, до какого места `WAL` прочитан |
| stream | потоковая обработка (`stream`) | стриминг | Работа с событиями по мере прихода |
| real-time | `real-time` | реалтайм | Данные видны почти сразу. Не путать с гарантией задержки |
| exactly-once | `exactly-once` | ровно-один-раз | Гарантия, что событие учтено один раз |
| OLAP | `OLAP` | — | Аналитические запросы по большим таблицам. Для этого книга берёт ClickHouse |
| columnar storage | столбцовое хранение (`columnar storage`) | колоночное хранилище | Данные хранятся по столбцам, а не по строкам |
| MergeTree | `MergeTree` | мёрджтри | Основной движок таблиц ClickHouse |
| materialized view | `materialized view` | материализованное представление | В ClickHouse срабатывает при вставке и пишет в другую таблицу |
| tumbling window | `tumbling window` | кувыркающееся окно, шагающее окно | Окно фиксированной длины без пересечений |
| watermark | `watermark` | вотермарк, водяной знак | Отметка, до какого времени данные считаются пришедшими |
| state | состояние | стейт | Данные, которые оператор Flink помнит между событиями |
| checkpoint | `checkpoint` | чекпоинт, контрольная точка | Сохранённое состояние Flink для восстановления |
| feature | `feature` | фича | Входная колонка для модели. Одно слово на всю книгу |
| feature engineering | `feature engineering` | инжиниринг признаков | Подготовка колонок для модели |
| label | `label` | лейбл | Значение, которое модель учится предсказывать |
| embedding | `embedding` | эмбеддинг | Вектор чисел, который описывает смысл текста |
| vector database | векторная база данных | — | База с поиском по близости векторов. Здесь это `pgvector` |
| similarity search | поиск по близости (`similarity search`) | семантический поиск без пояснения | Поиск ближайших векторов |
| HNSW / IVFFlat | `HNSW` / `IVFFlat` | — | Типы индекса для поиска по векторам в `pgvector` |
| operational system | операционная система | — | Приложение, которое ведёт текущие операции: продажи, CRM, HR. Хранит текущее состояние |
| analytical system | аналитическая система | — | Хранилище для анализа и отчётов по данным за долгий срок |
| data silo | `data silo` | силос данных, изолированные данные | Данные одного отдела, закрытые от остальных |
| ETL | `ETL` | — | Extract, Transform, Load: сначала преобразуем, потом грузим |
| ELT | `ELT` | — | Extract, Load, Transform: сначала грузим, потом преобразуем внутри целевой системы |
| data warehouse | `data warehouse` | склад данных, хранилище данных | Аналитическая база для структурированных данных |
| batch | `batch` | пакетная загрузка, батч | Обработка по расписанию, порциями |
| back pressure | `back pressure` | обратное давление | Приём данных замедляется, когда получатель не успевает |
| serving | выдача данных (`serving`) | — | Последняя фаза цикла: потребители получают данные |
| OneShop | OneShop | — | Учебный интернет-магазин книги |
| ACID | `ACID` | — | Свойства транзакции: атомарность, согласованность, изолированность, долговечность |
| schema on read | `schema on read` | схема при чтении | Структуру применяют при чтении, а не при записи. Так работают `data lake` |
| table format | формат таблиц | табличный формат | Спецификация, которая превращает набор файлов в таблицу. Не путать с форматом файла (Parquet) |
| hidden partitioning | hidden partitioning | скрытая партиция | `Partition` по преобразованию колонки (например `truncate`), без отдельной колонки |
| metadata file | файл метаданных | метафайл | JSON-файл Iceberg: схема, `partition spec`, ссылки на `snapshot` |
| Apache Iceberg | Iceberg | айсберг | Открытый формат таблиц. Название продукта |
| MinIO | MinIO | миньо | Объектное хранилище с S3 API. Название продукта |
| PyIceberg | PyIceberg | — | Python-библиотека для чтения таблиц Iceberg без Spark |
| namespace | `namespace` | пространство имён | Группа таблиц Iceberg, в Spark это база данных |
| lineage | `lineage` | линидж, родословная данных | Путь данных от источника до таблицы |
| JDBC | `JDBC` | — | Способ читать реляционную базу из Spark |
| SparkSession | `SparkSession` | — | Точка входа в Spark |
| least privilege | принцип минимальных прав (`least privilege`) | наименьшие привилегии | Пользователь получает только нужные права |
| overwritePartitions | `overwritePartitions` | — | Метод Iceberg: заменяет только затронутые `partition` |
| denormalization | денормализация | — | Данные справочников копируют в таблицу фактов, чтобы не делать `JOIN` |
| hydrate | загрузить данные в lakehouse | гидратировать | Слово автора для первой загрузки |
| Trino | `Trino` | — | Распределённый движок SQL-запросов. Название продукта, в тексте в backticks как `Spark` |
| Superset | `Superset` | — | Открытое BI-приложение |
| query engine | движок запросов (`query engine`) | — | Читает данные из разных источников, сам их не хранит |
| CTAS | `CTAS` | — | `CREATE TABLE AS SELECT` |
| SQL Lab | `SQL Lab` | — | Редактор запросов в `Superset` |
| chart | `chart` | чарт, диаграмма (кроме типа графика) | Один график |
| KPI | `KPI` | — | Ключевой показатель |
| BI | `BI` | — | Business intelligence |
| conversion rate | конверсия | — | Отношение покупок к просмотрам |
| SQLAlchemy | `SQLAlchemy` | — | Python-библиотека, через неё `Superset` подключается к базам |
| orchestration | оркестрация (`orchestration`) | оркестровка | Запуск шагов `pipeline` в нужном порядке, по расписанию и с контролем |
| Apache Airflow | Airflow | Эйрфлоу | Платформа, где `DAG` описывают кодом, запускают по расписанию и наблюдают |
| executor | `executor` | экзекьютор | Компонент `Airflow`, который решает, как запускать `task` |
| worker | `worker` | воркер | Процесс, который выполняет `task` |
| webserver | `webserver` | вебсервер | Интерфейс `Airflow`: `DAG`, статусы, логи |
| metadata database | база метаданных | метадата-база | Хранит состояние `DAG` и `task` |
| operator | `operator` | — | Шаблон `task`: `PythonOperator`, `BashOperator`, `EmailOperator` |
| sensor | `sensor` | сенсор | Особый `operator`, который ждёт условие |
| XCom | `XCom` | икском | Способ передать маленький результат из одного `task` в другой |
| provider package | `provider package` | провайдер-пакет | Пакет с `operator` для внешней системы, например Trino |
| connection (Airflow) | `connection` | коннекшн | Сохранённые адрес и учётные данные внешней системы |
| DAG run | запуск `DAG` | даг-ран | Один запуск `DAG` на дату |
| Single Message Transform (SMT) | `SMT` | трансформ сообщения | Небольшой шаг в `Kafka Connect`, который правит каждое сообщение |
| broker | `broker` | брокер | Сервер кластера Kafka, хранит события |
| tombstone | `tombstone` | надгробие | Сообщение с ключом и пустым значением: «строку удалили» |
| replica identity | `replica identity` | идентичность реплики | Какие колонки Postgres пишет в `WAL` для старой строки |
| publication | `publication` | публикация | Список таблиц, изменения которых Postgres отдаёт через `logical decoding` |
| event envelope | конверт события | — | Событие Debezium с полями `before`, `after`, `source`, `op` |
| initial snapshot (Debezium) | начальный `snapshot` | — | Первое чтение всей таблицы. Не путать с `snapshot` в Iceberg |
| OpenSearch | OpenSearch | — | Поисковый движок, форк Elasticsearch. Название продукта |
| flash sale | флеш-распродажа (`flash sale`) | — | Короткая распродажа, результат которой нужно видеть сразу |
| Kafka engine | движок `Kafka` | — | Движок таблицы ClickHouse, который читает `topic`. Данные не хранит |
| ReplacingMergeTree | `ReplacingMergeTree` | — | Вариант `MergeTree`: при слиянии оставляет строку с самой новой версией |
| FINAL | `FINAL` | — | Модификатор `SELECT`: схлопнуть версии строк при чтении |
| Streamlit | Streamlit | — | Python-фреймворк для интерактивных приложений. Название продукта |
| ClickHouse | ClickHouse | — | Столбцовая база для аналитики. Название продукта |
| Apache Flink | Flink | флинк | Фреймворк потоковой обработки. Название продукта |
| stateful / stateless processing | обработка с состоянием (`stateful`) / без состояния (`stateless`) | стейтфул, стейтлесс | Помнит ли обработка прошлые события |
| Flink SQL | `Flink SQL` | флинк-SQL | SQL для потоков: запрос работает постоянно |
| JobManager / TaskManager | `JobManager` / `TaskManager` | джобменеджер, таскменеджер | Координатор и рабочий узел Flink |
| task slot | `task slot` | слот задач | Место для параллельной работы внутри `TaskManager` |
| event time / processing time | `event time` / `processing time` | время события (без English) | Время в самом событии и время, когда его обработали |
| enrichment | обогащение (`enrichment`) | обогащение данных без пояснения | Добавление к событию новых полей |
| anomaly detection | поиск аномалий (`anomaly detection`) | детекция аномалий | Поиск событий, которые не похожи на обычные |
| GeoIP | `GeoIP` | гео-айпи | Таблица: префикс IP -> страна и город |
| high availability | `high availability` | высокая доступность без пояснения | Система работает, даже если узел упал |
| Alternating Least Squares | `ALS` (`Alternating Least Squares`) | — | Алгоритм Spark MLlib для рекомендаций. Подбирает скрытые факторы пользователей и товаров |
| collaborative filtering | `collaborative filtering` | коллаборативная фильтрация | Рекомендации по поведению похожих пользователей и по похожим товарам |
| implicit feedback | неявная обратная связь (`implicit feedback`) | неявный фидбэк | Сигналы без оценок: просмотры и покупки |
| latent factors | скрытые факторы (`latent factors`) | латентные факторы | Числа, которые модель сама подбирает для каждого пользователя и товара |
| StringIndexer | `StringIndexer` | — | Класс Spark MLlib: превращает id в числа 0, 1, 2… |
| interaction score | `interaction_score` | — | Вес пары пользователь-товар: просмотры × 1 + покупки × 3 |
| cold start | `cold start` | холодный старт | Пользователь или товар без истории: у модели нет данных для рекомендаций |
| feature version | `feature_version` | — | Версия набора признаков в таблице gold |
| semantic search | поиск по смыслу | семантический поиск без пояснения | Поиск, который находит близкие по смыслу тексты, а не слова. Реализуется как `similarity search` |
| keyword search | поиск по ключевым словам | — | `LIKE` / `ILIKE`: ищет только точные слова |
| dimension | размерность | — | Сколько чисел в векторе. Колонка `vector(384)` и модель должны совпадать |
| cosine distance | `cosine distance` | косинусное расстояние | Расстояние по углу между векторами. Оператор `<=>` |
| cosine similarity | `cosine similarity` | косинусное сходство | Косинус угла: от −1 до 1, 1 — одинаковое направление |
| Euclidean distance | `Euclidean distance` | евклидово расстояние | Длина прямой между точками. Оператор `<->` |
| dot product | `dot product` | — | Скалярное произведение векторов. Оператор `<#>` отдаёт минус произведения |
| pgvector | `pgvector` | — | Расширение Postgres: тип `vector`, операторы расстояния, индексы |
| sentence-transformers | `sentence-transformers` | — | Python-библиотека для embeddings. Модель `all-MiniLM-L6-v2`: 384 числа |
