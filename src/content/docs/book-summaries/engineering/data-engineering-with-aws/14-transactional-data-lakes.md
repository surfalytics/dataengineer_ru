---
title: "Data Engineering with AWS, глава 14: Транзакционный data lake"
head:
  - tag: title
    content: "Iceberg, Hudi, Delta Lake: ACID в data lake на AWS | Инжиниринг Данных"
description: "Конспект главы 14 Data Engineering with AWS на русском. Transactional data lake, Delta Lake, Hudi, Iceberg, COW и MOR, поддержка в AWS, практика с Iceberg в Athena."
sidebar:
  order: 14
  label: "14. Транзакционный data lake"
tags:
  - books
  - aws
  - data-lake
  - iceberg
---

**Главная мысль:** новые открытые форматы таблиц (`open table format`) дают `data lake` то, что раньше было только у баз и хранилищ: транзакции, обновление отдельных строк, изменение схемы и `time travel`. Они делают это через метаданные таблицы и аккуратную раскладку файлов в объектном хранилище, а дешёвое хранение и serverless-обработка остаются.

## О чём глава

В [главе 13](/book-summaries/engineering/data-engineering-with-aws/13-ai-and-ml/) мы смотрели на AI и машинное обучение поверх данных. Теперь вернёмся к самому озеру. Классические озёра строили на технологиях Hive, и у них есть серьёзные пределы. Автор показывает, как три формата решают эти проблемы, как их поддерживают сервисы AWS и как выглядит работа с Iceberg в Athena.

Темы главы:

- что значит «транзакционный» `data lake` и чего не хватало Hive;
- ACID, обновления на уровне записи, schema evolution, `time travel`;
- как форматы хранят метаданные, и два подхода к обновлению: `COW` и `MOR`;
- Delta Lake, Apache Hudi и Apache Iceberg по отдельности;
- поддержка форматов в Glue, Lake Formation, EMR, Redshift и Athena;
- практика: таблица Iceberg в Athena, `time travel`, `OPTIMIZE`, `VACUUM`.

![Чего не хватало озеру на Hive и что добавляют открытые форматы таблиц: ACID, обновление записей, schema evolution и time travel](/assets/data-engineering-with-aws/ch14-hive-vs-table-formats.png)

Слева показаны три проблемы озера на Hive, в центре формат таблицы, справа то, что мы получаем.

## Что значит «транзакционный» data lake

Транзакция — это единица работы с базой, которая выполняется целостно и надёжно, независимо от других транзакций. Автор цитирует определение из Wikipedia. Смысл простой: транзакция может содержать несколько изменений, и либо применяются все, либо ни одно. Если из пяти обновлений сбоит третье, то первые два откатываются, а последние два не выполняются. База возвращается в состояние до транзакции.

В обычных базах и хранилищах данных это есть с самого начала. На озере, построенном на Hive, такие транзакции сделать трудно, хотя в Spark были функции, которые пытались их эмулировать. Транзакции были не единственной проблемой.

## Ограничения озёр на Hive

Озеро на Hive хранит данные в разных форматах: CSV, JSON, Parquet, Avro. На Hive построены десятки тысяч озёр, но у подхода есть пределы.

**Нельзя изменить одну строку без перезаписи.** Озеро обычно лежит в объектном хранилище, а объект (файл) нельзя поменять на месте. Чтобы удалить строку, нужно прочитать таблицу или хотя бы нужный `partition`, убрать строку и записать `partition` заново.

Автор приводит пример. Таблица `customer` разбита по штатам, и покупатель из Нью-Йорка просит удалить все его данные. В Spark нужно прочитать весь `partition` `state=new_york` во временный dataframe, исключить покупателя и записать результат обратно поверх старых файлов. У крупной компании в этом `partition` может быть 300 файлов Parquet, а не три. Hive не умеет сказать, в каком именно файле лежит нужная запись. Поэтому ради одной строки приходится заменить все файлы `partition`, а это много времени и вычислений.

**Читатели видят неполные данные.** Во время перезаписи job сначала удаляет старые файлы, затем пишет 300 новых. Если в этот момент кто-то запросит клиентов из Нью-Йорка, он получит неверный результат: часть файлов ещё не появилась.

**Два job на одной таблице опасны.** Если оба обновляют таблицу одновременно и оба падают на полпути, таблица или `partition` остаётся в несогласованном состоянии.

Годами люди обходили это сложными самодельными процессами. Потом три компании открыли свои решения для всех:

| Формат | Кто создал | Статус |
|---|---|---|
| Hudi | Uber | Проект верхнего уровня Apache с 2020 года |
| Iceberg | Netflix | Проект верхнего уровня Apache с 2021 года |
| Delta Lake | Databricks | Open-source часть Linux Foundation и коммерческая версия в Databricks Lakehouse Platform |

Форматы похожи по возможностям, но не идентичны. Сначала посмотрим на их общие плюсы.

## Что дают открытые форматы таблиц

### ACID-транзакции

`ACID` — это набор свойств транзакции:

- `Atomicity` (атомарность) — все изменения транзакции считаются одним целым. Если одно падает, откатывается всё.
- `Consistency` (согласованность) — чтение и запись всегда согласованы. Запрос во время обновления видит либо таблицу до изменений, либо после успешного commit, но никогда не часть изменений.
- `Isolation` (изоляция) — параллельные транзакции не мешают друг другу. Одна должна завершиться до начала другой.
- `Durability` (долговечность) — после commit изменение постоянно. Все последующие чтения видят новое состояние.

### Обновления на уровне записи

Форматы берут на себя сложную работу с отдельными строками огромных наборов данных. Вставка, удаление и изменение одной записи становятся проще и быстрее. В некоторых форматах можно выбрать, что оптимизировать: скорость записи или чтения.

### Schema evolution

`Schema evolution` — это возможность менять схему таблицы, не ломая запросы к ней. Можно добавлять и удалять столбцы, переименовывать их, менять порядок и даже тип (например, `int` на `long`).

### Time travel

Каждое обновление создаёт новую версию таблицы. Поэтому запрос можно выполнить «на момент времени»: указать timestamp и получить данные такими, какими они были тогда. Другой вариант — откатить таблицу к прошлому состоянию. Автор отмечает, что так можно исправить ошибку в логике нового job. В production при хороших процессах контроля изменений откат не должен понадобиться, а вот в dev и test он полезен.

У `time travel` две цены:

- файлов в озере больше, чем размер самих данных, потому что хранятся все версии;
- если вы удалили запись по требованию о защите данных (например, покупатель просит стереть всё о нём), её всё ещё можно прочитать через `time travel`. Поэтому в каждом формате есть способ удалять старые версии, то есть snapshot.

## Как работают открытые форматы таблиц

Parquet давно хранит метаданные в самом файле: число строк и столбцов, тип столбца, min и max значения. Это ускоряет запросы. Пример автора: таблица транзакций на 20 миллионов строк лежит в 200 файлах Parquet. Запрос ищет `amount` больше 1000. Если у файла min равен 2,20, а max равен 780,56, его можно вообще не читать.

Новые форматы делают то же самое на уровне таблицы. Они хранят отдельные метаданные о таблице и обо всех её файлах: текущее состояние, историю изменений и статистику по каждому файлу. Например, в Iceberg файлы `manifest` содержат метрики по столбцам каждого файла: min, max, число `null`. Поэтому планировщик запросов находит нужные файлы по метаданным, не открывая сами файлы.

Для Hive всё иначе. Движок должен перечислить все файлы в `partition` S3 и открыть каждый, чтобы прочитать метаданные Parquet. В `partition` могут быть сотни или тысячи файлов, и если перечислять и открывать каждый, запрос сильно замедляется.

> **Пояснение:** такая отсечка файлов по min и max называется `pruning`. В практике ниже вы повторите её в DuckDB.

## Два подхода к обновлению: COW и MOR

Все три формата поддерживают оба подхода: `copy-on-write` (`COW`) и `merge-on-read` (`MOR`).

### COW

При `COW` изменённая или удалённая запись приводит к созданию новой копии каждого файла, где она лежит. Одновременно обновляются файлы метаданных: появляется новый snapshot, который указывает на новые файлы. Метаданные старых snapshot по-прежнему указывают на старые файлы. Именно это и даёт `time travel`.

Запись при `COW` дороже: надо пересоздать все затронутые файлы. Зато чтение быстрее, чем при `MOR`.

Пример автора: покупатель каждый месяц делает покупки в течение года, данные разбиты по месяцам, в каждом `partition` около 300 файлов Parquet. Чтобы удалить все записи этого покупателя, надо переписать хотя бы по одному файлу в каждом из 12 `partition`. Если средний файл весит 1 GB, получится 12 GB новых файлов. `COW` подходит, когда обновления и удаления редки, а важна скорость чтения.

### MOR

При `MOR` затронутые файлы не переписываются. Вместо этого создаётся служебный файл удалений (`delete file`) с записью о том, что именно удалено или изменено. Для изменённой записи новая версия пишется в отдельный новый файл. При запросе движок игнорирует записи из `delete file` и склеивает исходные данные с файлом обновлений.

Запись быстрая, но чтение медленнее, потому что склейка идёт при каждом запросе. Все форматы умеют запускать процесс, который сливает изменения в новые файлы Parquet. Для нагрузки с частой записью можно держать таблицы `MOR` и в часы низкой нагрузки запускать такой процесс, чтобы ускорить чтение.

По поддержке `MOR`:

- Hudi поддерживает его с 2018 года;
- Iceberg получил полноценную поддержку в версии 2 формата;
- Delta Lake раньше умел только `COW`, но в июле 2023 появились Deletion Vectors, и это подход `MOR`.

![Сравнение copy-on-write и merge-on-read: что происходит при изменении записи, как быстро пишем и читаем, когда какой подход подходит](/assets/data-engineering-with-aws/ch14-cow-vs-mor.png)

Левая колонка — `COW`: дорогая запись, быстрое чтение. Правая — `MOR`: быстрая запись, чтение медленнее, пока не отработает `compaction`.

## Delta Lake

Автор разбирает только открытую часть. Платные возможности Databricks, например Delta Live Tables (ETL-конвейеры), не рассматриваются.

Delta Lake популярен во многом благодаря Databricks Lakehouse. Все API Delta Lake открыты, включая оптимизации, которые Databricks сначала сделал для платных клиентов. Ещё есть Delta Sharing — открытый протокол для безопасного обмена данными между организациями. А ещё есть отдельные библиотеки для Python, Ruby и Rust: они пишут данные прямо в таблицы Delta Lake без движка вроде Spark. При этом Delta Lake работает только с файлами Parquet, тогда как другие форматы поддерживают несколько файловых форматов.

В основе лежит открытый стандарт — протокол журнала транзакций Delta Lake (`Delta Lake transaction log protocol`). Он описывает, как записывать транзакции, и все реализации обязаны его соблюдать. Поэтому одна реализация может читать и обновлять файлы, созданные другой. Реализации бывают открытые (delta-io), от Microsoft (Fabric Lakehouse) и от Databricks. У каждой есть свои дополнения, но они должны оставаться совместимыми.

Три продвинутые возможности:

- **`Shallow clone`** — клон таблицы (можно взять любую её версию), который ссылается на файлы источника, а свои изменения хранит отдельно. Исходная таблица от них не меняется. Используют для тестов на копии production-таблицы (например, смена схемы) и для сохранения состояния под ML: таблица фиксируется на момент времени, и модель можно переобучить на статичной версии.
- **`Z Ordering`** — сортировка файлов по нескольким столбцам сразу, тогда как обычная сортировка оптимизирует только один. Команда переписывает все файлы Parquet так, чтобы нужные по этим столбцам данные лежали в минимальном числе файлов. Чем больше столбцов указать, тем слабее эффект. Если вы почти всегда фильтруете по одному столбцу, выигрыш мал. Если по двум или трём, он заметен.
- **`Change Data Feed`** (`CDF`) — журнал всех вставок, обновлений и удалений таблицы. Включается на уровне таблицы. Первое применение — governance и аудит. Но журнал не хранит, кто сделал изменение, только что изменилось. Второе применение — инкрементальное обновление зависимых таблиц, например агрегатов.

## Apache Hudi

Hudi родился в Uber в 2016 году и, вероятно, старейший из трёх форматов. Название — акроним от Hadoop Updates, Deletes, and Incrementals. Он популярен и широко поддерживается инструментами аналитики. Главные идеи формата:

- **Primary key.** Он состоит из ключа записи (`record key`) и пути `partition`. Так Hudi не допускает дубликатов (по крайней мере, внутри `partition`). Генераторы ключей настраиваются: `SimpleKeyGenerator` (ключ из одного поля и `partition` из одного поля, например `customer_id` и `state`), `ComplexKeyGenerator` (одно или несколько полей) и `NonpartitionedKeyGenerator` (пустой `partition`). Можно написать свой.
- **Группы файлов.** Внутри `partition` файлы собраны в `file group`. В группе несколько `file slice`, а каждый slice состоит из базового файла (создаётся при commit или compaction) и набора delta-логов. В логах записаны вставки, обновления и удаления с момента создания базового файла. Логи нужны таблицам `MOR`. В таблице `COW` обновления сразу идут в базовый файл.
- **Compaction.** В `MOR` изменения лежат в delta-логах формата Avro (он быстрее всего для записи строк). При чтении базовый Parquet склеивается с логами, и это замедляет запрос. Процесс `compaction` вносит изменения из логов в базовый Parquet. Новые изменения создают новые логи, поэтому `compaction` нужно запускать регулярно.
- **Record-level index.** Hudi — единственный формат, который хранит метаданные уровня записи в индексном файле. Индекс знает для каждого ключа записи, в каком файле она лежит. Поэтому формат сразу видит, какие файлы читать для запроса и какие переписывать при обновлении. Индекс настраивается, можно выбрать вид или написать свой.

## Apache Iceberg

По мнению автора, у Iceberg самая широкая поддержка среди вендоров, и некоторые эксперты считают, что он станет самым популярным. В каталоге таблицы в S3 есть две папки: `metadata` и `data`. Метаданные Iceberg состоят из трёх уровней.

### Файл metadata.json

Это главный файл метаданных. Его имя начинается с порядкового номера (первый — `00000`), затем идёт UUID, имя заканчивается на `metadata.json`. При каждом commit (операции, которая изменила таблицу) создаётся новый файл с увеличенным номером: после первого изменения это `00001-…`.

В файле хранятся:

- версия формата таблицы (сейчас v2);
- расположение таблицы в S3 и время последнего обновления;
- схема: столбцы с типом и числовым ID;
- описание схемы разбиения на `partition` и свойства таблицы (например, что файлы в Parquet);
- UUID текущего snapshot (при каждом обновлении появляется новый);
- статистика по snapshot: операция (append или delete), время, размер таблицы и число записей;
- ссылка на manifest list для каждого snapshot.

Запрос идёт так: движок спрашивает каталог (например, AWS Glue Data Catalog), где лежит текущий `metadata.json`. Читает его и выбирает `manifest list`.

### Manifest list

Это ещё один файл метаданных в формате Avro, имя начинается с `snap`. При каждом обновлении создаётся новый snapshot и новый `manifest list` — список `manifest`, относящихся к этому snapshot. Благодаря этому движок читает только нужные `manifest`, а не все подряд.

### Manifest

`Manifest` хранит подробные метаданные части файлов данных. У больших таблиц их несколько, и движок читает их параллельно. Для каждого файла указан `partition`, число записей, нижние и верхние границы столбцов. Планировщик использует их, чтобы выбрать только нужные файлы.

### Как всё складывается

По цепочке `metadata.json`, `manifest list` snapshot и `manifest` Iceberg точно определяет, какие файлы данных читать. Для больших таблиц это сильно ускоряет запросы: читается минимум файлов.

![Файлы таблицы Apache Iceberg: Glue Data Catalog указывает на текущий metadata.json, дальше manifest list snapshot, manifest и файлы данных Parquet](/assets/data-engineering-with-aws/ch14-iceberg-layout.png)

Сверху каталог Glue с адресом текущего `metadata.json`. Ниже в префиксе `metadata/` лежат версии `metadata.json`, `manifest list` и `manifest`. В префиксе `data/` лежат файлы данных, обычно Parquet. Несколько snapshot могут ссылаться на одни и те же `manifest` (пунктир).

`Time travel` в Iceberg работает так: движок находит snapshot, который был текущим в нужный момент, и читает связанные с ним метаданные и данные.

### Обслуживание таблиц Iceberg

Каждый commit создаёт snapshot, поэтому копятся файлы метаданных и `delete file`. Для `time travel` они нужны, но хранить всё с начала жизни таблицы обычно не надо. Есть две операции очистки, и автор описывает их на примере Athena. В других инструментах они могут работать иначе.

**`OPTIMIZE`** — это `compaction`: Athena переписывает файлы данных так, чтобы их было удобнее читать. Во-первых, она убирает из файлов записи, перечисленные в `delete file`, чтобы чтение не склеивало базовый файл с удалениями. Во-вторых, сливает много мелких файлов (результат малых commit) в большие, потому что мелкие читаются неэффективно.

**`VACUUM`** — удаление данных и метаданных старых snapshot. Свойства таблицы управляют тем, сколько snapshot хранить:

- `vacuum_max_snapshot_age_seconds` — максимальный возраст snapshot. Значение по умолчанию на момент написания книги: 5 дней;
- `vacuum_min_snapshots_to_keep` — минимум snapshot, которые надо оставить. По умолчанию 1.

Больше snapshot — глубже `time travel`, но больше места и денег. Автор советует сбалансировать глубину истории, стоимость хранения и требования governance.

Пример: чтобы всегда видеть таблицу на любой момент последних 31 дня, поставьте максимальный возраст 31 день. При трёх обновлениях в день это 93 snapshot. Если дополнительно задать минимум 100 snapshot, то будет храниться больше: 100 snapshot при трёх в день — это около 33 дней. Правило такое: если по максимальному возрасту осталось бы меньше snapshot, чем задано минимумом, максимальный возраст игнорируется.

Какой формат выбрать? Сейчас Iceberg развивается быстрее других и получает больше всего поддержки среди вендоров, но у каждого формата свои плюсы и минусы. Для сравнения автор рекомендует статью AWS в блоге «Choosing an open table format for your transactional data lake on AWS».

## Поддержка форматов в сервисах AWS

Сервисы AWS быстро меняются, поэтому всё ниже верно на время выхода книги. Перед проектом надо сверяться с актуальной документацией.

**AWS Glue.**

- Crawler умеет сканировать в S3 таблицы Delta Lake, Hudi и Iceberg. Он распознаёт их метаданные, регистрирует таблицы в Glue Data Catalog и определяет тип формата.
- ETL-движок: в ноябре 2022 AWS добавил в Glue for Apache Spark встроенную поддержку всех трёх форматов. Отдельный коннектор ставить не нужно.

**AWS Lake Formation.** Он задаёт тонкие права на данные в S3 вплоть до строки, столбца и ячейки. Поддержка этих прав в других сервисах сложна и неравномерна:

- Amazon EMR 6.9.0 и новее поддерживает права на уровне столбцов для таблиц Hudi, но не для Iceberg и Delta Lake;
- Glue читает и пишет таблицы Iceberg, если доступ к ним задан через IAM. Если же доступом управляет Lake Formation, Glue не поддерживает такие таблицы ни в одном из трёх форматов;
- лучше всего Lake Formation работает с Athena и Redshift Spectrum: оба читают таблицы всех трёх форматов под его правами.

**Amazon EMR.** Начиная с релиза 6.9.0 все три формата работают без ручной установки библиотек. Но для Spark, Presto, Trino или Flink нужна своя настройка и есть ограничения. EMR Serverless настраивается немного иначе, но тоже работает со всеми тремя.

**Amazon Redshift Spectrum.** Он читает данные из S3 и может соединять их с данными в кластере Redshift. Так можно держать последние 12 месяцев в Redshift, а пять лет истории оставить в S3. Hudi и Delta Lake Spectrum читает с сентября 2020 года, причём для Hudi только `COW`-таблицы. Iceberg попал в preview в июле 2023. Записывать Spectrum почти не умеет (разве что `insert into`), так что обновить таблицы открытых форматов через него нельзя.

**Amazon Athena.** Это serverless-запросы к данным озера. Для таблицы из Glue Data Catalog Athena читает и обновляет данные обычным SQL. Сильнее всего поддержан Iceberg: Athena читает все три формата и для Iceberg умеет `insert`, `update`, `delete` и операции обслуживания.

Одну таблицу могут обрабатывать сразу несколько сервисов, и транзакционная согласованность сохраняется. Например, таблицу Iceberg создали в Athena, её регулярно обновляет Glue job, другая команда читает её из EMR, а BI-инструмент (QuickSight или Power BI) читает её через Redshift Spectrum.

## Практика: Iceberg в Athena

Athena — самый быстрый путь поработать с Iceberg: serverless, ничего ставить не надо. Автор делает Iceberg-версию таблицы `streaming_films`, которую мы собирали в [главе 7](/book-summaries/engineering/data-engineering-with-aws/07-transforming-data/). Athena создаёт таблицы Iceberg v2. Все шаги идут в консоли AWS, поэтому ниже они пересказаны, а код с запросами не запускается без аккаунта.

```sql
-- не запускается: нужен Athena и аккаунт AWS
create database curatedzonedb_iceberg;

CREATE TABLE curatedzonedb_iceberg.streaming_films_ib (
  timestamp string, eventtype string, category_name string, title string  -- и ещё 15 столбцов
)
PARTITIONED BY (category_name)
LOCATION 's3://<ваш-curated-bucket>/iceberg/streaming_films/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet');

insert into curatedzonedb_iceberg.streaming_films_ib
select * from curatedzonedb.streaming_films;

delete from curatedzonedb_iceberg.streaming_films_ib where category_name = 'Documentary';

select * from "curatedzonedb_iceberg"."streaming_films_ib$history";  -- также $manifests, $files, $partitions
SELECT * FROM "curatedzonedb_iceberg"."streaming_films_ib"
  FOR TIMESTAMP AS OF TIMESTAMP '2023-07-23 19:00:00 UTC' WHERE category_name = 'Documentary';

OPTIMIZE curatedzonedb_iceberg.streaming_films_ib REWRITE DATA USING BIN_PACK;
ALTER TABLE curatedzonedb_iceberg.streaming_films_ib SET TBLPROPERTIES ('vacuum_max_snapshot_age_seconds'='60');
VACUUM curatedzonedb_iceberg.streaming_films_ib;
```

### Создаём таблицу

1. В консоли AWS открываем Athena и создаём базу `curatedzonedb_iceberg`.
2. Создаём таблицу `streaming_films_ib` с командой `CREATE TABLE`, `partition` по `category_name`, свойства `table_type = ICEBERG` и формат Parquet. Путь в S3 нужно заменить на свой бакет curated zone.
3. В консоли S3 открываем папку таблицы. Там есть папка `metadata` с одним файлом `metadata.json`. Скачиваем его и читаем, что в нём записано.

### Добавляем данные и читаем

1. Вставляем в новую таблицу все строки из старой `streaming_films`. В S3 в папке `metadata` появляются новые `metadata.json` и другие файлы (`.stats`, `.avro`): это учёт snapshot и файлов данных.
2. В консоли Glue открываем таблицу и вкладку `Advanced properties`. Каталог хранит там путь к текущему файлу метаданных и к предыдущему. Можно скачать оба файла и сравнить.
3. Делаем обычный `select … limit 50`.
4. Метаданные Iceberg читаются запросами со специальными суффиксами (имя таблицы тут берётся в кавычки): `$manifests`, `$files`, `$partitions`. У автора в `$manifests` видно 127 файлов данных в текущем snapshot и 8 550 записей. В `$files` у каждого файла есть `record_count` и размер, и маленьких файлов много. В `$partitions` 16 `partition`: по одной на категорию фильмов.

### Меняем данные

1. Удаляем категорию `Documentary`. Это создаёт второй snapshot.
2. Теперь в S3 четыре версии `metadata.json`. В Glue `metadata_location` указывает на файл `00003`, а `previous_metadata_location` на `00002`. Для каждого snapshot есть свои `manifest list` и `manifest`. В новом `metadata.json` видны `current-snapshot-id` и список snapshot с операцией (`append` у первого, `delete` у второго), числом добавленных и удалённых файлов и записей.
3. Запрос `$partitions` показывает 15 `partition` вместо 16. `$manifests` показывает только последний `manifest` с числом файлов, записей и удалённых строк.
4. Запрос `$history` показывает два snapshot. У второго есть `parent_id`.
5. Данные физически не удалены, пока вы не запустите обслуживание. Поэтому запрос `FOR TIMESTAMP AS OF` со временем между двумя snapshot вернёт все фильмы категории `Documentary`. Время в запросе нужно задавать в UTC.

![Хронология обслуживания таблицы Iceberg из практики: insert, delete, optimize, vacuum и как меняются число файлов и размер в S3](/assets/data-engineering-with-aws/ch14-iceberg-maintenance.png)

Схема показывает числа автора: после `OPTIMIZE` активных файлов стало меньше, но объектов в S3 стало больше. Место освобождает только `VACUUM`.

### Обслуживаем таблицу

Размер таблицы в S3 (Actions, Calculate total size) до обслуживания: 136 объектов, 789 KB.

1. `OPTIMIZE … REWRITE DATA USING BIN_PACK` создаёт новый snapshot с аккуратными файлами. Перед ним в `$files` было 116 файлов, после стало 15, по одному на категорию. Размер в S3 вырос до 155 объектов и 1 MB: старые snapshot остались.
2. Теперь в `$history` три snapshot: insert, delete и optimize.
3. Для `VACUUM` ставим `vacuum_max_snapshot_age_seconds = 60`. Минимум snapshot по умолчанию 1, поэтому останется только последний. Проверяем свойства командой `SHOW TBLPROPERTIES`.
4. Запускаем `VACUUM`. Остаётся один snapshot, а файлы только старых snapshot (в том числе `Documentary`) удалены. В S3 осталось 27 объектов и 273 KB.

У Athena есть странность, о которой предупреждает автор. Имя таблицы с суффиксом метаданных (`$files`) надо брать в кавычки. А в `OPTIMIZE` и `SHOW TBLPROPERTIES` кавычки вокруг базы и таблицы дают путаную ошибку «команда недопустима».

## Итоги главы

- Озёра на Hive не умеют менять одну строку без перезаписи `partition`, не дают транзакций и ломаются при параллельной записи.
- Delta Lake (Databricks), Hudi (Uber) и Iceberg (Netflix) решают эти проблемы: они хранят метаданные о таблице и обо всех её файлах.
- Форматы дают ACID, обновления на уровне записи, schema evolution и `time travel`.
- `COW` переписывает файлы целиком: запись дороже, чтение быстрее. `MOR` пишет изменения отдельно: запись быстрее, чтение медленнее до `compaction`.
- У каждого формата свои особенности: shallow clone, `Z Ordering` и `CDF` у Delta Lake, record-level index и `file group` у Hudi, трёхуровневые метаданные у Iceberg.
- Старые snapshot занимают место и могут хранить удалённые данные, поэтому нужны `OPTIMIZE` и `VACUUM`.
- Поддержка форматов в AWS неравномерна: Athena лучше всего работает с Iceberg, Lake Formation лучше всего работает с Athena и Redshift Spectrum, а Redshift Spectrum читает, но не обновляет.
- В озере с такими форматами можно работать почти как в хранилище. Но озёр в компании может стать много, и следующий шаг — модель `data mesh`.

## Ключевые термины

| Термин | Значение |
|---|---|
| `open table format` | Формат таблицы с метаданными: Delta Lake, Hudi, Iceberg |
| `ACID` | Атомарность, согласованность, изоляция, долговечность транзакции |
| `time travel` | Чтение таблицы на момент в прошлом |
| snapshot | Состояние таблицы на момент времени |
| `copy-on-write` (`COW`) | Изменённые файлы переписываются целиком |
| `merge-on-read` (`MOR`) | Изменения лежат отдельно и склеиваются при чтении |
| `delete file` | Файл с записями, которые надо игнорировать при чтении |
| `compaction` | Слияние мелких файлов и изменений в новые файлы |
| `manifest list` | Список `manifest` одного snapshot в Iceberg |
| `manifest` | Файл Iceberg с метаданными части файлов данных |
| `Z Ordering` | Сортировка файлов Delta Lake по нескольким столбцам |
| `shallow clone` | Клон таблицы Delta Lake без копирования файлов |
| `record-level index` | Индекс Hudi: ключ записи указывает на файл |
| `vacuum` | Удаление данных и метаданных старых snapshot |

## Что это значит на практике

- Если озеро нужно обновлять по строкам (удаления по требованию покупателей, CDC), выбирайте таблицу в одном из открытых форматов, а не просто Parquet по `partition`.
- В AWS самый простой старт — Iceberg в Athena. Проверьте в документации, какие сервисы читают и пишут таблицы нужного формата, до того как выбирать формат.
- Не планируйте использовать `time travel` как замену бэкапу и change control. Откат нужен для dev и test.
- Если вы удаляете данные по требованию о защите данных, помните: пока не выполнен `VACUUM`, старые snapshot хранят данные.
- Настройте регулярный `OPTIMIZE` и `VACUUM`. Сначала решите, сколько дней истории нужно бизнесу и governance.
- Выбирайте `COW`, если записей мало, а читают часто. Выбирайте `MOR`, если пишут часто, и запланируйте `compaction`.
- Для Lake Formation сверьтесь с таблицей поддержки: не все сервисы пока применяют его права к Iceberg и Delta Lake.

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку в одной сессии. Метаданные формата таблицы — это, по сути, список файлов данных со статистикой по каждому. Мы смоделируем такой список обычной таблицей. Полный код: `scripts/de-with-aws-code/ch14_practice.sql`.

### Шаг 1. Создаём таблицу файлов

В таблице `data_files` каждая строка — один файл данных со статистикой, как в `manifest`: категория, число строк, min и max `amount`, в каком snapshot файл добавлен и в каком убран. Макрос `visible(s)` показывает файлы, видимые в snapshot `s`: это и есть `time travel`.

```sql
CREATE TABLE data_files AS
SELECT * FROM (VALUES
  ('f1', 'Action',      40,    5.0,   180.0, 1, 3),
  ('f2', 'Action',      35,   20.0,   950.0, 1, 3),
  ('f3', 'Documentary', 20,    8.0,   240.0, 1, 2),
  ('f4', 'Documentary', 25,   15.0,   410.0, 1, 2),
  ('f5', 'Comedy',      30,    4.0,  1320.0, 1, 3),
  ('f6', 'Comedy',      30,   12.0,   600.0, 1, 3),
  ('f7', 'Action',      75,    5.0,   950.0, 3, NULL),
  ('f8', 'Comedy',      60,    4.0,  1320.0, 3, NULL)
) t(file_id, category, row_count, min_amount, max_amount, added_in, removed_in);

CREATE MACRO visible(s) AS TABLE
SELECT * FROM data_files
WHERE added_in <= s AND (removed_in IS NULL OR removed_in > s);
```

### Шаг 2. Проверяем

В snapshot 1 данные вставлены, в snapshot 2 удалена категория `Documentary`, а в snapshot 3 `OPTIMIZE` склеил файлы. Число строк после snapshot 2 должно упасть на 45 и не измениться после `OPTIMIZE`.

```sql
SELECT 1 AS snapshot, count(*) AS files, sum(row_count) AS row_count FROM visible(1)
UNION ALL SELECT 2, count(*), sum(row_count) FROM visible(2)
UNION ALL SELECT 3, count(*), sum(row_count) FROM visible(3);
```

```text
┌──────────┬───────┬───────────┐
│ snapshot │ files │ row_count │
│  int32   │ int64 │  int128   │
├──────────┼───────┼───────────┤
│        1 │     6 │       180 │
│        2 │     4 │       135 │
│        3 │     2 │       135 │
└──────────┴───────┴───────────┘
```

### Задания

1. Сколько строк категории `Documentary` было в snapshot 1? Сейчас их нет, но `time travel` их показывает.

<details><summary>Решение</summary>

```sql
SELECT category, sum(row_count) AS row_count FROM visible(1)
WHERE category = 'Documentary' GROUP BY category;
```

```text
┌─────────────┬───────────┐
│  category   │ row_count │
│   varchar   │  int128   │
├─────────────┼───────────┤
│ Documentary │        45 │
└─────────────┴───────────┘
```

В snapshot 1 файлы `f3` и `f4` ещё видны (20 + 25 строк).

</details>

2. В текущем snapshot запрос ищет `amount > 1000`. Сколько файлов надо читать, если смотреть только на `max_amount`?

<details><summary>Решение</summary>

```sql
SELECT count(*) AS files_to_scan, (SELECT count(*) FROM visible(3)) AS files_total
FROM visible(3) WHERE max_amount > 1000;
```

```text
┌───────────────┬─────────────┐
│ files_to_scan │ files_total │
│     int64     │    int64    │
├───────────────┼─────────────┤
│             1 │           2 │
└───────────────┴─────────────┘
```

У файла `f7` максимум 950, его читать не нужно. Это `pruning` по метаданным.

</details>

3. Таблица получает 3 snapshot в день, прошло 40 дней (120 snapshot). Свойства `VACUUM`: максимальный возраст 31 день, минимум 100 snapshot. Сколько snapshot останется и какой возраст у самого старого?

<details><summary>Решение</summary>

```sql
WITH snaps AS (
  SELECT s AS snapshot_id, 40 - (s - 1) // 3 AS age_days
  FROM generate_series(1, 120) t(s)
), ranked AS (
  SELECT *, row_number() OVER (ORDER BY snapshot_id DESC) AS rn FROM snaps
)
SELECT count(*) AS kept, max(age_days) AS oldest_kept_age_days
FROM ranked WHERE age_days <= 31 OR rn <= 100;
```

```text
┌───────┬──────────────────────┐
│ kept  │ oldest_kept_age_days │
│ int64 │        int64         │
├───────┼──────────────────────┤
│   100 │                   34 │
└───────┴──────────────────────┘
```

По возрасту остались бы 93 snapshot, но минимум 100 сильнее. Поэтому история идёт глубже 31 дня, до 34 дней.

</details>

### Python: COW и MOR на маленькой таблице

Скрипт `scripts/de-with-aws-code/ch14_cow_vs_mor.py` повторяет пример автора с 12 `partition` (12 GB) и показывает на 8 строках, как `MOR` склеивает базовые файлы с `delete file` и файлом обновлений.

```python
"""COW и MOR: удаляем и меняем записи в маленькой таблице заказов."""
import pandas as pd

# Часть 1. Арифметика книги: удаляем одного покупателя из 12 месячных partition.
# В каждом partition записи покупателя лежат в одном файле размером 1 GB.
months, file_gb = 12, 1
print(f"COW: перезаписать {months * file_gb} GB; MOR: записать только маленький delete-файл")

# Часть 2. Маленькая модель: 4 файла по 2 строки.
orders = pd.DataFrame({
    "order_id": range(1, 9),
    "user": ["ann", "bob", "ann", "cid", "bob", "dan", "cid", "dan"],
    "amount": [10, 20, 30, 40, 50, 60, 70, 80],
})
files = {f"data-{i}.parquet": orders.iloc[2 * i:2 * i + 2] for i in range(4)}

# COW: находим файлы, где есть строки bob, и переписываем эти файлы целиком.
cow = {}
rewritten = 0
for name, df in files.items():
    if (df["user"] == "bob").any():
        cow[name.replace(".parquet", "-v2.parquet")] = df[df["user"] != "bob"]
        rewritten += 1
    else:
        cow[name] = df
print(f"COW: переписано файлов {rewritten} из {len(files)}")

# MOR: старые файлы не трогаем. Пишем delete-файл с id удалённых строк
# и новый файл с обновлённой строкой (заказ 3: amount 30 -> 99).
ids_deleted = orders.loc[orders["user"] == "bob", "order_id"].tolist() + [3]
delete_file = pd.DataFrame({"order_id": ids_deleted})
update_file = pd.DataFrame({"order_id": [3], "user": ["ann"], "amount": [99]})
print(f"MOR: переписано файлов 0, добавлено 2 маленьких файла: delete ({len(delete_file)} id) и update ({len(update_file)} строка)")

# Чтение MOR: склеиваем базовые файлы, delete-файл и update-файл.
base = pd.concat(files.values())
merged = pd.concat([base[~base["order_id"].isin(delete_file["order_id"])], update_file])
merged = merged.sort_values("order_id").reset_index(drop=True)
print(merged.to_string(index=False))

# Compaction: пишем склеенный результат как новый базовый файл. Delete-файл больше не нужен.
print(f"После compaction: строк {len(merged)}, delete-файлов 0")
```

```text
COW: перезаписать 12 GB; MOR: записать только маленький delete-файл
COW: переписано файлов 2 из 4
MOR: переписано файлов 0, добавлено 2 маленьких файла: delete (3 id) и update (1 строка)
 order_id user  amount
        1  ann      10
        3  ann      99
        4  cid      40
        6  dan      60
        7  cid      70
        8  dan      80
После compaction: строк 6, delete-файлов 0
```

### Python: мини-модель метаданных Iceberg

Скрипт `scripts/de-with-aws-code/ch14_mini_iceberg.py` моделирует цепочку из главы: commit создаёт новый `metadata.json` (его номер растёт), `manifest list` и `manifest`. `time travel` читает старый snapshot, `OPTIMIZE` склеивает файлы, `VACUUM` удаляет файлы старых snapshot. Чисел автора тут нет, это учебная модель.

```python
"""Мини-модель метаданных Iceberg: каталог, metadata.json, manifest list, manifest, файлы данных."""
import uuid


def uid(label):
    return uuid.uuid5(uuid.NAMESPACE_DNS, label).hex[:6]


class Table:
    def __init__(self):
        self.metadata = [f"00000-{uid('meta0')}.metadata.json"]  # по одному на commit
        self.snapshots = []   # {id, ts, op, list}
        self.lists = {}       # manifest list -> имена manifest
        self.manifests = {}   # manifest -> [(статус, файл данных)]
        self.storage = {}     # файлы данных: имя -> строк
        self.clock = 0

    def commit(self, op, added=None, removed=()):
        self.clock += 1
        sid = len(self.snapshots) + 1
        added = added or {}
        self.storage.update(added)
        manifest = f"m{sid}-{uid('m' + str(sid))}.avro"
        self.manifests[manifest] = [("added", f) for f in added] + [("deleted", f) for f in removed]
        parent = self.lists[self.snapshots[-1]["list"]] if self.snapshots else []
        mlist = f"snap-{sid}-{uid('l' + str(sid))}.avro"
        self.lists[mlist] = parent + [manifest]
        self.snapshots.append({"id": sid, "ts": self.clock, "op": op, "list": mlist})
        self.metadata.append(f"{len(self.metadata):05d}-{uid('meta' + str(len(self.metadata)))}.metadata.json")

    def live(self, snap):
        files = {}
        for m in self.lists[snap["list"]]:
            for status, f in self.manifests[m]:
                files[f] = status == "added"
        return [f for f, ok in files.items() if ok]

    def vacuum(self, max_age, min_keep):
        keep = [s for s in self.snapshots if self.clock - s["ts"] <= max_age]
        keep = self.snapshots[-min_keep:] if len(keep) < min_keep else keep
        used = {f for s in keep for f in self.live(s)}
        self.storage = {f: n for f, n in self.storage.items() if f in used}
        self.snapshots = keep
        self.metadata.append(f"{len(self.metadata):05d}-{uid('meta' + str(len(self.metadata)))}.metadata.json")

    def show(self, title):
        cur = self.live(self.snapshots[-1]) if self.snapshots else []
        print(f"{title:<10} metadata: {self.metadata[-1][:5]}  snapshots: {len(self.snapshots)}  "
              f"файлов в snapshot: {len(cur)}  файлов в хранилище: {len(self.storage)}")


t = Table()
t.show("create")
t.commit("append", {f"{c}-{i}.parquet": n for c, rows in
                    {"action": (3, 1), "comedy": (2, 2), "docs": (1, 1)}.items()
                    for i, n in enumerate(rows)})
t.show("insert")
t.commit("delete", removed=[f for f in t.storage if f.startswith("docs")])
t.show("delete")
before = t.snapshots[0]
print("time travel, snapshot 1:", sum(t.storage[f] for f in t.live(before)), "строк;",
      "сейчас:", sum(t.storage[f] for f in t.live(t.snapshots[-1])), "строк")
t.commit("replace", {"action-all.parquet": 4, "comedy-all.parquet": 4},
         removed=[f for f in t.live(t.snapshots[-1])])
t.show("optimize")
t.vacuum(max_age=0, min_keep=1)
t.show("vacuum")
print("оставшиеся файлы:", sorted(t.storage))
```

```text
create     metadata: 00000  snapshots: 0  файлов в snapshot: 0  файлов в хранилище: 0
insert     metadata: 00001  snapshots: 1  файлов в snapshot: 6  файлов в хранилище: 6
delete     metadata: 00002  snapshots: 2  файлов в snapshot: 4  файлов в хранилище: 6
time travel, snapshot 1: 10 строк; сейчас: 8 строк
optimize   metadata: 00003  snapshots: 3  файлов в snapshot: 2  файлов в хранилище: 8
vacuum     metadata: 00004  snapshots: 1  файлов в snapshot: 2  файлов в хранилище: 2
оставшиеся файлы: ['action-all.parquet', 'comedy-all.parquet']
```

После `delete` файлов в хранилище всё ещё шесть: удалённые файлы остались для `time travel`. После `optimize` их восемь. Только `vacuum` оставляет два.

## Вопросы для самопроверки

1. Почему на озере с Hive нельзя быстро удалить одну строку и чем это опасно для читателей?
2. Чем `COW` отличается от `MOR`? Для какой нагрузки вы выберете каждый и что нужно запускать регулярно при `MOR`?
3. Как три уровня метаданных Iceberg помогают читать меньше файлов, чем Hive?
4. Почему после `DELETE` в Iceberg данные ещё можно прочитать и что нужно сделать, если запись надо удалить по требованию покупателя?
5. Вы поставили максимальный возраст snapshot 31 день, а минимум 100, при трёх snapshot в день. Сколько дней истории останется?
6. Какой сервис AWS подойдёт для чтения таблиц Iceberg, которые защищены правами Lake Formation, а какой не подойдёт?

Предыдущая: [AI и машинное обучение](/book-summaries/engineering/data-engineering-with-aws/13-ai-and-ml/). Следующая: [Стратегия data mesh](/book-summaries/engineering/data-engineering-with-aws/15-data-mesh/).
