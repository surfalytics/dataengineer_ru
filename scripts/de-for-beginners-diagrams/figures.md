# Figures

| Глава | Figure | Идея | Наш файл | Статус |
|---|---|---|---|---|
| 0 | — (наш рисунок) | Карта книги: 13 глав в шести блоках | ch00-book-map.png | redrawn (наш, для обзора) |
| 1 | Table 1-1 | Сравнение структурированных, неструктурированных и полуструктурированных данных | ch01-three-types.png | redrawn (как схема, не как таблица) |
| 1 | — (наш рисунок) | Сферы, где данные дают ценность | ch01-industries.png | redrawn (наш, в книге рисунка нет) |
| 1 | — (наш рисунок) | Путь от разрозненных записей к информации (пример NHS) | ch01-data-to-info.png | redrawn (наш, в книге рисунка нет) |
| 2 | Figure 2-1 | Пять стадий жизненного цикла: источники, загрузка, хранение, преобразование, выдача | ch02-lifecycle.png | redrawn |
| 2 | (нет) | Аналогия с нефтезаводом: сырая нефть и сырые данные, очистка, выдача | ch02-refinery.png | redrawn (наш рисунок по тексту) |
| 2 | Figure 2-2 | Уровни доступа hot, cold, archive, delete | ch02-access-tiers.png | redrawn |
| 2 | (нет) | Upstream и downstream stakeholders и вопросы к ним | ch02-stakeholders.png | redrawn (наш рисунок по тексту) |
| 2 | Figure 2-3 | Таблица сотрудников и таблица метаданных о её столбцах | — | skipped: показана текстом и запросом к `information_schema` в практике |
| 3 | Figure 3-1: SQL commands | Четыре группы команд SQL: DDL, DML, DCL, TCL | ch03-sql-commands.png | redrawn |
| 3 | Figure 3-2: ACID properties | Четыре свойства ACID | ch03-acid.png | redrawn |
| 3 | Figure 3-3: graph for social media | Граф пользователей с follow/unfollow | — | skipped: пример из трёх узлов, идея графа описана в тексте |
| 3 | (наш) карта главы | Реляционные и NoSQL базы с их составными частями | ch03-db-map.png | drawn |
| 3 | (наш) четыре типа NoSQL | Что хранит, когда применять, минусы | ch03-nosql-types.png | drawn |
| 3 | Table 3-1, таблицы Customer/Orders | Схема, PK, FK | — | skipped: пересобраны в DuckDB-практике |
| 4 | own | Порядок обработки запроса: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT | ch04-query-order.png | to draw |
| 4 | Figure 4-1..4-4 | Четыре вида JOIN (диаграммы Венна) | ch04-joins.png | redrawn as one scheme on our tables |
| 4 | own | GROUP BY сжимает строки, окно сохраняет | ch04-group-vs-window.png | to draw |
| 4 | own | ROW_NUMBER, RANK, DENSE_RANK при ничьей | ch04-rank-ties.png | to draw |
| 5 | own | Три уровня модели данных | ch05-three-models.png | redrawn (own) |
| 5 | Figure 5-1 | Обозначения cardinality на ERD | — | skipped: легенда обозначений, заменена таблицей в тексте |
| 5 | Figure 5-2 | ERD онлайн-магазина | ch05-erd-shop.png | redrawn |
| 5 | own | Лестница нормальных форм | ch05-normal-forms.png | redrawn (own) |
| 5 | own | Партиции и sharding | ch05-partition-vs-shard.png | redrawn (own) |
| 6 | Figure 6-1 + 6-4 | ETL, хранилище, витрины данных | ch06-etl-warehouse.png | redrawn (две фигуры в одной) |
| 6 | Figure 6-2 + 6-3 | star schema и snowflake schema | ch06-star-snowflake.png | redrawn (две фигуры в одной) |
| 6 | Figure 6-5 | Архитектура data lake | ch06-lake-zones.png | redrawn |
| 6 | Figure 6-6 | Архитектура lakehouse | ch06-lakehouse-layers.png | redrawn |
| 6 | Table 6-1 | Сравнение база / хранилище / data lake | — | таблица на странице (добавлен lakehouse) |
| 7 | Figure 7-1 | Batch pipeline: источники, staging, transformation, storage, consumption, scheduler | ch07-batch-pipeline.png | redrawn |
| 7 | Figure 7-2 | Streaming pipeline: producers, message queue, schema registry, stream processor, sink | ch07-stream-pipeline.png | redrawn |
| 7 | Figure 7-3 ... 7-6 | Tumbling, hopping, sliding, session window | ch07-windows.png | redrawn (четыре фигуры в одной) |
| 7 | Figure 7-7 | Lambda architecture | ch07-lambda.png | redrawn |
| 7 | Figure 7-8, 7-9 | Граф и DAG | — | skipped: лимит 4 диаграммы; DAG показан кодом в лабе и проверкой цикла |
| 7 | Figure 7-10 ... 7-14 | Скриншоты таблицы pandas в Jupyter | — | skipped: скриншоты; результат даёт вывод кода |
| 8 | own | Карта: восемь измерений качества | ch08-dimensions-map | redrawn |
| 8 | own | Причины и последствия плохих данных | ch08-bad-data-causes | redrawn |
| 8 | own | Осиротевшие заказы и ссылочная целостность | ch08-orphan-orders | redrawn |
| 8 | Figure 8-1 | Пирамида качества данных | ch08-quality-hierarchy | redrawn |
| 8 | таблицы (форма клиента, `customers`, студенты, SLA загрузки) | Примеры данных | — | skipped: заменены нашими таблицами в практике DuckDB |
| 9 | Figure 9-1 | Триада CIA | ch09-cia-triad.png | redrawn: с практиками каждого принципа |
| 9 | Figure 9-2 | Контрольная сумма: одна буква меняет сумму | — | skipped: показано кодом ch09_checksum.py |
| 9 | Figure 9-3, 9-4 | Симметричное и асимметричное шифрование | ch09-encryption.png | redrawn: две схемы в одной |
| 9 | Figure 9-5 | TLS handshake | ch09-tls-handshake.png | redrawn |
| 9 | Figure 9-6 | MFA: три фактора | — | skipped: три фактора перечислены в тексте |
| 9 | Figure 9-7 | Модели контроля доступа | ch09-access-control.png | redrawn: плюс аутентификация и авторизация |
| 9 | Figure 9-8 | Принцип минимальных привилегий | — | skipped: идея пересказана в тексте и в подписи схемы доступа |
| 10 | Figure 10-1 | Фреймворк: политики, процессы, роли | ch10-framework.png | redrawn (+ безопасность и качество под зонтиком) |
| 10 | Figure 10-2, 10-3 | Четыре уровня классификации и пять шагов внедрения | ch10-classification.png | redrawn (две фигуры в одной схеме) |
| 10 | Figure 10-4 | Три типа метаданных | ch10-metadata.png | redrawn (+ каталог и польза) |
| 10 | Figure 10-5 | Роли управления данными | ch10-roles.png | redrawn |
| 11 | Figure 11-1 | Пять V big data | ch11-five-vs.png | redrawn |
| 11 | Figure 11-2 | Вертикальное и горизонтальное масштабирование | — | skipped: идея простая, хватает текста и таблицы |
| 11 | Figure 11-3 | Локальная и распределённая файловая система (10 ТБ и 4 × 10 ТБ) | — | skipped: идея входит в схему HDFS и в текст |
| 11 | Figure 11-4 | Архитектура HDFS | ch11-hdfs.png | redrawn |
| 11 | Figure 11-5 | MapReduce: word count | ch11-mapreduce.png | redrawn |
| 11 | Figure 11-6 | RDD: три слова в названии | — | skipped: пояснение уместилось в текст |
| 11 | Figure 11-7 | Архитектура Spark | ch11-spark.png | redrawn |
| 11 | Figure 11-8 | DAG простого job Spark | — | skipped: пример операций, суть описана текстом |
| 11 | Figure 11-9 | Формат ORC (stripes) | — | skipped: детали формата, хватает текста |
| 12 | Figure 12-1 | Три типа хранения: object, block, file | ch12-storage.png | redrawn (с таблицей сравнения из текста) |
| 12 | Figure 12-2 | VPC изолирован от публичного облака | ch12-vpc.png | redrawn (вместе с 12-3) |
| 12 | Figure 12-3 | Subnet внутри сети | ch12-vpc.png | redrawn (вместе с 12-2, плюс gateway) |
| 12 | Figure 12-4 | Модели IaaS, PaaS, SaaS как слои | ch12-responsibility.png | redrawn (вместе с 12-5) |
| 12 | Figure 12-5 | Кто что обслуживает в каждой модели | ch12-responsibility.png | redrawn |
| 12 | (наша) | Модели оплаты: on-demand, reserved, spot | ch12-pricing.png | added |
| 13 | Figure 13-1 | Три типа ролей | ch13-roles.png | redrawn |
| 13 | Figure 13-2 | Этапы собеседования | ch13-interview-stages.png | redrawn |
| 13 | (наша) | Метод STAR на примере | ch13-star.png | redrawn |
| 13 | (наша) | Привычки мышления | ch13-mindset.png | redrawn |
