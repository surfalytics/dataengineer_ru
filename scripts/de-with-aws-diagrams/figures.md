# Figures

| Глава | Figure | Идея | Наш файл | Статус |
|---|---|---|---|---|
| 1 | Figure 1.1 | Скриншот консоли AWS | — | skipped: скриншот, идею даёт текст |
| 1 | Figure 1.2 | Скриншот создания IAM-пользователя | — | skipped: скриншот, шаги даны списком |
| 1 | (наша) | Эволюция: базы, хранилища, Hadoop/Spark, data lake, data mesh | ch01-evolution.png | specified |
| 1 | (наша) | Роли в сценарии прогноза спроса | ch01-roles.png | specified |
| 1 | (наша) | Порядок настройки аккаунта AWS | ch01-account.png | specified |
| 2 | (наша схема) | Эволюция архитектур для аналитики | ch02-evolution.png | redrawn (own) |
| 2 | Figure 2.1 | Архитектура с EDW в центре | — | skipped: пересказана текстом, повторяет схему слоёв озера |
| 2 | Figure 2.2, 2.3 | Star и snowflake schema | ch02-star-snowflake.png | redrawn |
| 2 | Figure 2.4 | MPP-кластер Redshift RA3 | — | skipped: детали в главе 9 (Redshift), здесь хватает текста |
| 2 | Figure 2.5, 2.6 | Строковое и колоночное хранение | — | skipped: показано кодом ch02_columnar.py |
| 2 | Figure 2.7, 2.8 | ETL и ELT | ch02-etl-elt.png | redrawn |
| 2 | Figure 2.9 | Пять слоёв data lake | ch02-lake-layers.png | redrawn |
| 2 | Figure 2.10, 2.11 | Скриншоты CloudShell | — | skipped: скриншоты консоли |
| 3 | Figure 3.1 | Glue Python shell (один узел) и Glue Spark (кластер) | — | skipped: идея передана текстом, схема из двух коробок ничего не добавляет |
| 3 | Figure 3.2, 3.3 | Папка S3 с CSV и её логическое описание в Glue Data Catalog (скриншоты) | ch03-catalog-crawler.png | redrawn: одна схема вместо двух скриншотов, плюс роль crawler |
| 3 | Figure 3.4 | Кластер EMR на EC2: master, core, task | — | skipped: узлы описаны одним предложением в тексте |
| 3 | Figure 3.5 | Glue workflow: crawler, ETL-задание, crawler | — | skipped: три шага даны нумерованным списком |
| 3 | Figure 3.6 | Автомат Step Functions с ветвлением по статусу | ch03-step-functions.png | redrawn |
| 3 | Figure 3.7 | Архитектура Redshift и Spectrum | ch03-redshift-spectrum.png | redrawn |
| 3 | Figure 3.8, 3.9 | Таблица продаж и столбчатая диаграмма (пример QuickSight) | — | skipped: иллюстрация, идея в тексте |
| 3 | Figure 3.10-3.13 | Скриншоты консоли: слой, функция, триггер | — | skipped: скриншоты; шаги пересказаны списком |
| 3 | (наша) | Карта сервисов AWS: приём, хранение, преобразование, потребление, оркестрация | ch03-toolkit-map.png | own: главная схема главы |
| 4 | 4.1 | Консоль Glue: схема таблицы | — | skipped: скриншот |
| 4 | 4.2 | Консоль Lake Formation: схема таблицы | — | skipped: скриншот |
| 4 | 4.3 | Результат profile job в DataBrew | — | skipped: скриншот, числа пересказаны в тексте |
| 4 | 4.4-4.6 | Копирование и правка политики Athena в IAM | — | skipped: скриншоты шагов |
| 4 | 4.7-4.9 | Администратор озера, права базы, запрос Athena | ch04-lake-formation | skipped: скриншоты; идею прав показывает наша схема |
| 4 | наша | Аспекты governance и каталог | ch04-aspects | redrawn (новая) |
| 4 | наша | Tokenization и vault | ch04-tokenization | redrawn (новая) |
| 4 | наша | Бизнес- и технический каталог | ch04-catalogs | redrawn (новая) |
| 4 | наша | IAM против IAM + Lake Formation | ch04-lake-formation | redrawn (новая) |
| 5 | 5.1 | Общий вид pipeline и порядок проектирования с конца | ch05-backward-design.png | redrawn |
| 5 | 5.2, 5.3 | Доска: потребители, источники, загрузка | таблицы на странице и ch05-whiteboard-questions.png | redrawn (как список вопросов) |
| 5 | 5.4, 5.7 | Доска: зоны озера и преобразования | — | skipped: та же идея, что ch07-zones-flow и ch05-bright-light; ссылка на главу 7 |
| 5 | 5.5, 5.8 | Итоговая архитектура (общая и Bright Light) | ch05-bright-light.png | redrawn (Bright Light) |
| 5 | 5.6, 5.9 | Заметки к доске | skipped: скриншоты заметок, их суть пересказана в тексте |
| 6 | 6.1 | Пример структурированных данных (калории продуктов) | — | skipped: таблица-пример, замена текстом |
| 6 | 6.2-6.7 | Скриншоты консоли: GitHub, CloudFormation, IAM, DMS | — | skipped: скриншоты, шаги пересказаны списком |
| 6 | own | Две дороги данных в data lake (практика главы) | ch06-ingestion-flows.png | redrawn (own) |
| 6 | own | Пять V: вопрос и решение | ch06-five-vs.png | redrawn (own) |
| 6 | own | Выбор способа загрузки из базы | ch06-db-choice.png | redrawn (own) |
| 6 | own | Kinesis против MSK | ch06-streaming-choice.png | redrawn (own) |
| 7 | (нет, наш) | Преобразования между зонами озера | ch07-zones-flow.png | redrawn (own) |
| 7 | (нет, наш) | Parquet, метаданные и partitioning | ch07-parquet-partition.png | redrawn (own) |
| 7 | 7.1-7.3 | Нормализованные таблицы и денормализованная таблица | ch07-denormalize-job.png | redrawn: схема двух job Glue Studio |
| 7 | 7.4-7.9 | Экраны Glue Studio | ch07-denormalize-job.png | skipped: скриншоты консоли, смысл передан схемой job |
| 7 | (нет, наш) | Четыре способа получить текущее состояние из CDC | ch07-cdc-approaches.png | redrawn (own) |
| 8 | 8.1 | Пример дашборда QuickSight | — | skipped: скриншот интерфейса |
| 8 | 8.2 | Визуальный редактор Glue DataBrew | — | skipped: скриншот интерфейса |
| 8 | 8.3 | Консоль DataBrew: datasets | — | skipped: скриншот интерфейса |
| 8 | 8.4-8.5 | Создание project в DataBrew | ch08-databrew-flow.png | redrawn: общая схема hands-on вместо скриншотов |
| 8 | 8.6 | Сессия project в DataBrew | — | skipped: скриншот интерфейса |
| 8 | 8.7 | Готовый recipe | ch08-databrew-flow.png | redrawn: шаги recipe на схеме |
| 8 | 8.8 | История запусков job | — | skipped: скриншот интерфейса |
| 8 | (наша) | Кто потребляет данные, чем и что делает дата-инженер | ch08-consumers-map.png | new |
| 8 | (наша) | Проектирование pipeline от требований потребителей | — | skipped: та же идея, что ch05-backward-design; ссылка на главу 5 |
| 8 | (наша) | Подготовка данных для ML в SageMaker | ch08-ml-prep.png | new |
| 9 | (нет в книге) | Cold, warm и hot data: где лежат и для чего | ch09-data-temperature.png | redrawn: наш рисунок |
| 9 | Figure 9.1 Data distribution across slices | Столбцы по slices compute node | ch09-redshift-architecture.png | redrawn (вместе с leader node) |
| 9 | (нет в книге) | EVEN, KEY, ALL для JOIN | ch09-distribution-styles.png | redrawn: наш рисунок |
| 9 | Figure 9.2 Slices in a Redshift compute node | Число файлов COPY равно числу slices | ch09-lake-warehouse.png | skipped отдельно: идея в тексте (16 slices, 64 файла); рисунок про COPY, UNLOAD и Spectrum наш |
| 9 | Figure 9.3 Creating a Redshift external schema | Скриншот консоли | — | skipped: скриншот, команда есть в тексте |
| 10 | 10.1 | Простой DAG: A запускает B и C, B запускает F, B и C вместе запускают D, D запускает E | ch10-dag.png | redrawn |
| 10 | — | Три способа запустить pipeline: расписание, событие, manifest | ch10-triggers.png | redrawn (наша схема) |
| 10 | 10.2 | Пример state machine: Task, Parallel, Choice, Success/Fail | ch10-sample-state-machine.png | redrawn |
| 10 | 10.3 | Сравнение Step Functions и MWAA | — | skipped: таблица, перестроена в тексте |
| 10 | 10.4 | Скриншот: сборка state machine в консоли | — | skipped: скриншот |
| 10 | 10.5 | Скриншот: промежуточный вид state machine | — | skipped: скриншот |
| 10 | 10.6 | Финальная state machine упражнения | ch10-hands-on-pipeline.png | redrawn (вместе с S3 и EventBridge) |
| 10 | 10.7 | Скриншот: готовое правило EventBridge | — | skipped: скриншот, шаблон дан JSON в тексте |
| 10 | 10.8 | Скриншот: неудачный запуск state machine | — | skipped: скриншот |
| 11 | (наш) | Athena между потребителями и данными: workgroup, каталог, S3, коннекторы | ch11-athena-map.png | own |
| 11 | (наш) | Как удешевить запросы: оптимизация данных и запросов | ch11-optimize.png | own |
| 11 | (наш) | Partition pruning: запрос читает один файл из четырёх | ch11-partition-pruning.png | own |
| 11 | Figure 11.1 | Athena Federated Query через Lambda-коннекторы | ch11-federation.png | redrawn |
| 11 | (наш) | Управление через workgroup: лимиты и правила | ch11-workgroup-controls.png | own |
| 11 | Figure 11.2-11.7 | Скриншоты консоли Athena | — | skipped: скриншоты, шаги пересказаны текстом |
| 12 | 12.1 | Линейный график расходов на S3 по месяцам | — | skipped: пример графика, мысль пересказана в тексте |
| 12 | 12.2 | Карта городов с населением | — | skipped: скриншот QuickSight, повторён в hands-on |
| 12 | 12.3 | Heat map продаж по категориям и месяцам | — | skipped: иллюстрация с данными, мысль пересказана в тексте |
| 12 | 12.4 | Источники данных QuickSight | ch12-quicksight-flow.png | redrawn: первая строка главной схемы |
| 12 | 12.5 | Экран нового analysis | ch12-quicksight-flow.png | redrawn: analysis и dashboard на главной схеме |
| 12 | 12.6 | Dashboard с KPI | — | skipped: скриншот, цифры пересказаны в тексте |
| 12 | 12.7-12.14 | Скриншоты hands-on | — | skipped: скриншоты консоли, шаги пересказаны |
| 12 | 12.15 | Кнопка SHARE | ch12-quicksight-flow.png | redrawn: публикация dashboard на главной схеме |
| 12 | — (наша) | SPICE и direct query | ch12-spice-vs-direct.png | redrawn (наша схема) |
| 12 | — (наша) | Где готовить данные | ch12-where-to-transform.png | redrawn (наша схема) |
| 12 | — (наша) | Жизненный цикл Q Topic | ch12-q-topics.png | redrawn (наша схема) |
| 13 | 13.1 | Три уровня AWS для ML и AI | ch13-ml-ai-stack.png | redrawn |
| 13 | (наша) | Фазы SageMaker: подготовка, построение, обучение, развёртывание | ch13-sagemaker-phases.png | redrawn (наша схема по тексту) |
| 13 | 13.2-13.4 | Сервисы AI превращают неструктурированные данные в метаданные | ch13-ai-services-pipeline.png | redrawn (общая схема) |
| 13 | 13.5-13.9 | SQS, Lambda, Comprehend, CloudWatch | ch13-comprehend-flow.png | redrawn |
| 13 | 13.2, 13.3, 13.4, 13.5-13.9 | Скриншоты (PDF счёта, CSV, фото, консоль) | — | skipped: скриншоты |
| 14 | 14.1 | COW и MOR: сравнение | ch14-cow-vs-mor.png | redrawn (как схема потоков, а не таблица) |
| 14 | 14.2 | Файлы Apache Iceberg: каталог, metadata.json, manifest list, manifest, данные | ch14-iceberg-layout.png | redrawn |
| 14 | 14.3 | Glue advanced properties таблицы | — | skipped: скриншот консоли, смысл в тексте |
| 14 | 14.4 | Список файлов metadata в S3 | — | skipped: скриншот консоли |
| 14 | 14.5 | Фрагмент metadata.json | — | skipped: скриншот файла |
| 14 | own | Что дают table formats по сравнению с Hive | ch14-hive-vs-table-formats.png | own |
| 14 | own | Обслуживание Iceberg: insert, delete, optimize, vacuum с числами книги | ch14-iceberg-maintenance.png | own |
| 15 | (нет) | Централизованный data lake против data mesh | ch15-central-vs-mesh.png | redrawn (наша схема) |
| 15 | (нет) | Четыре принципа data mesh и роли | ch15-four-principles.png | redrawn (наша схема) |
| 15 | Figure 15.1 | Метаданные формы DataZone | — | skipped: скриншот, поля описаны в тексте |
| 15 | Figure 15.2 | Data mesh на сервисах AWS, 5 шагов | ch15-datazone-flow.png | redrawn |
| 15 | Figure 15.3 | Data mesh на Snowflake и Collibra, 5 шагов | ch15-snowflake-flow.png | redrawn |
| 15 | Figures 15.4-15.6 | Скриншоты консоли DataZone | — | skipped: скриншоты, шаги описаны в тексте |
| 16 | Figure 16.1 | Консоль AWS Cloud9 | — | skipped: скриншот консоли |
| 16 | Figure 16.2 | Cloud9: сохранение Glue-кода | — | skipped: скриншот консоли |
| 16 | (нет в книге) | Пять целей платформы данных | ch16-platform-goals.png | redrawn (own) |
| 16 | (нет в книге) | Купить, собрать или open source | ch16-build-vs-buy.png | redrawn (own) |
| 16 | (нет в книге) | Слои SDLF | ch16-sdlf-layers.png | redrawn (own) |
| 16 | (нет в книге) | CI/CD упражнения: CodeCommit, CodePipeline, Glue | ch16-cicd-flow.png | redrawn (own) |
| 17 | 17.1 | Команды и окружения (dev, test/QA, prod) | ch17-teams-environments.png | redrawn (вместе с 17.2) |
| 17 | 17.2 | Окружения в data mesh с центральной платформой | ch17-teams-environments.png | redrawn (вместе с 17.1) |
| 17 | 17.3 | Возможная архитектура обработки VPC Flow Logs | ch17-netflix-two-queues.png | redrawn |
| 17 | 17.4 | AWS Billing Dashboard | — | skipped: скриншот консоли, смысл в тексте |
| 17 | 17.5 | Cost trend by top five services | — | skipped: скриншот консоли |
| 17 | 17.6 | Детали счёта (Bills) | — | skipped: скриншот консоли |
| 17 | 17.7, 17.8 | Account и Close account | — | skipped: скриншоты консоли |
| 17 | — | Spotify: data stories в Bigtable (нет в книге, наше) | ch17-spotify-stories.png | redrawn по тексту |
| 17 | — | Порядок уборки аккаунта (нет в книге, наше) | ch17-account-cleanup.png | own |
| 0 | (наша) | Карта книги: 17 глав в трёх частях | ch00-book-map.png | new |
