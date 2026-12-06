---
title: "Data Engineering with AWS, глава 16: Современная платформа данных на AWS"
head:
  - tag: title
    content: "Платформа данных на AWS: DataOps и CI/CD | Инжиниринг Данных"
description: "Конспект главы 16 Data Engineering with AWS на русском. Цели платформы данных, build или buy, SDLF, DataOps, CloudFormation, CodeCommit и CodePipeline."
sidebar:
  order: 16
  label: "16. Платформа данных на AWS"
tags:
  - books
  - aws
  - dataops
---

**Главная мысль:** хорошая платформа данных гибкая, масштабируемая, управляемая, безопасная и простая в использовании. Её можно купить, собрать из сервисов AWS или взять за основу open source. Надёжной её делает DataOps: код инфраструктуры и преобразований живёт в Git и выкладывается автоматически, а за работой следят дашборды, алерты и логи.

## О чём глава

В [главе 15](/book-summaries/engineering/data-engineering-with-aws/15-data-mesh/) центральная команда платформы строила основу для `data mesh`. Теперь автор собирает всё вместе: как из знакомых сервисов сложить платформу, которой пользуются и `data producer`, и `data consumer`. Глава не претендует на полное руководство. Это обзор и одно практическое упражнение.

- какие цели у современной платформы данных;
- что выбрать: купить, собрать или взять open source (и что такое SDLF);
- DataOps: автоматизация и observability;
- сервисы AWS для DataOps: CloudFormation, CDK, CodeCommit, CodeBuild, CodePipeline;
- практика: Glue job выкладывается автоматически после `git push`.

![Пять целей современной платформы данных и способы их достичь](/assets/data-engineering-with-aws/ch16-platform-goals.png)

Схема показывает пять целей платформы (верхний ряд) и то, чем каждая обеспечивается (нижний ряд).

## Цели современной платформы данных

Платформа даёт командам общее место, где они загружают данные (структурированные и полуструктурированные, пакетами и потоком), обрабатывают их и создают новые `data product` через объединение наборов. В платформу входят также `data governance`, каталог данных и простой обмен наборами между доменами. Автор выделяет пять целей.

### Гибкая и agile платформа

Всё вокруг меняется: появляются новые форматы таблиц вроде Apache Iceberg, новые подходы вроде `data mesh`, новые сервисы AWS. Во втором издании книги три новые главы и множество обновлений: EMR Serverless, Bedrock, поддержка Iceberg в Redshift, Ray в Glue, DataZone. Поэтому платформа должна легко принимать новое, а значит и разрабатываться гибко, короткими итерациями. Об этом дальше, в разделе про DataOps.

### Масштабируемая платформа

Начинать лучше с `MVP` (минимально жизнеспособного продукта) или, как говорят некоторые, `MLP` (минимально «любимого» продукта): в нём только самые важные функции, а остальные добавляются позже. Так же поэтапно подключают домены: сначала один, потом остальные. Но масштабироваться платформа должна с первого дня. В начале у вас, возможно, пара наборов по несколько сотен GB, а через время будут сотни TB.

Облако это упрощает. Bucket в Amazon S3 вмещает и сотни GB, и сотни TB без дополнительной настройки. Так же ведут себя большинство `serverless`-сервисов. Например, Kinesis в режиме on-demand сам подстраивается под трафик. Поэтому `serverless` автор называет главным помощником масштабирования.

### Платформа с хорошим governance

Платформа обязана поддерживать `data governance` для всех данных. В `data mesh` это федеративный вычислительный governance: центральная группа из представителей доменов задаёт минимальные стандарты, например соблюдение законов о данных. Каждый домен их выполняет и может добавить свои правила. Платформа должна поддерживать оба уровня. Автор подчёркивает: governance входит в `MVP`, а не добавляется потом.

### Безопасная платформа

Безопасность — часть governance, но её выделяют отдельно из-за важности. Данные шифруются и на диске (`at rest`), и при передаче (`in transit`). Доступ даётся только авторизованным людям и только в нужном объёме, а не ко всей системе. Все обращения к данным пишутся в логи, чтобы служба безопасности могла проводить аудит. Ещё одно применение: Amazon Macie находит `PII` в файлах, чтобы их защитили.

### Простая в использовании self-service платформа

Даже agile, масштабируемая, управляемая и безопасная платформа не приживётся, если ей трудно пользоваться. Нужны два вида усилий. Организационные: команда, которая помогает доменам подключиться, и хорошая документация. Технические: платформа удобна сама по себе. После подключения команды сами добавляют `data product`, подписываются на чужие и делают большинство задач. Цель такая: загрузить, преобразовать, применить правила, зарегистрировать в каталоге и найти чужие данные без тикетов в команду платформы.

## Собрать или купить платформу

Вопрос «собрать или купить» возникает везде. Мало кто строит собственную электростанцию, но многие пишут свой сайт и мобильное приложение. HR, CRM и ERP обычно покупают у вендоров. С платформой данных выбор тоже есть.

### Покупка платформы

Купленная платформа даёт движок обработки и запросов и большинство нужных компонентов, а остальное (BI, загрузку из баз) вы подключаете сами. Автор берёт два самых известных примера: Databricks Lakehouse Platform и Snowflake. Обычно в такую платформу входят четыре компонента.

| Компонент | Что это | Примеры |
|---|---|---|
| Хранение | Данные при загрузке переводятся в оптимизированный формат, обычно поверх объектного хранилища вроде S3 | свой колоночный формат Snowflake; открытый Delta Lake у Databricks |
| Движок преобразований | ETL/ELT-задачи на SQL и Python (включая PySpark) | Databricks: Spark или SQL; Snowflake: в основном SQL |
| Редактор запросов | SQL-редактор или notebook, с графиками результатов | у обоих вендоров |
| Сервисы данных | каталог, `data sharing`, `clean room` для безопасного объединения данных с данными партнёра | Unity Catalog, Delta Share, Snowflake Secure Data Sharing |

Даже с купленной платформой вы почти наверняка интегрируете сторонние инструменты: потоки из Kinesis Data Streams или Amazon MSK, сервисы загрузки (Upsolver, Striim, Matillion, Fivetran), BI-инструменты вроде QuickSight или Tableau.

**Когда покупать.** Главный плюс: вендор уже собрал и связал компоненты. Запуск проще, а нужных навыков меньше, что очень важно для организаций без инженерной команды. Кроме того, такие платформы обычно работают в нескольких облаках: AWS, Azure и GCP. Это полезно, если разные команды уже выбрали разные облака.

Минусы автор называет прямо.

- Вы ограничены возможностями вендора. После вложений перейти на другую платформу очень трудно, поэтому оценивайте, сможет ли вендор обслуживать вас 5–10 лет.
- Покупка часто дороже эквивалентных облачных сервисов: вы платите за интеграцию, управление и поддержку. Смотрите, за что вендор берёт надбавку (например, за продвинутые функции), и считайте стоимость на годы вперёд с учётом роста данных.

### Сборка платформы из сервисов AWS

Альтернатива: собрать платформу из облачных сервисов, о которых говорилось в книге.

- **Хранение:** S3 и один из современных открытых форматов таблиц, например Iceberg (см. [главу 14](/book-summaries/engineering/data-engineering-with-aws/14-transactional-data-lakes/)). Для небольших проектов, где команда сильна в SQL, подойдёт Redshift (в узлах RA3 данные всё равно лежат в S3).
- **Движок преобразований:** Spark в Glue или EMR, Python и pandas в Lambda для лёгких задач, SQL в Athena или Redshift.
- **Редактор запросов:** Redshift Query Editor или Athena.
- **Сервисы данных:** Lake Formation и DataZone служат техническим и бизнес-каталогом. Lake Formation ещё управляет доступом и обменом между аккаунтами. AWS Clean Rooms безопасно делится данными из S3 с партнёрами, а AWS Data Exchange даёт доступ к данным сторонних поставщиков.

![Три пути к платформе данных: купить, собрать, взять open source](/assets/data-engineering-with-aws/ch16-build-vs-buy.png)

На схеме три колонки: что даёт путь, чем хорош и чем плох.

**Когда собирать.** Вы свободны в выборе компонентов, а облачные сервисы часто дешевле. Платформу можно подгонять под бизнес и проще менять по частям. Но инженеры нужны в любом случае: и для купленной платформы они пишут бизнес-логику и интегрируют загрузку и BI. Если же вы строите сами, то ещё и связываете между собой Glue, Lambda, Lake Formation, DataZone и другие сервисы.

Сборка подходит компаниям, где есть универсальные разработчики и DevOps. В стартапах бюджет мал, и можно начать дёшево, а потом расти. В больших компаниях разные подразделения уже используют разные аналитические инструменты, и интегрировать их в свою платформу проще, чем заставлять всех перейти на одного вендора. Компаниям среднего размера без разработчиков и DevOps разумнее купить платформу, а внедрение поручить вендору или его партнёру.

### Третий путь: open source платформа

Компромисс: взять open source платформу. Это ближе к сборке: исходники берут из GitHub, а инженеры настраивают и дорабатывают платформу. Коннекторов ко всем источникам обычно нет, их тоже делает команда. Зато команда сразу получает зрелую основу с множеством функций и может подстроить её под бизнес.

### Serverless Data Lake Framework (SDLF)

`SDLF` — это open source проект AWS Professional Services, который ускоряет внедрение корпоративных `data lake` на AWS. В нём есть готовые шаблоны для `pipeline`. Его используют крупные организации: Formula 1, Amazon retail в Ирландии, Naranja Finance в Аргентине. Фреймворк реализует три практики.

- **Infrastructure as Code и контроль версий.** База SDLF, настройки и преобразования управляются через CI/CD и репозиторий. Ручных действий в консоли нет, а все изменения хранятся в репозитории.
- **Масштабирование через `serverless`.** Такие сервисы легко растут от малых объёмов данных к большим. Платить приходится только за работающие задачи, простой ничего не стоит.
- **Мониторинг и алерты.** Мониторинг на ELK stack, алерты на CloudWatch alarms.

Для SDLF нужны навыки DevOps. Он не замена Databricks или Snowflake, а способ быстрее и правильнее собрать платформу самим.

![Слои SDLF: от общих основ до преобразований](/assets/data-engineering-with-aws/ch16-sdlf-layers.png)

Схема читается слева направо: общий фундамент, команда, набор данных, `pipeline` из стадий, преобразование.

Основные понятия SDLF:

- **Foundations** — общий слой для всех команд и `pipeline`: S3 buckets, таблицы DynamoDB (конфигурация и метаданные о запусках) и ELK stack для мониторинга.
- **Teams** — ресурсы одной команды (подразделения или его части): наборы данных, преобразования, `pipeline` и репозитории кода.
- **Datasets** — логическая группа данных: одна таблица или вся база. Например, таблицы из реляционной базы или файлы из IoT-потока завода.
- **Pipelines** — логическое описание ETL. Команда создаёт их для разных наборов. `Pipeline` делится на стадии: Stage A (лёгкое преобразование одного файла) и Stage B (тяжёлое: объединение наборов, бизнес-логика). `Orchestration` делают AWS Step Functions: у каждой стадии свой workflow.
- **Transformations** — сами преобразования: перевод в Parquet, join, агрегаты. Например, workflow запускает Glue job с бизнес-логикой, затем Glue crawler заносит новые данные в Glue Data Catalog. Преобразование — это Spark-код, который выполняет Glue job.

## DataOps как подход к построению платформ

`DataOps` — термин как минимум с 2015 года. Так называют agile-подход к созданию платформ и `data product`, заимствованный из DevOps. DevOps изменил разработку ПО, DataOps меняет создание `data product`. Точного определения нет: как и с `data lake` и `data mesh`, его смысл у разных людей разный и меняется. Автор берёт два ключевых аспекта: автоматизацию и `observability`.

### Автоматизация и observability

Суть DataOps такова. Развёртывание платформы и её обновления автоматизированы. То же с развёртыванием кода преобразований. Инфраструктура и логика преобразований хранятся как код под контролем версий. Мониторинг и алерты тоже автоматические: если Lambda, запускаемая событием вроде прихода нового файла, не выполнилась, инженер платформы получает алерт. Если сбой вызвала ошибка в коде функции, то алерт получает дата-инженер.

Нужны и дашборды. Инженер платформы быстро видит пропускную способность Kinesis Data Streams или число запусков Lambda. Дата-инженер видит статус своего `pipeline`. При сбое логи легко открыть и найти причину.

Ещё один фактор успеха: agile. Команды работают короткими спринтами и постоянно развивают платформу и продукты, а не планируют релизы на месяцы.

### Автоматизация инфраструктуры и кода

Инфраструктуру (кластер Snowflake или Redshift, Glue job, Kinesis Data Stream) не создают руками в консоли или командной строкой, а описывают в инструменте развёртывания. Два основных инструмента: Terraform (HashiCorp) и CloudFormation (сервис AWS).

Код преобразований (Glue job, Databricks job, SQL в Snowflake или Redshift) хранят и выкладывают из репозитория с контролем версий: GitHub, GitLab, AWS CodeCommit, Bitbucket, Azure DevOps. Разработчики пишут unit-тесты, и `pipeline` выкладки запускает их. Рекомендуют также сканировать код на уязвимости.

Кто-то скажет, что это усложняет выкладку. Автор возражает: выкладка становится надёжнее и безопаснее, и это касается обновлений и инфраструктуры, и кода преобразований. Если обновление не удалось, весь код лежит в системе контроля версий, поэтому откат к прошлой версии делается быстро.

Пример из книги. Код Glue job пишут прямо в консоли AWS, потом другой инженер правит его там же. Истории изменений нет, а менять код может любой без согласования. Если же код лежит в CodeCommit или GitHub, каждая версия сохранена, а перед выкладкой можно требовать проверку коллег и инженера по безопасности. Код сначала проверяют в dev, потом `pipeline` продвигает его в QA и production.

### Автоматизация observability

`Observability` — это возможность следить за текущим состоянием, замечать тенденции, которые предвещают проблемы, и докапываться до причины сбоя. Для этого три инструмента.

| Инструмент | Для чего | Пример |
|---|---|---|
| Дашборды | видеть показатели (KPI) здоровья системы в реальном времени | CloudWatch для SQS: растёт ли очередь; в Airflow: когда последний раз запускался каждый DAG |
| Алерты | автоматически сообщать о сбоях | CloudWatch alarm шлёт письмо или SMS, если очередь выше порога; Airflow SLA шлёт письмо, если задача идёт дольше договорённого |
| Логи | искать причину, когда что-то сломалось («а оно сломается») | CloudWatch Logs или Amazon OpenSearch с расширенным поиском |

Для изучения DataOps автор советует бесплатный курс The Fundamentals of DataOps с сертификацией от DataKitchen.

## Сервисы AWS для DataOps

### Развёртывание инфраструктуры

**AWS CloudFormation.** Ресурсы AWS описываются в шаблоне (YAML или JSON) и разворачиваются автоматически. Если инфраструктуру нужно изменить, вы правите шаблон и разворачиваете снова, а CloudFormation обновляет ресурсы «умно», то есть меняет только нужное. Вот простой шаблон для Glue job:

```yaml
# не запускается: нужен аккаунт AWS
AWSTemplateFormatVersion: '2010-09-09'
Resources:
  GlueSampleJob:
    Type: AWS::Glue::Job
    Properties:
      Role: DataEngGlueCWS3CuratedZoneRole
      Description: Glue job to denormalize film and category tables
      Command:
        Name: glueetl
        ScriptLocation: "s3://my-glue-assets/scripts/film_category.py"
      WorkerType: G.1X
      NumberOfWorkers: 2
      GlueVersion: "3.0"
      Name: Film Category Denormalization via CFN
```

Этот шаблон создаёт job «денормализация фильмов и категорий» из [главы 7](/book-summaries/engineering/data-engineering-with-aws/07-transforming-data/), только без Glue Studio. В шаблон можно передавать параметры при развёртывании, поэтому один и тот же шаблон работает в dev, test и production. Через параметры задают путь к скрипту (свой bucket в каждой среде) и размер: `WorkerType` и `NumberOfWorkers` меньше в dev и больше в production. Ниже локальная модель того, как параметры подставляются в шаблон (это не настоящий CloudFormation):

```python
"""Глава 16: как CloudFormation подставляет параметры в шаблон Glue job.

Шаблон книги записан как словарь (CloudFormation принимает и JSON).
Функция resolve заменяет {"Ref": ...} значениями параметров.
Это учебная модель, а не настоящий CloudFormation.
"""
import json

TEMPLATE = {
    "Parameters": {
        "JobName": {"Default": "streaming_views_by_category"},
        "IAMRoleName": {"Default": "DataEngGlueCWS3CuratedZoneRole"},
        "ScriptLocation": {"Default": "s3://data-product-film-demo/glueETL_code/job.py"},
        "NumberOfWorkers": {"Default": 2},
    },
    "Resources": {
        "GlueJob": {
            "Type": "AWS::Glue::Job",
            "Properties": {
                "Name": {"Ref": "JobName"},
                "Role": {"Ref": "IAMRoleName"},
                "Command": {"Name": "glueetl", "ScriptLocation": {"Ref": "ScriptLocation"}},
                "WorkerType": "G.1X",
                "NumberOfWorkers": {"Ref": "NumberOfWorkers"},
                "GlueVersion": "3.0",
            },
        }
    },
}


def resolve(node, params):
    if isinstance(node, dict):
        if set(node) == {"Ref"}:
            return params[node["Ref"]]
        return {k: resolve(v, params) for k, v in node.items()}
    return node


def deploy(template, overrides=None):
    params = {name: spec["Default"] for name, spec in template["Parameters"].items()}
    params.update(overrides or {})
    return resolve(template["Resources"], params)["GlueJob"]["Properties"]


def diff(old, new, path=""):
    for key in old:
        if isinstance(old[key], dict):
            diff(old[key], new[key], f"{path}{key}.")
        elif old[key] != new[key]:
            print(f"изменилось {path}{key}: {old[key]} -> {new[key]}")


if __name__ == "__main__":
    dev = deploy(TEMPLATE)
    prod = deploy(TEMPLATE, {"NumberOfWorkers": 10, "ScriptLocation": "s3://data-product-film-prod/glueETL_code/job.py"})
    print("dev: ", json.dumps(dev["Command"]), "workers =", dev["NumberOfWorkers"])
    print("prod:", json.dumps(prod["Command"]), "workers =", prod["NumberOfWorkers"])
    print("--- коммит: NumberOfWorkers 2 -> 3, pipeline обновляет stack ---")
    diff(dev, deploy(TEMPLATE, {"NumberOfWorkers": 3}))
```

Вывод:

```text
dev:  {"Name": "glueetl", "ScriptLocation": "s3://data-product-film-demo/glueETL_code/job.py"} workers = 2
prod: {"Name": "glueetl", "ScriptLocation": "s3://data-product-film-prod/glueETL_code/job.py"} workers = 10
--- коммит: NumberOfWorkers 2 -> 3, pipeline обновляет stack ---
изменилось NumberOfWorkers: 2 -> 3
```

Если платформа целиком на AWS, подойдёт CloudFormation. А для мультиоблака или для автоматизации не-AWS сервисов вроде Snowflake и Databricks есть Terraform: он работает и с AWS, и с другими ресурсами.

**AWS Cloud Development Kit (CDK).** CDK описывает ресурсы на обычных языках: TypeScript, JavaScript, Python, Java, C#/.NET, Go. Из вашего кода CDK создаёт шаблон CloudFormation с best practices. Выгоды:

- высокоуровневые конструкции с безопасными настройками по умолчанию: в документации AWS 13 строк на Python дают шаблон больше чем на 500 строк;
- можно использовать обычные приёмы программирования: параметры, условия, циклы;
- существующие шаблоны CloudFormation можно импортировать и переносить в CDK по одному;
- код платформы можно держать в одном месте вместе с кодом преобразований и CI/CD.

В книге есть ссылка на блог AWS: как с помощью CDK построить CI/CD для `pipeline` на Glue. Подробно CDK автор не разбирает.

### Управление кодом и его выкладка

Система контроля версий (`SCM`) хранит каждую версию файла и помогает разрешать конфликты, когда файл правят несколько человек. Это даёт четыре вещи. Можно откатиться к прежней версии и увидеть, кто что изменил. Несколько человек правят разные части одного файла и сливают изменения. А у администраторов есть центральная копия всего кода для резервного копирования. Самый популярный инструмент — Git (open source). Многие коммерческие `SCM` построены на нём, поэтому, освоив Git, вы легко перейдёте на любой из них.

**AWS CodeCommit.** Управляемый сервис для хранения Git-репозиториев. Он обеспечивает отказоустойчивость и высокую доступность, шифрует файлы, а через IAM разные пользователи получают разные права на разные репозитории. Можно завести репозиторий для кода платформы и по одному для каждого домена, где `data producer` хранят свои преобразования и `pipeline`. С CodeCommit работают Cloud9, Visual Studio, Eclipse, а Glue умеет хранить код job в CodeCommit или GitHub. Цена: 5 активных пользователей в месяц бесплатно (Free Tier), дальше $1 за пользователя в месяц, плюс лимиты хранилища и запросов Git.

> **Пояснение:** по данным AWS, с 2024 года CodeCommit не открывается новым клиентам. Для нового проекта возьмите GitHub или GitLab: CodePipeline умеет работать и с ними. Логика упражнения не меняется.

**AWS CodeBuild.** Управляемый сервис сборки: компилирует код, запускает unit-тесты, делает готовые пакеты. Например, он поднимает среду с публичным Docker-образом Glue из Amazon ECR, запускает тесты кода и при успехе записывает обновлённый код в S3.

**AWS CodePipeline.** Управляемый сервис непрерывной поставки (continuous delivery): автоматизирует шаги выкладки и обновления кода и инфраструктуры. Пример: `pipeline` просит CloudFormation обновить ресурсы по новому шаблону и запускается сам при каждом новом коммите в ветку репозитория CodeCommit. Другой пример: `data producer` фиксирует новый код Glue job в CodeCommit, `pipeline` запускает CodeBuild с unit-тестами и кладёт файл в S3. Glue job читает код из S3, поэтому при следующем запуске возьмёт последнюю версию. Книга ссылается на блог AWS с таким решением.

Идею unit-теста для Glue job можно проверить локально. Ниже тот же SQL, что в job книги, на DuckDB с сгенерированными данными, и тест, который CodeBuild запустил бы перед выкладкой:

```python
"""Глава 16: локальная версия Glue job «streams by category» и его unit-тест.

В книге job читает таблицу streaming_films из Glue Data Catalog, считает
стримы по категории фильма и пишет Parquet в S3. Здесь то же самое на DuckDB.
Данные генерируются с фиксированным seed.
"""
import random

import duckdb

CATEGORIES = ["Action", "Comedy", "Drama", "Sci-Fi"]


def make_streaming_films(con, n=200, seed=16):
    """Создаёт таблицу streaming_films: одна строка = один просмотр фильма."""
    rng = random.Random(seed)
    rows = [(i, rng.choice(CATEGORIES)) for i in range(1, n + 1)]
    con.execute("CREATE OR REPLACE TABLE streaming_films (stream_id INTEGER, category_name VARCHAR)")
    con.executemany("INSERT INTO streaming_films VALUES (?, ?)", rows)


def streams_by_category(con):
    """Тот же SQL, что в Glue job книги."""
    return con.execute(
        """
        SELECT category_name, count(category_name) AS streams
        FROM streaming_films
        GROUP BY category_name
        ORDER BY category_name
        """
    ).fetchall()


def test_streams_by_category():
    """Unit-тест: CodeBuild запускал бы такой тест перед выкладкой кода."""
    con = duckdb.connect()
    con.execute("CREATE TABLE streaming_films (stream_id INTEGER, category_name VARCHAR)")
    con.execute("INSERT INTO streaming_films VALUES (1,'Drama'),(2,'Drama'),(3,'Comedy')")
    assert streams_by_category(con) == [("Comedy", 1), ("Drama", 2)]
    print("unit-тест: ok")


if __name__ == "__main__":
    test_streams_by_category()
    con = duckdb.connect()
    make_streaming_films(con)
    for category, streams in streams_by_category(con):
        print(f"{category:<8} {streams}")
    total = con.execute("SELECT count(*) FROM streaming_films").fetchone()[0]
    print("всего стримов:", total)
```

Вывод:

```text
unit-тест: ok
Action   55
Comedy   47
Drama    41
Sci-Fi   57
всего стримов: 200
```

## Практика: автоматическая выкладка платформы и кода

Упражнение показывает, как с помощью сервисов AWS развернуть часть платформы. Репозиторий CodeCommit хранит ресурсы `data product` (скрипты Glue ETL и шаблоны CloudFormation), а два `pipeline` в CodePipeline выкладывают изменения. Нужны права на CloudFormation, CodeCommit, CodeDeploy, Glue и другие сервисы. Администратору аккаунта их хватает. Скрипты книги лежат в GitHub-репозитории книги, в папке Chapter16.

![Как commit в CodeCommit автоматически доходит до Glue job](/assets/data-engineering-with-aws/ch16-cicd-flow.png)

Слева репозиторий, справа результат. Один commit запускает оба `pipeline`: первый кладёт код в S3, второй обновляет stack CloudFormation.

### Шаг 1: среда Cloud9

Cloud9 — это браузерная IDE на управляемом EC2. В ней уже есть AWS CLI и Git.

1. В консоли AWS откройте Cloud9 и нажмите Create environment.
2. Задайте имя `dataeng-ide`, тип New EC2 instance, размер `t2.micro` (если его нет, подождите или возьмите другой, но смотрите на цену). Остальное оставьте и нажмите Create.
3. Когда среда создастся (несколько минут), откройте IDE и проверьте Git командой `git --version`.
4. Укажите имя и email для коммитов, настройте credential helper для CodeCommit и создайте папку для репозиториев:

```sh
# не запускается: нужен аккаунт AWS (команды выполняются в Cloud9)
git config --global user.name "Ваше Имя"
git config --global user.email you@example.com
git config --global credential.helper '!aws codecommit credentialhelper $@'
git config --global credential.UseHttpPath true
mkdir git && cd git
```

> **Пояснение:** по данным AWS, Cloud9 тоже закрыт для новых клиентов. Те же команды выполнятся в любой среде, где есть AWS CLI и Git.

### Шаг 2: репозиторий CodeCommit

1. В консоли CodeCommit нажмите Create repository, имя `data-product-film`.
2. Скопируйте ссылку Clone HTTPS.
3. В Cloud9 выполните `git clone` с этой ссылкой и создайте две папки: `glueETL_code` для кода и `cfn_templates` для шаблонов.
4. Создайте bucket для `data product` (подставьте свои инициалы): `aws s3 mb s3://data-product-film-initials`.

### Шаг 3: код Glue job и шаблон CloudFormation

В папку `glueETL_code` кладётся PySpark-скрипт `Glue-streaming_views_by_category.py`. Он читает таблицу `streaming_films` из Glue Data Catalog, считает стримы по категории фильма на SparkSQL и пишет Parquet (snappy) в curated zone с обновлением каталога. Ниже его ядро. В книге в пути S3 нужно поставить имя вашего bucket curated zone.

```python
# не запускается: нужен аккаунт AWS (Glue, каталог и S3)
frame = glueContext.create_dynamic_frame.from_catalog(
    database="curatedzonedb", table_name="streaming_films")
frame.toDF().createOrReplaceTempView("streaming_films")
by_category = glueContext.sql(
    "SELECT category_name, count(category_name) streams "
    "FROM streaming_films GROUP BY category_name")
sink = glueContext.getSink(path="s3://<curated-zone-bucket>/streaming/top_categories",
    connection_type="s3", updateBehavior="UPDATE_IN_DATABASE",
    enableUpdateCatalog=True, compression="snappy")
sink.setCatalogInfo(catalogDatabase="curatedzonedb", catalogTableName="category_streams")
sink.setFormat("glueparquet")
sink.writeFrame(DynamicFrame.fromDF(by_category, glueContext, "out"))
```

В папку `cfn_templates` кладётся шаблон `CFN-glue_job-streams_by_category.cfn`. Он похож на шаблон выше, но берёт три параметра: `JobName`, `IAMRoleName` (роль из [главы 7](/book-summaries/engineering/data-engineering-with-aws/07-transforming-data/)) и `ScriptLocation` (путь к скрипту в bucket `data-product-film-initials`). Значения подставляются через `!Ref`.

Теперь файлы фиксируют в репозитории из каталога `data-product-film`: `git add .` добавляет файлы, `git commit -m "..."` готовит коммит с сообщением, `git push` отправляет его в CodeCommit. Автор предупреждает: при копировании команд из eBook или PDF кавычки могут заменяться на «умные», и команды не сработают.

### Шаг 4: `pipeline` для кода Glue

Glue job читает скрипт из S3, поэтому первый `pipeline` копирует репозиторий в bucket при любом изменении.

1. В CodePipeline нажмите Create pipeline, имя `data-product-film-resources`, роль по умолчанию.
2. Источник: AWS CodeCommit, репозиторий `data-product-film`, ветка по умолчанию (`master` или `main`), определение изменений через Amazon CloudWatch Events.
3. Build пропустите (Skip build stage).
4. Deploy: Amazon S3, bucket `data-product-film-initials`, опция Extract file before deploy.
5. Создайте `pipeline` и проверьте, что файлы появились в bucket.

### Шаг 5: `pipeline` для Glue job

Сначала нужно изменить роль IAM. При ручном развёртывании через консоль CloudFormation берёт права вашего пользователя. При автоматическом развёртывании через CodePipeline нужно указать роль IAM с правами на создание ресурсов, и CloudFormation должен уметь принять эту роль. Подойдёт `DataEngGlueCWS3CuratedZoneRole` из главы 7, но ей нужно два изменения.

1. В Trust relationships добавьте сервис `cloudformation.amazonaws.com` рядом с `glue.amazonaws.com` (действие `sts:AssumeRole`), чтобы CloudFormation мог принять роль.
2. В политике Permissions добавьте в `s3:GetObject` ресурс `arn:aws:s3:::data-product-film-initials/*`, чтобы job видел свой скрипт.

После этого создайте второй `pipeline` (`data-product-film-glue-streaming-views-by-category-job`). Источник и Build те же, что в шаге 4. В Deploy выберите AWS CloudFormation, режим Create or update a stack, имя stack, файл шаблона `cfn_templates/CFN-glue_job-streams_by_category.cfn` и роль `DataEngGlueCWS3CuratedZoneRole`. Когда `pipeline` отработает, в CloudFormation появится stack, а в Glue новый job. Его можно запустить и получить таблицу `top_categories`.

### Шаг 6: проверка

В CodeCommit откройте шаблон, нажмите Edit и увеличьте `NumberOfWorkers` с 2 до 3, затем заполните автора, email и сообщение и нажмите Commit changes. В CodePipeline `pipeline` перейдёт в состояние In progress. В CloudFormation на вкладке Events будет видно обновление, а в Glue на вкладке Job details появится 3 workers.

Итак, код под контролем Git, а любое изменение трансформации или конфигурации job выкладывается автоматически. Локальная модель этого обновления есть в скрипте выше: `diff` показывает единственное изменение `NumberOfWorkers: 2 -> 3`, ровно как CloudFormation показывает его в Events.

## Итоги главы

- Современная платформа данных должна быть гибкой, масштабируемой, с governance, безопасной и self-service.
- Масштабируемость обеспечивают `serverless`-сервисы AWS: S3 и Kinesis on-demand растут без настройки.
- Платформу начинают с `MVP`, в который сразу входят governance и безопасность.
- Купленная платформа (Databricks, Snowflake) проще в запуске и мультиоблачна, но дороже, а смена вендора очень трудна.
- Собранная из сервисов AWS платформа гибче и дешевле, но требует разработчиков, DevOps и интеграции компонентов.
- SDLF — компромисс: open source фреймворк AWS с IaC, `serverless` и мониторингом, который требует DevOps.
- DataOps сводится к автоматизации (инфраструктура и преобразования как код, `CI/CD`) и `observability` (дашборды, алерты, логи).
- Хранение кода в Git и выкладка через `pipeline` дают историю изменений, проверки перед выкладкой и быстрый откат.
- CloudFormation и CDK описывают инфраструктуру кодом, CodeCommit, CodeBuild и CodePipeline выкладывают её и код преобразований.

## Ключевые термины

| Термин | Значение |
|---|---|
| платформа данных | Система, где команды загружают, обрабатывают, каталогизируют и обменивают данные |
| `MVP` | Минимально жизнеспособный продукт: рабочая платформа с самыми нужными функциями |
| `DataOps` | Agile-подход к созданию платформ и `data product` на идеях DevOps |
| `observability` | Возможность видеть состояние системы, замечать тенденции и находить причины сбоев |
| `IaC` (`Infrastructure as Code`) | Инфраструктура, описанная кодом и хранящаяся в репозитории |
| `CI/CD` | Автоматическая сборка, проверка и выкладка изменений |
| `SDLF` | Open source фреймворк AWS Professional Services для `data lake` на `serverless` |
| `SCM` | Система контроля версий кода, например Git |
| CloudFormation | Сервис AWS: ресурсы описываются шаблоном YAML или JSON и разворачиваются автоматически |
| CDK | Описание ресурсов AWS на обычном языке программирования; создаёт шаблон CloudFormation |
| CodeCommit / CodeBuild / CodePipeline | Git-репозиторий, сборка с тестами и `pipeline` непрерывной поставки в AWS |

## Что это значит на практике

- Не создавайте Glue job в консоли руками: описывайте его шаблоном и храните в Git, тогда у изменений есть история и ревью.
- Пишите unit-тесты для преобразований и запускайте их в `pipeline` до выкладки, как это делает CodeBuild.
- Выносите в параметры то, что различается по средам: путь к скрипту, число workers, bucket.
- Настройте дашборд, алерт и поиск по логам до первого сбоя, а не после.
- Выбирая «купить или собрать», считайте стоимость на 5–10 лет и смотрите, есть ли у вас разработчики и DevOps.
- Закладывайте governance и безопасность в `MVP`: потом добавить их труднее.

## Вопросы для самопроверки

1. Почему автор включает governance в `MVP` платформы, а не добавляет потом?
2. Какие плюсы и минусы у покупки платформы вроде Databricks или Snowflake? Какой компании она подойдёт?
3. Чем SDLF отличается от купленной платформы и от платформы, собранной с нуля?
4. Какие три инструмента нужны для `observability`? Приведите пример каждого.
5. Что даёт хранение кода Glue job в Git по сравнению с правкой в консоли?
6. Зачем во втором `pipeline` нужна роль IAM, которой доверяет CloudFormation?

Предыдущая: [Стратегия data mesh](/book-summaries/engineering/data-engineering-with-aws/15-data-mesh/). Следующая: [Итоги и следующие шаги](/book-summaries/engineering/data-engineering-with-aws/17-wrapping-up/).
