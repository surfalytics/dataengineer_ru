# Глоссарий: Trino: The Definitive Guide, 2nd Edition (Fuller, Moser, Traverso)

Единые слова для всех глав. Правила: навык `book-summary`, раздел «Glossary first».
Колонка «Как пишем»: термин в обратных кавычках = оставляем английским; обычное слово = пишем по-русски. Названия продуктов (Trino, Hive, Iceberg, Delta Lake, Hudi, Starburst, Kubernetes, Ranger) не трогаем. Написание в коде, SQL, именах свойств и конфигов сохраняем.

| English | Как пишем | Не писать | Пояснение |
|---|---|---|---|
| PrestoSQL / PrestoDB | PrestoSQL, PrestoDB | — | Историческая ветка Trino и ветка Facebook. Названия, не переводим. |
| distributed SQL query engine | распределённый движок SQL-запросов (`query engine`) | движок запросов без «распределённый» | Trino только читает и считает, свои данные не хранит. |
| query federation | `query federation` | федерация запросов | Один запрос читает несколько систем и соединяет их данные. |
| federated query | `federated query` | федеративный запрос | Запрос, который трогает несколько источников. |
| data virtualization | `data virtualization` | виртуализация данных | Доступ к данным через один слой без копирования. |
| data lakehouse | `lakehouse` | озерохранилище | Данные в объектном хранилище плюс табличный формат. Как в других конспектах. |
| ad hoc query | `ad hoc` запрос | адхок | Разовый запрос аналитика, не из регулярного `pipeline`. |
| coordinator | `coordinator` | координатор | Узел, который принимает запрос, строит план и раздаёт работу. |
| worker | `worker` | воркер, рабочий узел | Узел, который выполняет `task` и читает данные. |
| node | узел (`node`) | нода | Один сервер Trino: `coordinator` или `worker`. |
| cluster | `cluster` | кластер | Один `coordinator` и много `worker`. |
| discovery service | `discovery service` | сервис обнаружения | Через него `worker` находят `coordinator`. |
| connector | `connector` | коннектор, соединитель | Модуль, который подключает Trino к источнику данных. |
| catalog | `catalog` | каталог данных | Настроенный экземпляр `connector` с именем. Первый уровень имени `catalog.schema.table`. |
| schema | `schema` | схема без пояснения | В Trino это второй уровень имени: группа таблиц. Не то же, что столбцы таблицы. |
| catalog properties | свойства `catalog` (`catalog properties`) | — | Файл в `etc/catalog`, где задан `connector` и его настройки. |
| SPI | `SPI` (service provider interface) | — | Интерфейс, через который пишут `connector` и другие плагины. |
| Hive connector | `Hive connector` | коннектор Hive | Читает файлы в объектном хранилище или HDFS по метаданным `Hive Metastore`. Не требует Hive. |
| Hive Metastore | `Hive Metastore` (`HMS`) | метахранилище Hive | Сервис, где лежат схемы и расположение таблиц. |
| external table | `external table` | внешняя таблица | Таблица, данные которой лежат вне Trino. `DROP` не удаляет файлы. |
| managed table | `managed table` | управляемая таблица | Trino управляет и метаданными, и файлами. |
| query plan | план запроса (`query plan`) | план исполнения | Дерево шагов, как запрос будет выполнен. |
| cost-based optimizer | `cost-based optimizer` (`CBO`) | оптимизатор по стоимости | Выбирает план по оценке стоимости из статистики таблиц. |
| table statistics | статистика таблиц | — | Число строк, уникальные значения, размеры. Собирается командой `ANALYZE`. |
| stage | `stage` | стадия, этап | Часть плана, которая выполняется на нескольких `worker`. |
| task | `task` | задача | Работа одного `stage` на одном `worker`. |
| split | `split` | сплит | Порция данных, которую читает один `task`. |
| driver | `driver` | драйвер | Цепочка `operator` внутри `task`. Не JDBC-драйвер. |
| operator | `operator` | оператор (кириллицей) | Один шаг вычисления: сканирование, фильтр, соединение. |
| exchange | `exchange` | обмен | Передача данных между `stage` по сети. |
| predicate pushdown | `predicate pushdown` | проталкивание предикатов | Фильтр выполняет источник, а не Trino. |
| dynamic filtering | `dynamic filtering` | динамическая фильтрация | Значения из одной стороны `join` отсекают чтение другой стороны. |
| fault-tolerant execution | `fault-tolerant execution` (`FTE`) | отказоустойчивое выполнение | Запрос переживает отказ `worker`: части повторяются. |
| exchange manager | `exchange manager` | менеджер обмена | Хранит промежуточные данные для `FTE` во внешнем хранилище. |
| resource group | `resource group` | группа ресурсов | Правило, которое ограничивает запросы по памяти, числу и очереди. |
| session property | `session property` | свойство сессии | Настройка, которую меняют `SET SESSION` для одного соединения. |
| spill to disk | `spill to disk` | сброс на диск | Промежуточные данные уходят на диск, когда не хватает памяти. |
| data skew | `data skew` | перекос данных | Одна часть данных намного больше других. |
| partition | `partition` | партиция, раздел | Часть таблицы по значению столбца, в Hive это папка `col=value`. |
| partitioning | `partitioning` | партиционирование, партицирование | Разбиение таблицы на `partition`. |
| bucketing | `bucketing` | бакетирование | Разбиение по хешу столбца на фиксированное число файлов. |
| view | представление (`view`) | вью | Сохранённый запрос под именем. |
| materialized view | `materialized view` | материализованное представление | `View` с сохранённым результатом. Как в других конспектах. |
| CTAS | `CTAS` (`CREATE TABLE AS SELECT`) | — | Создаёт таблицу из результата запроса. |
| table function | `table function` | табличная функция | Функция, которая возвращает таблицу и стоит в `FROM`. |
| window function | оконная функция (`window function`) | — | Считает по окну строк, не сжимая строки. |
| prepared statement | `prepared statement` | подготовленное выражение | Запрос с параметрами, который разбирается один раз. |
| time travel | `time travel` | путешествие во времени | Чтение таблицы на момент в прошлом (Iceberg, Delta Lake). |
| schema evolution | `schema evolution` | эволюция схемы | Изменение столбцов таблицы без перезаписи данных. |
| snapshot | `snapshot` | снапшот | Версия таблицы Iceberg на момент фиксации. |
| access control | управление доступом (`access control`) | контроль доступа | Кто какие операции делает. |
| system access control | `system access control` | системный контроль доступа | Правила на уровне всего Trino, не одного `catalog`. |
| file-based access control | `file-based access control` | — | Правила доступа в JSON-файле. |
| role-based access control | `RBAC` (`role-based access control`) | — | Права выдают ролям, роли выдают людям. |
| row filter / column mask | `row filter`, `column mask` | фильтр строк, маска столбца | Правила, которые скрывают строки или значения в столбцах. |
| authentication | аутентификация | — | Проверка, кто пришёл. |
| authorization | авторизация | — | Проверка, что ему можно. |
| impersonation | `impersonation` | имперсонация | Запрос к источнику от имени конечного пользователя. |
| TLS / keystore / truststore | `TLS`, `keystore`, `truststore` | — | Шифрование и файлы с ключами и сертификатами. |
| JDBC | `JDBC` | — | Стандарт подключения клиентов. Также имя `connector` для СУБД. |
| data warehouse | `data warehouse` | склад данных, хранилище данных | Большая база для аналитики, данные грузят через `ETL`. |
| data lake | `data lake` | озеро данных | Большое объектное хранилище, куда сбрасывают файлы без плана доступа. |
| ETL | `ETL` | — | Извлечение, преобразование, загрузка. |
| OLAP / OLTP | `OLAP`, `OLTP` | — | Аналитические запросы / частые мелкие транзакции. |
| semantic layer | `semantic layer` | семантический слой | Единый слой понятных таблиц поверх источников. |
| SQL-on-Anything | `SQL-on-Anything` | — | Один SQL поверх любых источников. |
| RDBMS | РСУБД (`RDBMS`) | — | Реляционная база данных. |
| installation directory | каталог установки | — | Папка, куда распакован архив сервера. |
| launcher | `launcher` | лаунчер | Скрипт `bin/launcher`: start, stop, restart, status, run. |
| JVM | `JVM` | — | Java Virtual Machine, среда для запуска Trino. |
| fully qualified name | полное имя (`catalog.schema.table`) | — | Имя таблицы с `catalog` и `schema`. |
| Trino CLI | `Trino CLI` (`CLI`) | консольный клиент | Терминальная оболочка для SQL. |
| JDBC driver | `JDBC`-драйвер | — | Драйвер для Java-приложений. Не путать с `driver` внутри `task`. |
| ODBC | `ODBC` | — | Стандартный API для C-приложений и BI-инструментов. Открытого драйвера нет. |
| Web UI | `Web UI` | веб-интерфейс | Страница сервера с запросами и нагрузкой. |
| client library | клиентская библиотека | — | Пакет для языка (Python, Go) для работы с Trino. |
| classpath | `classpath` | — | Список JAR, которые видит Java-приложение. |
| ANSI SQL | `ANSI SQL` | — | Стандарт SQL, которому следует Trino. |
| distributed query plan | распределённый план запроса | — | План, разбитый на `stage`. |
| plan fragment | фрагмент плана (`plan fragment`) | — | Часть плана; при выполнении это `stage`. |
| page | `page` | — | Порция строк в столбцовом формате, которую `operator` передают друг другу. |
| output buffer | выходной буфер (`output buffer`) | — | Куда `task` кладёт готовые `page`. |
| pipeline | `pipeline` | конвейер | Цепочка `operator` внутри `driver`. |
| optimization rule | правило оптимизации | — | Правило, которое делает план быстрее. |
| implementation rule | правило реализации | — | Правило, без которого план нельзя выполнить. |
| cross join | `cross join` | перекрёстное соединение, декартово произведение | Все пары строк двух таблиц. |
| hash join | `hash join` | — | Соединение через хеш-таблицу. |
| build side / probe side | `build side`, `probe side` | — | Сторона, из которой строят хеш-таблицу / сторона, которая в ней ищет. |
| broadcast join | `broadcast join` | — | Копия `build side` идёт на каждый `worker`. |
| distributed join | `distributed join` | — | Обе стороны делятся по хешу ключа между `worker`. |
| join enumeration | перебор порядка `join` (`join enumeration`) | — | Поиск лучшего порядка соединений. |
| cost | стоимость (`cost`) | — | CPU, память и сеть вместе. |
| TopN | `TopN` | — | Узел плана: `ORDER BY` + `LIMIT` в куче. |
| partial aggregation | частичная агрегация (`partial aggregation`) | — | Агрегация до соединения; итог считает `final aggregation`. |
| decorrelation | декорреляция подзапроса (`decorrelation`) | — | Замена коррелированного подзапроса на `join`. |
| semi-join | `semi-join` | — | `IN (подзапрос)` как соединение. |
| analyzer | `analyzer` | анализатор | Находит таблицы и столбцы запроса и проверяет их. |
| ANALYZE | `ANALYZE` | — | Команда сбора статистики. |
| SHOW STATS | `SHOW STATS` | — | Команда показа статистики. |
| heartbeat | `heartbeat` | — | Периодический сигнал `worker` в `discovery service`. |
| heap | `heap` (память кучи) | хип | Память JVM, максимум задаёт `-Xmx`. |
| Helm chart | `Helm chart` | — | Пакет для установки Trino в Kubernetes. |
| RPM | RPM | — | Пакет для Linux. После версии 470 в Maven Central не публикуется. |
| query pushdown | `query pushdown` | проталкивание запросов | Часть запроса выполняет источник. Родственный термин: `predicate pushdown`. |
| query pass-through | `query pass-through` | сквозной запрос | `Table function`: родной запрос источника внутри SQL Trino. |
| HDFS | `HDFS` | — | Распределённая файловая система Hadoop. |
| MapReduce | `MapReduce` | — | Модель распределённых вычислений Hadoop. |
| Hive-style table format | `Hive-style` раскладка таблицы | — | Таблица как папка с файлами, `partition` как вложенные папки `col=value`. |
| managed / external table | `managed table` / `external table` | управляемая / внешняя таблица | Уже в общем глоссарии. |
| dynamic partitioning | `dynamic partitioning` | динамическое партиционирование | Trino создаёт папку `partition`, когда видит новое значение. |
| black hole connector | `black hole connector` | — | Принимает данные и ничего не пишет. |
| memory connector | `memory connector` | — | Временные таблицы в памяти кластера. |
| JMX connector | `JMX connector` | — | Метрики JVM как таблицы. |
| ACID | `ACID` | — | Транзакционные гарантии. |
| key-value store | `key-value store` | хранилище ключ-значение | Хранилище, где записи достают по уникальному ключу. |
| wide column store | `wide column` хранилище | — | Тип NoSQL (Cassandra). |
| tablet / tablet server | `tablet`, `tablet server` | — | Часть таблицы Accumulo и сервер, который её отдаёт. |
| row ID | `row ID` | — | Часть ключа Accumulo. |
| topic | `topic` | топик | Поток сообщений в Kafka. |
| shard | `shard` | шард, осколок | Часть index Elasticsearch на узле. |
| full-text search | `full-text search` | — | Полнотекстовый поиск. |
| ELT | `ELT` | — | ETL, где преобразование идёт после загрузки. |
| watermark | `watermark` | водяной знак | Метка последней загруженной строки. |
| information schema | `information_schema` | информационная схема | Стандартный набор представлений о метаданных в каждом `catalog`. |
| system catalog | `catalog` `system` | системный каталог | Служебный `catalog` с данными о работе Trino. |
| table property / column property | свойства таблицы, свойства столбца | — | Параметры в `WITH`, например `format`. |
| scalar subquery | скалярный подзапрос | — | Подзапрос с одним значением. |
| correlated subquery | коррелированный подзапрос | — | Ссылается на столбцы внешнего запроса. |
| set operations | операции над множествами | — | `UNION`, `INTERSECT`, `EXCEPT`. |
| type casting | приведение типа | — | `CAST` и `try_cast`. |
| GROUPING SETS / ROLLUP / CUBE | `GROUPING SETS`, `ROLLUP`, `CUBE` | — | Агрегаты по нескольким наборам столбцов. |
| scalar function | скалярная функция (`scalar function`) | — | Берёт значения одной строки и возвращает одно значение. |
| aggregate function | агрегатная функция (`aggregate function`) | — | Сжимает набор строк в одно значение. |
| lambda expression | `lambda`-выражение | лямбда-выражение | Короткая функция `x -> x + 1` для массивов. |
| UNNEST | `UNNEST` | — | Раскрывает массив или `map` в строки. |
| HyperLogLog | `HyperLogLog` (`HLL`) | — | Алгоритм и тип данных для приближённого числа уникальных значений. |
| approximate aggregate | приближённая агрегация | — | `approx_distinct`, `approx_percentile`: быстрее и дешевле точных. |
| three-valued logic | трёхзначная логика | — | `TRUE`, `FALSE`, `NULL`. |
| principal | `principal` | принципал | Учётная запись, под которой клиент прошёл аутентификацию. Отделён от пользователя запросов. |
| LDAP | `LDAP` (Lightweight Directory Access Protocol) | — | Протокол доступа к каталогу учётных записей. Trino использует операцию `bind`. |
| password authenticator | `password authenticator` | — | Компонент `coordinator`, который проверяет имя и пароль. |
| shared secret | общий секрет (`shared secret`) | — | Одна строка во всех узлах, чтобы они проверяли друг друга. |
| certificate authority (CA) | центр сертификации (`CA`) | — | Организация, которая подписывает сертификаты. |
| certificate chain | цепочка сертификатов | — | Корневой, промежуточные и конечный сертификат. |
| mutual TLS | `mutual TLS` | — | Обе стороны предъявляют сертификаты. |
| self-signed certificate | самоподписанный сертификат | — | Подписан собственным ключом. |
| Kerberos / keytab / KDC | Kerberos, `keytab`, `KDC` | — | Протокол, файл ключей и центр выдачи ключей. |
| service user | служебный пользователь | сервисный пользователь | Учётная запись, под которой `connector` входит в источник. |
| role | роль | — | Набор прав, который выдают пользователям. |
| business intelligence | `BI` (`business intelligence`) | бизнес-аналитика | Инструменты отчётов и дашбордов. |
| dashboard | дашборд | приборная панель | Страница с несколькими графиками и таблицами. |
| serverless | `serverless` | безсерверный, бессерверный | Нет серверов под управлением пользователя; платят за запросы. |
| storage caching | кэш хранилища (`storage caching`) | — | Кэш данных объектного хранилища на `worker`. |
| orchestration | оркестрация | — | Расписание и порядок шагов `pipeline`. |
| plug-in | плагин | — | Модуль, который расширяет Trino через `SPI`. |
| event listener | `event listener` | слушатель событий | Плагин, который получает события о запросах. |
| wall time | `wall time` | — | Реальное время от начала до конца, в отличие от `CPU time`. |
| CPU time | `CPU time` | — | Сумма процессорного времени всех потоков, часто больше `wall time`. |
| back pressure | `back pressure` | обратное давление | Клиент или следующий шаг не успевает читать, и запрос ждёт. |
| garbage collection | `GC` (сборка мусора) | — | Очистка памяти в JVM. Долгая пауза `GC` — повод для расследования. |
| selector | селектор (`selector`) | — | Правило, которое отправляет запрос в `resource group`. |
| hard / soft limit | жёсткий / мягкий лимит | — | Жёсткий лимит не пускает запрос, мягкий включает ограничения. |
| workload | нагрузка (`workload`) | — | Набор запросов, который идёт на `cluster`. |
| headroom | запас памяти (`headroom`) | — | Часть `heap`, которую не отдают запросам. |
| thread | поток (`thread`) | — | Поток выполнения внутри `worker`. |
| context switching | переключение контекста | — | Процессор тратит время на смену потоков. |
| load balancer | `load balancer` | балансировщик нагрузки | Распределяет запросы между одинаковыми `cluster`. |
