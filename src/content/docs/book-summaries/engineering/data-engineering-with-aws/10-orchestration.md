---
title: "Data Engineering with AWS, глава 10: Оркестрация pipeline"
head:
  - tag: title
    content: "Оркестрация pipeline в AWS: Step Functions, Airflow, Glue | Инжиниринг Данных"
description: "Конспект главы 10 Data Engineering with AWS на русском. DAG, запуск по расписанию и по событию, retry, Glue workflows, MWAA, Step Functions, EventBridge."
sidebar:
  order: 10
  label: "10. Оркестрация pipeline"
tags:
  - books
  - orchestration
  - aws
---

**Главная мысль:** в продакшене нельзя запускать шаги `pipeline` руками. Нужен `orchestration`: он запускает шаги в нужном порядке, ведёт зависимости и по-разному реагирует на успех и сбой. В AWS для этого есть четыре варианта, а главный в главе — Step Functions.

## О чём глава

В прошлых главах мы строили загрузку, преобразование и витрины, но запускали их вручную. В [главе 5](/book-summaries/engineering/data-engineering-with-aws/05-architecting-pipelines/) мы рисовали общую схему `pipeline`, а в [главах 6](/book-summaries/engineering/data-engineering-with-aws/06-ingesting-batch-streaming/) и [7](/book-summaries/engineering/data-engineering-with-aws/07-transforming-data/) разбирали отдельные шаги. Теперь автор склеивает эти шаги в один автоматический процесс.

Темы главы: основные понятия (`DAG`, запуски, `manifest`, сбои и `retry`), четыре сервиса AWS для `orchestration` и упражнение на Step Functions, Lambda, SNS и EventBridge.

![Три способа запустить pipeline: по расписанию, по событию S3 через EventBridge и по manifest-файлу](/assets/data-engineering-with-aws/ch10-triggers.png)

Расписание не смотрит на данные, событие запускает `pipeline` сразу после прихода файла, а `manifest` ждёт конец пакета.

## Основные понятия orchestration

### Что такое pipeline и как им управлять

`Data pipeline` — это набор задач обработки данных, которые нужно выполнить в определённом порядке. Одни задачи идут друг за другом, другие могут идти параллельно. Порядок задач иначе называют `workflow`.

`Orchestration` — это автоматический запуск задач `pipeline`, управление зависимостями между ними и контроль, что `pipeline` стартует тогда, когда должен.

Автор советует делить `pipeline` на самые маленькие группы шагов, которые логично держать вместе. Пример с файлами от партнёров:

1. Первый `pipeline` проверяет присланный файл и, только если он корректный, переводит его в Parquet. Он работает для каждого из сотен партнёров.
2. Второй `pipeline` раз в день проверяет, что файлы пришли от всех, и запускает Spark job: объединить данные и обогатить их собственными данными компании.
3. Третий `pipeline` загружает обогащённые данные в `data warehouse`.


### Граф без циклов (DAG)

`DAG` (`directed acyclic graph`) — это набор узлов со связями, в котором поток идёт только в одну сторону и никогда не возвращается к раннему узлу. Слово «acyclic» как раз значит «без цикла».

![Простой DAG: A запускает B и C, B запускает F, B и C вместе запускают D, D запускает E](/assets/data-engineering-with-aws/ch10-dag.png)

Если граф описывает `pipeline`, то A запускает B и C, B запускает F, а D стартует, когда закончились и B, и C. Задача F не может вернуться к A, B или C: это нарушило бы условие «без цикла».

Не все инструменты требуют `DAG`. Apache Airflow не запустит `pipeline` с циклом, а AWS Step Functions допускает циклы в `state machine`.

### Как запустить pipeline

Есть два основных типа запуска: по расписанию и по событию.

- **По расписанию.** Раньше это был единственный способ запуска: раз в день, раз в час, раз в 15 минут. Для `batch` это до сих пор частый выбор. Второй `pipeline` из примера выше — запуск по расписанию.
- **По событию (`event-driven`).** `Pipeline` стартует в ответ на какое-то событие. Это сокращает задержку между появлением данных и их обработкой. Пример: данные приходят между 4 и 6 утра. По расписанию `pipeline` стартует в 6:00, а по событию уже в 5:00, если данные пришли. Первый `pipeline` из примера событийный. В AWS такие события поддерживаются хорошо, например запись файла в бакет Amazon S3.

### manifest-файлы как триггер

Слово `manifest` пришло из перевозок: так называют список грузов на корабле. В данных `manifest`-файл — это список файлов пакета.

Допустим, партнёр каждый час присылает сотни маленьких CSV. Запускать `pipeline` на каждый файл не хочется: лучше обработать весь пакет и превратить его в один Parquet. Тогда мы просим партнёра присылать в конце пакета `manifest`-файл. В нём перечислены имена файлов и, возможно, данные для проверки: размер или хеш SHA-256.

Дальше всё просто:

1. Событие S3 настроено только на файлы, имя которых начинается с `manifest`.
2. Первый шаг `pipeline` читает `manifest` и проверяет, что каждый файл на месте, а хеши совпадают.
3. После проверки job читает все файлы и пишет один Parquet.

Такой `pipeline` остаётся событийным. Он реагирует не на каждую загрузку, а на конец пакета. Локальный пример проверки по размеру и SHA-256: [ch10_manifest.py](https://github.com/surfalytics/dataengineer_ru/blob/main/scripts/de-with-aws-code/ch10_manifest.py).

### Как обработать сбой шага

При автоматическом запуске логи каждого шага должны быть под рукой, а сбои обрабатываться правильно.

**Частые причины сбоев:**

- **Проблемы с качеством данных.** Шаг ждёт CSV, а получил JSON. Это жёсткий сбой (`hard failure`): он не пройдёт, пока не исправят данные.
- **Ошибки в коде.** После обновления job в нём могла появиться синтаксическая или логическая ошибка. Тесты ловят не всё. Это тоже жёсткий сбой: нужно выкатить исправленный код.
- **Ошибки доступа к endpoint** (чтение из S3, запись в `data warehouse`). Если причина во временном сбое сети, это мягкий сбой (`soft failure`): его может исправить повтор. Если причина в нехватке прав, это жёсткий сбой, и повторять шаг сразу бессмысленно.
- **Ошибки зависимостей.** Задачу, от которой зависит шаг, называют `upstream job`, а зависящие от неё задачи — `downstream job`. Жёсткий сбой `upstream job` ломает и зависимые задачи. А если эта задача просто работает дольше обычного, это мягкий сбой: повтор может сработать позже.

При жёстком сбое работа останавливается (и, скорее всего, ломаются `downstream job`), пока человек не вмешается. Дата-инженер или оператор читает логи, находит сообщение об ошибке и исправляет причину, например выдаёт права.

Мягким сбоям помогает хорошая стратегия `retry`. Orchestrator, например Airflow и Step Functions, позволяет задать число повторов, интервал между ними и `backoff rate`. Такая схема называется `exponential backoff`: пауза между попытками растёт с каждой попыткой. В Step Functions параметр `BackOffRate` умножает задержку. При интервале 10 секунд и `BackOffRate` 1,5 второй повтор будет через 15 секунд, третий через 22,5 и так далее.

Два скрипта ниже показывают эти понятия на практике. Первый строит DAG с рис. 10.1 и показывает, какие задачи идут параллельно. Если добавить ребро из F в A, он сообщает о цикле.

```python
"""Глава 10: DAG из рис. 10.1. Порядок запуска по «волнам» и проверка цикла."""

EDGES = [("A", "B"), ("A", "C"), ("B", "F"), ("B", "D"), ("C", "D"), ("D", "E")]


def waves(edges):
    deps = {}  # задача -> задачи, от которых она зависит
    for up, down in edges:
        deps.setdefault(up, set())
        deps.setdefault(down, set()).add(up)
    done, result = set(), []
    while len(done) < len(deps):
        ready = sorted(t for t in deps if t not in done and deps[t] <= done)
        if not ready:
            raise ValueError("в графе есть цикл: это не DAG")
        result.append(ready)
        done |= set(ready)
    return result


for n, wave in enumerate(waves(EDGES), 1):
    print(f"волна {n}: {' '.join(wave)}  (эти задачи идут параллельно)")

try:
    waves(EDGES + [("F", "A")])  # F возвращается к A
except ValueError as err:
    print("с ребром F -> A:", err)
```

```text
волна 1: A  (эти задачи идут параллельно)
волна 2: B C  (эти задачи идут параллельно)
волна 3: D F  (эти задачи идут параллельно)
волна 4: E  (эти задачи идут параллельно)
с ребром F -> A: в графе есть цикл: это не DAG
```

Второй при мягком сбое повторяет шаг с `exponential backoff` и сразу останавливается на жёстком. Паузы только печатаются, а не выполняются.

```python
"""Глава 10: retry с exponential backoff. Мягкий сбой повторяем, жёсткий нет."""


class SoftError(Exception):
    """Временный сбой, например сеть."""


class HardError(Exception):
    """Сбой, который сам не пройдёт, например нет прав."""


def run_with_retry(step, interval=10, backoff_rate=1.5, max_retries=3):
    wait = interval
    for attempt in range(max_retries + 1):
        try:
            return step(attempt)
        except SoftError:
            if attempt == max_retries:
                raise
            print(f"  попытка {attempt + 1} не удалась, ждём {wait:g} с")
            wait *= backoff_rate


def flaky_network(attempt):  # первые две попытки падают
    if attempt < 2:
        raise SoftError("timeout")
    return "данные записаны"


def no_permission(attempt):
    raise HardError("AccessDenied")


print("мягкий сбой:")
print(" ", run_with_retry(flaky_network))
print("жёсткий сбой:")
try:
    run_with_retry(no_permission)
except HardError as err:
    print(f"  повторов нет, нужен человек: {err}")
```

```text
мягкий сбой:
  попытка 1 не удалась, ждём 10 с
  попытка 2 не удалась, ждём 15 с
  данные записаны
жёсткий сбой:
  повторов нет, нужен человек: AccessDenied
```

## Варианты orchestration в AWS

AWS даёт четыре варианта: два собственных `serverless`-движка (AWS Data Pipeline и AWS Step Functions), управляемый open-source проект Amazon MWAA и `orchestration` внутри сервиса, AWS Glue workflows. У каждого свои плюсы. При выборе автор советует смотреть, сколько сил уходит на управление, а также на удобство интеграции с вашим ETL-движком, логи, обработку ошибок, цену и независимость от платформы.

### AWS Data Pipeline

Это один из старейших сервисов AWS, он вышел в 2012 году. Сейчас он в режиме поддержки (`maintenance mode`), и новые `pipeline` на нём строить не советуют. В декабре 2022 года AWS обновил документацию и предложил переходить на AWS Glue, AWS Step Functions или Amazon MWAA.

### AWS Glue workflows

Мы знакомились с ними в [главе 3](/book-summaries/engineering/data-engineering-with-aws/03-aws-toolkit/). Glue `workflow` собирает `pipeline` из компонентов Glue: crawlers и ETL jobs. Он хорош, когда в `pipeline` только Glue. Пример из книги. Сначала `crawler` добавляет новые CSV в каталог, Spark job превращает их в Parquet, а второй `crawler` заносит Parquet в каталог. Затем параллельно идут два Glue job: один считает агрегаты и пишет их в DynamoDB, другой соединяет новые данные со справочными и создаёт обогащённый набор. В конце третий `crawler` добавляет этот набор в каталог, а Python Shell job шлёт уведомление об успехе или сбое.

Но многим `pipeline` нужны и другие сервисы: EMR для Hive или очередь SQS. Glue `workflow` не умеет вызывать их напрямую. Обходной путь — Glue Python Shell job, который через Boto3 обращается к другим сервисам. Но у такого шага меньше возможностей, и его сложнее отслеживать, чем прямой вызов сервиса. Если вы выходите за пределы Glue, смотрите на Step Functions или Airflow.

**Мониторинг и ошибки.** В Glue `workflow` есть графический интерфейс: видно, какой шаг упал, и можно продолжить `workflow` с этого шага после исправления. Механизма `retry` на уровне `workflow` нет, но число повторов можно задать в свойствах отдельного Glue job.

События по `workflow` целиком Glue не создаёт, но создаёт события по отдельным job. Например, `Glue Job State Change` приходит со статусом SUCCEEDED, FAILED, TIMEOUT или STOPPED. Через Amazon EventBridge на нужное событие можно повесить действие. Пример: правило ловит FAILED, запускает Lambda, а она шлёт письмо с описанием сбоя.

**Как запустить Glue workflow.** Есть три способа:

- `on-demand`: вручную из консоли или через API или CLI;
- по расписанию: каждый час, день, месяц или по дням недели. Можно задать своё расписание через cron-выражение. Например, `*/30 8-16 * * 2-6` запускает `workflow` каждые 30 минут с 8:00 до 16:59, с понедельника по пятницу;
- событийный: правило EventBridge отправляет события в `workflow`, например событие `PutObject` для бакета S3 с нужным префиксом.

Для событийного запуска есть `triggering criteria`: запускать `workflow` только после нужного числа событий, с максимальным временем ожидания. Это удобно, когда партнёр шлёт много мелких CSV. Пример: ждать 100 событий и не дольше 3600 секунд. Отсчёт часа начинается с первого необработанного события. Если 100 событий пришли с 8:00 до 8:40, запуск будет в 8:40. Если с 8:41 до 9:41 пришло только 75, запуск всё равно случится в 9:41 и обработает эти 75.

Локальная модель правила: [ch10_glue_trigger.py](https://github.com/surfalytics/dataengineer_ru/blob/main/scripts/de-with-aws-code/ch10_glue_trigger.py). Она печатает те же два запуска: 8:40 и 9:41.

### Apache Airflow и Amazon MWAA

Apache Airflow — это open-source программа для создания, мониторинга и запуска `workflow`. Её создали в Airbnb. В Airflow есть планировщик с состоянием, богатый интерфейс, логи, мониторинг, оповещения и подход «`pipeline` как код». В AWS есть управляемая версия: Amazon Managed Workflows for Apache Airflow (MWAA). Она упрощает старт и обслуживание: инфраструктурой, масштабированием, доступностью и безопасностью занимается AWS. Устройство сервиса описано в [главе 3](/book-summaries/engineering/data-engineering-with-aws/03-aws-toolkit/).

> **Пояснение:** на момент написания книги MWAA поддерживал Airflow 1.10.12 и 2.6.3. Эти версии устарели, актуальный список смотрите в документации MWAA.

Airflow пишет `pipeline` на Python, поэтому нужны навыки Python. Зато код хорошо лежит в системе контроля версий и проверяется автотестами. Основные понятия:

| Понятие | Что это |
|---|---|
| `DAG` | В Airflow `pipeline` создают как `DAG` на Python. `DAG` описывает задачи и зависимости между ними. В интерфейсе его видно графом со стрелками |
| `Task` | Базовая единица работы со своими зависимостями. При запуске проходит состояния None, Scheduled, Queued, Running, потом Success или Failed |
| `Hook` | Код подключения к внешней системе (база, Slack), отдельный от описания `pipeline`. В MWAA есть готовые `Hook` для S3, Glue, Lambda и баз данных |
| `Operator` | Готовый шаблон задачи. Встроены `BashOperator` и `PythonOperator`. Отдельные пакеты добавляют другие: например, `LambdaInvokeFunctionOperator` от AWS запускает функцию Lambda |
| `Sensor` | Особый `Operator`: регулярно проверяет, случилось ли событие, и может завершиться по тайм-ауту. Так делают событийные `pipeline`: `S3KeySensor` ждёт ключ в S3 и запускает `DAG` |
| `Connection` | Настройки подключения: адрес, порт, логин, пароль. Их используют `Hook`, `Operator` и `Sensor` |

Так это складывается в `DAG` (здесь он не запускается):

```python
# не запускается: нужен Airflow и аккаунт AWS
from datetime import datetime
from airflow import DAG
from airflow.providers.amazon.aws.sensors.s3 import S3KeySensor
from airflow.providers.amazon.aws.operators.lambda_function import LambdaInvokeFunctionOperator

with DAG("process_files", start_date=datetime(2024, 1, 1), schedule=None) as dag:
    wait_for_manifest = S3KeySensor(
        task_id="wait_for_manifest",
        bucket_name="dataeng-clean-zone",
        bucket_key="chapter10/manifest.json",
        timeout=3600,                    # ждать не дольше часа
    )
    validate = LambdaInvokeFunctionOperator(
        task_id="validate",
        function_name="dataeng-check-file-ext",
    )
    wait_for_manifest >> validate        # validate идёт после wait_for_manifest
```

Airflow популярен для сложных `pipeline` и хорошо поддерживает AWS и сторонние сервисы, но у управляемого сервиса есть фиксированная стоимость инфраструктуры.

### AWS Step Functions

AWS Step Functions — это `serverless`-сервис `orchestration`. В нём строят `pipeline` и serverless-приложения почти без кода (`low-code`). Есть визуальный редактор с перетаскиванием блоков. Если хочется, `pipeline` можно описать напрямую в JSON в Amazon States Language (`ASL`).

Есть и готовые интеграции. AWS сделал готовые удобные связки между Step Functions и многими сервисами. Например, шаг запуска Lambda выбирают из выпадающего списка. Для сервисов без такой связки есть интеграция через AWS SDK. Например, прямого шага для Glue Crawler нет, но можно вызвать API `StartCrawler`.

Ошибки тоже настраиваются: свои политики `retry`, блоки `catch` для конкретных ошибок и свои действия по ошибке. Но Step Functions пока не умеет перезапускать `state machine` с выбранного шага.

#### Пример state machine

В Step Functions вы создаёте `state machine`: она описывает задачи `pipeline`. Каждая задача — это `state`. Есть и состояния для управления потоком: `Choice` выбирает ветку, `Wait` ставит `pipeline` на паузу. При запуске в `state machine` можно передать payload. Каждое состояние видит его и может добавить свои данные, например код успеха или сбоя.

![Пример state machine: проверка manifest, Glue job, Crawler, Parallel, Choice, Success или Fail](/assets/data-engineering-with-aws/ch10-sample-state-machine.png)

Состояния примера по порядку:

1. `Task`: Lambda проверяет присланный `manifest`, например что все перечисленные файлы существуют.
2. `Task`: Glue job переводит CSV в Parquet.
3. `Task`: Glue Crawler обновляет каталог данных для нового набора Parquet.
4. `Parallel`: создаёт параллельные ветки. Здесь Lambda считает сводку по Parquet и пишет её в DynamoDB, а одновременно Glue job загружает новые данные в Redshift.
5. `Choice`: правила решают, что делать дальше. Если Lambda и Glue job успешны, `state machine` заканчивается состоянием `Success`. Если один из них упал, Lambda шлёт уведомление о сбое, и всё заканчивается состоянием `Fail`.

Визуальный редактор порождает JSON-файл `ASL` с определением `pipeline`. Его можно хранить в системе контроля версий и разворачивать через CI/CD. Править можно и в редакторе, и прямо в JSON: правки в JSON можно импортировать в консоль и увидеть на схеме.

### Как выбрать инструмент

Есть и решения партнёров AWS, но выбор среди четырёх сервисов такой. AWS Data Pipeline для новых проектов не подходит. Если проект целиком на Glue jobs и Glue Crawler, Glue workflows могут подойти. Для крупных и сложных `pipeline` стоит сравнить MWAA и Step Functions. Ниже сравнение двух сервисов по ключевым признакам:

| Признак | AWS Step Functions | Amazon MWAA |
|---|---|---|
| Графическая разработка `pipeline` | Да | Нет |
| Графический просмотр запусков | Да | Да |
| Ошибки и повторы отдельного шага | Да | Да |
| Перезапуск с упавшего шага | Только своим обходным путём | Да |
| Поддержка open-source сообщества | Нет | Да |
| Стоимость | Зависит от использования и сложности `workflow` | Постоянная базовая стоимость плюс масштабируемые worker-ы |
| Масштабирование | Очень высокое, автоматическое | Очень высокое, настраивается пользователем |
| Управление инфраструктурой | Не нужно | Нужно выбрать параметры, остальное ведёт AWS |
| Язык разработки | JSON (или визуальный редактор) | Python |
| Интеграции | Хорошо с сервисами AWS, с другими системами нужна ручная интеграция | Сильная с сервисами AWS и многими сторонними |

Для упражнения автор выбрал Step Functions: он `serverless` и с удобным визуальным редактором.

## Практика: событийный pipeline на Step Functions

Pipeline будет простой, и данные обрабатывают только функции Lambda. В боевом `pipeline` для больших объёмов на их месте стояли бы Glue jobs.

Логика такая:

1. Lambda смотрит на расширение входящего файла и определяет тип.
2. Состояние `Choice` проверяет тип. Если это поддерживаемый тип (`.csv`), вызывается Lambda обработки файла. Если нет, уходит уведомление, что файл обработать нельзя.
3. Если Lambda обработки упала, шлётся уведомление о сбое. Иначе `state machine` завершается со статусом SUCCESS.
4. EventBridge запускает `state machine` автоматически при загрузке файла в нужный префикс S3.

![Упражнение: событие S3 запускает через EventBridge state machine с Choice, Process CSV, Pass, SNS Publish и Fail](/assets/data-engineering-with-aws/ch10-hands-on-pipeline.png)

Схема читается слева направо: файл запускает правило EventBridge, а в `state machine` `Choice` ведёт `.csv` на обработку, остальное на уведомление. Сбой обработки (`Catch`) тоже ведёт на уведомление.

### Две функции Lambda

Первая функция называется `dataeng-check-file-ext`, среда выполнения Python 3.10. Она получает от EventBridge событие о новом файле S3, берёт из него метаданные, определяет расширение и возвращает его в JSON вместе с именем бакета и ключом. В консоли Lambda: Create function, Author from scratch, имя, Runtime Python 3.10, вставить код, Deploy.

Вторая функция называется `dataeng-random-failure-generator`. Это заглушка обработки: она выбирает случайное число 0, 1 или 2 и делит на него 10. При нуле будет ошибка «деление на ноль». Так мы проверим, как Step Functions справляется со сбоями. Шаги те же. Код обеих функций есть в блоке ниже, там он запускается локально.

### Тема SNS для писем о сбоях

Для писем о сбоях нужна тема (`topic`) в Amazon SNS. Шаги:

1. В Amazon SNS откройте Topics, Create topic: тип Standard, имя `dataeng-failure-notification`.
2. Создайте подписку: протокол Email, endpoint — ваш адрес.
3. Подтвердите подписку по ссылке в письме от `no-reply@sns.amazonaws.com`. Без этого письма не придут.

### Сборка state machine

В консоли Step Functions открываем State machines, Create state machine и шаблон Blank. Дальше в визуальном редакторе:

1. Перетащите блок AWS Lambda Invoke между Start и End, назовите `Check File Extension` и выберите функцию `dataeng-check-file-ext`. На вкладке Output поставьте OutputPath `$.Payload`: на выходе будет то, что вернула Lambda.
2. Добавьте состояние `Choice`: оно ветвит `pipeline` по выходу предыдущего состояния. В правиле 1 задайте переменную `$.file_extension`, оператор «matches string», значение `.csv`.
3. Для этой ветки добавьте Lambda Invoke с именем `Process CSV` и функцией `dataeng-random-failure-generator`. В реальном `pipeline` здесь читали бы и обрабатывали CSV.
4. К ветке Default перетащите состояние `Pass`. Оно срабатывает, если расширение не `.csv`. Назовите его `Pass - Invalid File Ext`, а в Result на вкладке Output вставьте `{"Error": "InvalidFileFormat"}`. `Pass` меняет данные, которые уходят дальше: здесь мы кладём в них сообщение об ошибке формата.
5. Включите ResultPath в режиме Combine original input with result, значение `$.Payload`. Ниже добавьте Amazon SNS Publish с темой `dataeng-failure-notification`.
6. Для `Process CSV` откройте Error handling и добавьте `catcher`: ошибки `States.ALL`, запасное состояние — тот же SNS Publish, result path `$.Payload`. Так любой сбой Lambda попадёт в JSON под ключ `Payload` и уйдёт в уведомление.
7. Добавьте `Success` под `Process CSV` и `Fail` под SNS Publish. Мы хотим, чтобы запуск считался неудачным, раз пришлось слать уведомление о сбое.
8. На вкладке Config назовите `state machine` `ProcessFilesStateMachine` и нажмите Create.

### EventBridge: запуск по событию

Amazon EventBridge — это `serverless`-шина событий. Она ловит события сервисов AWS, например появление файла в S3, и запускает в ответ разные цели. Здесь целью будет наша `state machine`.

Сначала включаем события на бакете Clean Zone: Properties, Event Notifications, Amazon EventBridge, On. Теперь бакет шлёт в EventBridge события обо всех действиях с объектами.

Затем создаём правило `dataeng-s3-trigger-rule` на шине default: тип «Rule with an event pattern», событие S3 `Object created`, бакет Clean Zone, цель `ProcessFilesStateMachine`. По умолчанию оно сработает на любой новый объект бакета, поэтому шаблон правят, чтобы реагировать только на префикс `chapter10`:

```json
{
  "source": ["aws.s3"],
  "detail-type": ["Object Created"],
  "detail": {
    "bucket": { "name": ["dataeng-clean-zone-initials"] },
    "object": { "key": [{ "prefix": "chapter10" }] }
  }
}
```

Вместо `dataeng-clean-zone-initials` подставьте имя своего бакета.

### Проверка pipeline

В бакете Clean Zone создайте папку `chapter10` и загрузите в неё CSV (подойдёт и пустой файл с расширением `.csv`). Затем откройте `ProcessFilesStateMachine` и посмотрите на список запусков.

Запусков может быть два. Первый вызван созданием папки: у неё нет расширения `.csv`, поэтому он падает с неверным форматом. Второй относится к вашему файлу и зависит от случайного числа. Загрузите файл ещё несколько раз: ноль выпадает с вероятностью около 33%, поэтому примерно треть запусков упадёт. После сбоя придёт письмо с ошибкой вроде `"Error":"ZeroDivisionError"`. Если загрузить файл другого типа, например `.pdf`, `Choice` отправит запуск в `Pass - Invalid File Ext` и придёт письмо с `"Error":"InvalidFileFormat"`.

Эту `state machine` легко расширить на разные типы файлов: CSV отправлять в Lambda, которая переводит его в Parquet, а JPEG и PNG — в другую Lambda, которая делает миниатюру. Для продвинутой обработки ошибок автор отсылает к статье в блоге AWS о Step Functions.

### Та же логика локально

Ниже модель этого же `pipeline` без AWS. Обработчики Lambda взяты из книги, а вместо `randint(0, 2)` числа заданы заранее (1, 0, 2), чтобы результат не менялся. Мини-интерпретатор понимает `Task`, `Choice`, `Pass`, `Succeed`, `Fail` и `Catch`. Это упрощённая модель, а не настоящий `ASL`.

```python
"""Глава 10: pipeline из упражнения книги, запущенный локально.
Два Lambda-обработчика из книги плюс мини-интерпретатор state machine
(Task, Choice, Pass, Succeed, Fail, Catch). Это упрощённая модель, не настоящий ASL."""
import os
import urllib.parse

# «Случайные» числа заданы заранее: так вывод всегда одинаковый.
# В книге здесь randint(0, 2).
RANDOM_VALUES = iter([1, 0, 2])


def check_file_ext(event):  # Lambda dataeng-check-file-ext
    bucket = event["detail"]["bucket"]["name"]
    key = urllib.parse.unquote_plus(event["detail"]["object"]["key"], encoding="utf-8")
    _, file_extension = os.path.splitext(key)
    return {"file_extension": file_extension, "bucket": bucket, "key": key}


def random_failure(event):  # Lambda dataeng-random-failure-generator
    value = next(RANDOM_VALUES)
    return 10 / value  # при value == 0 будет ZeroDivisionError


def sns_publish(data):  # SNS topic dataeng-failure-notification
    print("    письмо:", data["Payload"])
    return data


MACHINE = {
    "StartAt": "Check File Extension",
    "States": {
        "Check File Extension": {"Type": "Task", "Fn": check_file_ext, "Next": "Choice"},
        "Choice": {
            "Type": "Choice",
            "Rules": [{"Var": "file_extension", "Equals": ".csv", "Next": "Process CSV"}],
            "Default": "Pass - Invalid File Ext",
        },
        "Process CSV": {"Type": "Task", "Fn": random_failure, "Next": "Success",
                        "Catch": "SNS Publish"},
        "Pass - Invalid File Ext": {"Type": "Pass", "Result": {"Error": "InvalidFileFormat"},
                                    "Next": "SNS Publish"},
        "SNS Publish": {"Type": "Task", "Fn": sns_publish, "Next": "Fail"},
        "Success": {"Type": "Succeed"},
        "Fail": {"Type": "Fail"},
    },
}


def run(machine, data):
    name, path = machine["StartAt"], []
    while True:
        path.append(name)
        state = machine["States"][name]
        kind = state["Type"]
        if kind in ("Succeed", "Fail"):
            return kind, path
        if kind == "Task":
            try:
                result = state["Fn"](data)
                if isinstance(result, dict):  # число из Process CSV дальше не нужно
                    data = result
            except Exception as err:  # Catch: States.ALL
                data = {**data, "Payload": {"Error": type(err).__name__}}
                name = state["Catch"]
                continue
            name = state["Next"]
        elif kind == "Pass":
            data = {**data, "Payload": state["Result"]}
            name = state["Next"]
        elif kind == "Choice":
            name = state["Default"]
            for rule in state["Rules"]:
                if data[rule["Var"]] == rule["Equals"]:
                    name = rule["Next"]
                    break


for key in ["chapter10/", "chapter10/data.csv", "chapter10/data.csv",
            "chapter10/data.csv", "chapter10/report.pdf"]:
    event = {"detail": {"bucket": {"name": "dataeng-clean-zone"}, "object": {"key": key}}}
    status, path = run(MACHINE, event)
    print(f"{key} -> {status}")
    print("    путь:", " > ".join(path))
```

```text
    письмо: {'Error': 'InvalidFileFormat'}
chapter10/ -> Fail
    путь: Check File Extension > Choice > Pass - Invalid File Ext > SNS Publish > Fail
chapter10/data.csv -> Succeed
    путь: Check File Extension > Choice > Process CSV > Success
    письмо: {'Error': 'ZeroDivisionError'}
chapter10/data.csv -> Fail
    путь: Check File Extension > Choice > Process CSV > SNS Publish > Fail
chapter10/data.csv -> Succeed
    путь: Check File Extension > Choice > Process CSV > Success
    письмо: {'Error': 'InvalidFileFormat'}
chapter10/report.pdf -> Fail
    путь: Check File Extension > Choice > Pass - Invalid File Ext > SNS Publish > Fail
```

Папка и `.pdf` ведут в `Invalid File Ext` и в `Fail`. Три загрузки CSV дали успех, сбой с делением на ноль и снова успех.

## Итоги главы

- `Pipeline` удобно делить на маленькие группы шагов, а `orchestration` запускает их в нужном порядке и следит за зависимостями.
- `DAG` не позволяет возвращаться к раннему узлу; Airflow требует `DAG`, а Step Functions допускает циклы.
- Запуск по расписанию подходит для `batch`, событийный сокращает задержку, а `manifest`-файл превращает пакет файлов в одно событие.
- Жёсткий сбой требует вмешательства человека, мягкий часто проходит с `retry` и `exponential backoff`.
- AWS Data Pipeline в режиме поддержки, новые `pipeline` на нём не строят.
- Glue workflows хороши, когда в `pipeline` только Glue; для других сервисов нужны Step Functions или Airflow.
- MWAA даёт Airflow на Python и перезапуск с упавшего шага, но стоит постоянно; Step Functions работает как `serverless` и даёт визуальный редактор, но такого перезапуска не умеет.
- В упражнении EventBridge ловит событие S3, Step Functions проверяет расширение, `Choice` ветвит поток, а SNS шлёт письмо при сбое.

## Ключевые термины

| Термин | Значение |
|---|---|
| `orchestration` | Запуск и порядок шагов `pipeline` |
| `DAG` | Граф без циклов: поток идёт только вперёд |
| `event-driven` pipeline | `Pipeline`, который стартует в ответ на событие, а не по времени |
| `manifest`-файл | Список файлов пакета с размером и хешем; его появление запускает `pipeline` |
| жёсткий сбой / мягкий сбой | Первый не проходит без человека, второй проходит после повтора |
| `upstream job` / `downstream job` | Задача, от которой зависят, и задачи, которые зависят от неё |
| `exponential backoff` | Пауза между повторами растёт: 10, 15, 22,5 секунды |
| `triggering criteria` | Условие запуска Glue `workflow`: число событий и время ожидания |
| `state machine` | Определение `pipeline` в Step Functions |
| `Hook` / `Operator` / `Sensor` / `Connection` | Понятия Airflow: подключение, шаблон задачи, ожидание события, данные входа |

## Что это значит на практике

- Для пакетов файлов просите у источника `manifest` и проверяйте по нему размеры и хеши.
- Сначала определите тип сбоя. Повторяйте только мягкие, причём с `exponential backoff`, а на жёсткие (права, формат) сразу зовите человека.
- Если `pipeline` целиком на Glue, начните с Glue workflows. Как только нужны Lambda, EMR или SQS, переходите на Step Functions или MWAA.
- Храните определение `pipeline` (JSON или Python) в Git и разворачивайте через CI/CD.
- Настройте уведомление о сбоях сразу (SNS или правило EventBridge на FAILED), а не после первого ночного простоя.

## Вопросы для самопроверки

1. Почему автор советует делить `pipeline` на самые маленькие группы шагов? Что станет сложнее, если объединить всё в один?
2. Чем запуск по событию лучше запуска по расписанию, когда данные приходят между 4 и 6 утра? Когда расписание всё же удобнее?
3. Партнёр шлёт по сто маленьких CSV в час. Чем здесь поможет `manifest`-файл?
4. Чем мягкий сбой отличается от жёсткого? Приведите по примеру и скажите, что делать в каждом случае.
5. При интервале 10 секунд и `BackOffRate` 1,5 через сколько секунд будет четвёртый повтор? Как это посчитать?
6. Ваш `pipeline` использует Glue jobs, Lambda и запись в SQS. Какой сервис выберете и почему не Glue workflows?

Предыдущая: [Data marts и Amazon Redshift](/book-summaries/engineering/data-engineering-with-aws/09-data-marts-redshift/). Следующая: [Ad hoc запросы в Amazon Athena](/book-summaries/engineering/data-engineering-with-aws/11-athena/).
