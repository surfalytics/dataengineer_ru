---
title: "Data Contracts, глава 6: Компоненты контракта: обнаружение и предотвращение"
head:
  - tag: title
    content: "Как предотвращать нарушения data contract | Инжиниринг Данных"
description: "Конспект главы 6 Data Contracts на русском. Detection и prevention: карантин данных, lineage, статический анализ кода, CI/CD, оповещения о нарушениях."
sidebar:
  order: 6
  label: "6. Обнаружение и предотвращение"
tags:
  - books
  - data-contracts
  - data-quality
---

**Главная мысль:** `data contract` работает, только если нарушение находят рано, а нужные люди узнают о нём вовремя. За это отвечают два компонента: `detection` (найти нарушение) и `prevention` (не пустить его дальше). Лучше всего ловить проблему в коде, до записи данных в базу.

## О чём глава

В [главе 5](/book-summaries/engineering/data-contracts/05-assets-and-definition/) мы разобрали первые два компонента архитектуры: `data asset` и `contract definition`. Теперь авторы описывают оставшиеся два. Это основа для проекта в [главе 7](/book-summaries/engineering/data-contracts/07-implementing-data-contracts/).

В главе описаны три метода `detection` и семь техник под ними, девять измерений качества, `end-to-end lineage` со статическим анализом кода и `prevention`: version control, `CI/CD`, оповещения.

![Карта главы: три метода detection, найденное нарушение и три механизма prevention](/assets/data-contracts/ch06-overview.png)

Три метода `detection` находят нарушение, три механизма `prevention` не дают ему дойти до `consumer`.

## Detection: как находят нарушения

`Detection` — способность увидеть метаданные `data asset` и разницу между ожиданиями и предлагаемым изменением. Схему проверяют на уровне кода, смысл данных (`semantics`) во время работы системы, в идеале до записи в целевую базу. Семь техник: карантин данных (`data quarantining`), `CDC`, потоковая обработка (`stream processing`), `source code flow graph`, `lineage`, статический анализ кода и `live data monitoring`.

Их группируют в три метода:

| Метод | Что делает |
|---|---|
| `Code-level detection` | Смотрит на код, связанный с `data asset`, и проверяет, не нарушит ли изменение контракт. |
| `Data-in-motion detection` | Анализирует живые данные между источником и целью за заданное окно времени. Важен для изменений смысла. |
| `Historical detection` | Находит `data asset` и код, изменённые до контракта, но нарушающие новые правила. |

Историческая проверка нужна почти всегда: контракт обычно приходит туда, где уже накоплены годы данных, и сначала надо увидеть, что в старом `data asset` уже сломано.

### Что именно мы ловим

Авторы берут классификацию DAMA (DAMA Data Management Body of Knowledge) с девятью измерениями качества:

| Измерение | Что проверяет и пример |
|---|---|
| `validity` | Соответствие бизнес-логике: время заказа в рабочих часах |
| `completeness` | Все части значения на месте: в дате рождения есть день, месяц и год |
| `consistency` | Единая структура значений в колонке: нет смеси цифр и букв |
| `integrity` | Правдоподобие: Сан-Франциско не бывает в Германии |
| `timeliness` | Данные пришли в срок: обновление за 24 часа при `SLA` в 1 день |
| `currency` | Свежесть сейчас: последнее обновление полгода назад при `SLA` в месяц |
| `reasonableness` | Допустимый набор значений: в колонке «месяц» не больше 12 разных |
| `uniqueness` | Нет повторов: все `user_id` разные |
| `accuracy` | Верность по бизнес-правилам: доставка алкоголя в США с 21 года |

Какие измерения проверять и какая доля ошибок допустима, решает бизнес: данные должны подходить для цели. Для `detection` важнее, как ошибки появляются. Многие смотрят на схему и значения, но корень лежит в коде: он превращает события реального мира в записи по правилам бизнес-логики. Поэтому код — самое раннее место, где нарушение можно остановить.

Не всё видно в коде. При `data drift` код не менялся, но мир уже не совпадает с бизнес-логикой, и нужен `data-in-motion detection`.

### Карантин данных

Иногда `consumer` не управляет данными и не может общаться с `producer`, например при покупке данных у брокера. Тогда помогает карантин данных (`data quarantining`): нарушения отслеживают и помечают данные, чтобы отделить их или предупредить `consumer`. В потоках такой карантин называют `dead letter queue`. Два примера есть в [главе 8](/book-summaries/engineering/data-contracts/08-case-studies/).

Марк в одной из первых работ обрабатывал файлы о праве на медицинскую страховку: ошибка могла стоить человеку лечения или денег. Каждый файл проверяли в `staging`, а нарушение (например, нет даты рождения) отправляло его в карантин на ручной разбор. Это требовало целой команды и недель переписки с внешними поставщиками. Частая причина — небольшая смена схемы, из-за которой падала загрузка тысяч записей. С `data contract` процесс улучшается: ошибки понятнее, потому что есть контекст из `contract spec`; внешним поставщикам сообщения уходят автоматически; внутренние `consumer` заранее знают, какие данные в карантине.

Отправлять ли данные в карантин, решает сценарий. Для страховки лучше не иметь данных, чем плохие: пациента проведут вручную, а с неверными данными ему выставят неправильный счёт. Для телеметрии наоборот: плохие данные могут указать на неисправное устройство, и их стоит пропустить.

### CDC, потоковая обработка и live data monitoring

Ночного пакетного `ETL` часто мало: рекомендации, антифрод и телеметрия требуют потоков. Здесь три техники:

- `CDC` (change data capture) в реальном времени передаёт операции CRUD из исходной базы в целевые;
- потоковая обработка анализирует данные в момент создания;
- `live data monitoring` только наблюдает за потоком и оценивает качество.

Вместе с шаблоном `write-audit-publish` (`WAP`) они находят нарушения в движущихся данных и не пускают плохие дальше. `WAP` переносит на данные практику разработки: проверку на промежуточной среде до выхода в production.

1. Write: новые данные записывают в промежуточную базу (`staging`).
2. Audit: проверяют их по правилам и семантическим тестам из `contract spec`.
3. Publish: прошедшие проверку данные уходят в production, откуда их читают `consumer`.
4. Не прошедшие уходят в `dead letter queue`, и команда разбирает ошибки.

![Шаблон write-audit-publish: запись в staging, проверка, публикация или отправка в dead letter queue](/assets/data-contracts/ch06-wap.png)

На этапе Audit путь данных делится: хорошие данные идут вправо к `consumer`, остальные — вниз в карантин.

### End-to-end lineage: от кода до отчёта

Когда дата-инженеры говорили разработчикам про `lineage`, те не понимали, пока не видели картинку: «А, это граф потока кода». Поэтому авторы стали говорить на языке разработчиков. Но это разные вещи:

- `source code flow graph` — направленный граф: как объекты и файлы в коде ссылаются друг на друга через вызовы функций;
- `data lineage` — направленный граф: как данные берутся, преобразуются и перемещаются между таблицами.

Вместе они дают `end-to-end lineage`. Одного `lineage` мало, чтобы найти причины проблем с качеством: нужно сдвигаться влево (`shift left`) как можно дальше, в идеале к операционной базе. А большинство инструментов `lineage` видят только аналитическую базу после репликации.

![Source code flow graph и data lineage, склеенные в end-to-end lineage от frontend.js до отчёта](/assets/data-contracts/ch06-end-to-end.png)

Верхний ряд — путь в коде, нижний — путь по таблицам. В примере книги от `frontend.js` до `report_a_data` шесть рёбер: шесть шагов между автором кода и читателем отчёта.

Раньше Марк искал причину сбоя вручную. Он повторял проблему в `data product`, по `lineage` находил `data asset` и код репликации, затем по вызовам функций шёл к коду, который создаёт данные. Через `git blame` он узнавал, кто код менял, читал `pull request` и договаривался с авторами. В книге это десять шагов: первые пять работают с `lineage`, последние пять — с `source code flow graph`. Разбор занимал дни, в худшем случае недели, и убедил Марка в пользе `data contract`.

Чем лучше связаны метаданные `end-to-end lineage`, тем надёжнее `enforcement`. Авторы называют их самыми важными метаданными после данных о самом изменении, которое запускает проверку: разработчик видит влияние своего кода на отчёты. В компании с тысячами функций и таблиц знать все зависимости невозможно, поэтому `data contract` объединяет карты и показывает человеку только метаданные для его задачи.

Сторона `lineage` уже решена: есть открытые инструменты, например OpenLineage. Сложно собрать `source code flow graph` в быстро меняющихся кодовых базах на разных языках. Для этого нужен статический анализ.

### Статический анализ кода

Статический анализ кода (`SCA`, static code analysis) — «искусство рассуждать о поведении программ, не запуская их», как пишут Мёллер и Шварцбах. Компиляторы используют его с 1960-х, а вы встречали его в линтере IDE.

К `SCA` авторов привели три проблемы:

- качество ломается до аналитической базы, поэтому нужен `shift left`;
- у дата-команд нет доступа к коду, который создаёт и двигает данные, поэтому нужно участие `software engineer`;
- разработчикам нужен простой инструмент с мгновенной пользой.

`SCA` решает все три: берёт метаданные задолго до баз, показывает разработчику карту его кода и работает автоматически. Но строить такие инструменты очень трудно: это продвинутый метод. Хорошая отправная точка — открытые Pysa (Python, ищет уязвимости на серверах Instagram) и Infer (Java и C, ищет ошибки до выпуска мобильного кода) от Meta.

`SCA` встраивают в `CI/CD`, в code review. Анализ запускают на `main` и на ветке с изменением, сравнивают поведение кода и смотрят, затрагивает ли разница `data asset` под контрактом. Если да, начинается `enforcement`. В примере книги фронтенд логировал `first_name` и `last_name`, а новая версия пишет только `full_name`: это нарушение. Как `SCA` работает в Glassdoor, разбирает [глава 8](/book-summaries/engineering/data-contracts/08-case-studies/).

![Статический анализ в pull request: сравнение main и ветки, нарушение контракта, блокировка merge](/assets/data-contracts/ch06-sca-flow.png)

Схема читается слева направо, затем вниз и влево.

Без `SCA` тоже есть польза, особенно от `schema evolution` и `live data monitoring`. Но только он проверяет контракт на уровне кода и сильно снижает число нарушений в production.

## Prevention: как не пустить нарушение дальше

`Prevention` — способность программно не дать неверным данным из источника попасть в целевую базу. Три средства: version control, `CI/CD` и мониторинг с оповещениями.

### Version control

Git стал главным средством контроля версий между 2005 и 2015 годами и сделал мелкие изменения многих людей простыми: для ревью хватает небольшого `pull request` и его diff. Авторы считают, что архитектура `data contract` может сделать для данных то же, что Git сделал для кода. Для контрактов это история изменений файла `contract spec` и основа для `change management` в `CI/CD`.

### CI/CD

По Хенри ван Мероде, непрерывная интеграция (CI) запускает воспроизводимую сборку при каждом изменении кода. Непрерывная поставка (CD) держит главную ветку стабильной и готовой к выкладке, а тесты идут на машине, похожей на production.

> **Пояснение:** `CI/CD` — автоматический конвейер, который собирает и проверяет код при каждом изменении. Проверки контракта становятся ещё одним его шагом.

На этом этапе к `software engineer` добавляются `DevOps`-инженеры: команда разработчиков, которая поверила в контракты, обычно сама зовёт их. Они редко возражают, но по их работе инженеры компании часто впервые судят о контрактах. Авторы предполагают, что контракты окупаются в крупных компаниях (число Данбара в [главе 3](/book-summaries/engineering/data-contracts/03-scaling-data-infrastructure/)), где работы много и нужны отдельные роли, например DevOps.

`CI/CD` встраивает нужды дата-команд в знакомый разработчикам процесс. Большинство `software engineer` не думают о данных в своей работе. Поэтому тот, кто внедряет контракты, должен сделать нужное для качества данных действие максимально простым. Что даёт `CI/CD`:

- запуск проверки на каждой новой ветке;
- блокировку merge в `main` при нарушении;
- мгновенное оповещение людей, названных в `contract spec`.

Поэтому авторы считают `CI/CD` самым важным компонентом: он применяет ожидания из `contract spec` на деле. Без него остаются список пожеланий и хрупкая договорённость на слове.

### Мониторинг нарушений и оповещения

Это проблема людей и процессов на техническом каркасе: подробные оповещения бесполезны, если их игнорируют. Авторы берут журналистскую схему «5 W и 1 H»: кто, что, когда, где, зачем, как. В книге таблица есть для пяти получателей, здесь два.

| | Разработчик кода | Дата-разработчик |
|---|---|---|
| Кто | Автор изменения | Владелец затронутого `data asset` |
| Что | Строки кода с нарушением, кто пострадает ниже | Какой `data asset` под угрозой, какой `pull request` |
| Когда и где | При коммите, комментарий в PR | Когда затронут `data asset`: PR, Slack |
| Зачем | Изменение вредит бизнесу | `Data asset` под угрозой |
| Как | Исправить код до merge | Помочь разработчику, предупредить `consumer` |

Бизнес-`stakeholder` получает оповещение, когда его процесс затронут. Руководителю нужны только агрегаты и оповещения о `SEV-0`.

О коммуникации вспоминают в последнюю очередь, хотя успех оповещений зависит от того, как их примут получатели (подробнее в [главе 10](/book-summaries/engineering/data-contracts/10-change-management/)). Пример — Epic Sepsis Model, ML-система крупнейшей компании электронных медкарт, предупреждавшая врачей о сепсисе. Запуск провалился: JAMA опубликовал исследование об усталости от оповещений (`alert fatigue`). Оповещение срабатывало в 18% госпитализаций. Даже если модель предупреждает о пациенте только один раз, врачу надо проверить 8 пациентов, чтобы найти одного с сепсисом. Если врач проверяет пациента при каждом оповещении, чтобы поймать сепсис на ранней стадии, ему надо проверить уже 109 пациентов на одного больного. Для данных ставки ниже, но урок тот же: бессмысленные оповещения разрушают доверие к контрактам.

В мониторинге участвуют интерфейс version control (например GitHub), `CI/CD` с workflow и `contract spec` со списком адресатов. Ещё есть `logging service` для логов, `alerting service` с `webhooks` (решают, кого и куда уведомить) и бизнес-каналы вроде Slack.

![Процесс мониторинга нарушений: от push в Git до комментария в pull request, Slack и базы логов](/assets/data-contracts/ch06-alert-workflow.png)

Разработчик отправляет изменение, `CI/CD` запускает workflow и проверяет, связано ли оно с контрактом и нарушает ли его. При нарушении `alerting service` берёт адресатов из `contract spec` и шлёт оповещение в комментарий PR и по `webhooks` в бизнес-каналы. `Logging service` сохраняет логи для аналитики.

## Итоги главы

- `Detection` ищет нарушения тремя методами: в коде, в движущихся данных и в исторических данных.
- Девять измерений DAMA задают, какие ошибки ловить, но корень проблем в коде.
- Если нельзя управлять `producer`, плохие данные помечают или отправляют в карантин (`dead letter queue`); `WAP` публикует только прошедшие аудит.
- `End-to-end lineage` соединяет граф кода и `lineage` таблиц, чтобы разработчик видел влияние на отчёты.
- `SCA` сравнивает поведение `main` и ветки в `CI/CD`: самый ранний и самый сложный способ, но не обязательный.
- `CI/CD` — главный компонент `prevention`: он запускает проверку, блокирует merge и оповещает людей.
- Оповещения проектируют под каждую роль по схеме «5 W и 1 H»: лишние оповещения вызывают усталость и убивают доверие.
- Обычно разработчик впервые встречает контракты именно в `detection` и `prevention`: просите от него минимум лишней работы.

## Ключевые термины

| Термин | Значение |
|---|---|
| `Dead letter queue` | Очередь для данных, не прошедших проверку. Карантин в потоках. |
| `End-to-end lineage` | Граф кода вместе с `lineage` таблиц. |
| `SCA` | Статический анализ: разбор кода без запуска. |
| `Alert fatigue` | Усталость от оповещений: люди перестают реагировать. |

## Что это значит на практике

- Начните с `historical detection`: прогоните правила по старым данным, прежде чем требовать их от `producer`.
- Для каждого `data asset` заранее решите, что лучше: нет данных или плохие.
- Для каждой проверки назначьте адресата и канал по схеме «5 W и 1 H».
- Без `SCA` начните с `schema evolution` и `live data monitoring`.

## Практика в DuckDB

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки идут по порядку: два скрипта на Python, потом `WAP` в SQL. Файлы лежат в `scripts/data-contracts-code/`.

### Девять измерений качества в одной проверке

Контракт в YAML задаёт правило для каждого измерения DAMA, а Python проверяет таблицу в DuckDB. В данных у каждого измерения есть «отравленная» строка.

```python
import duckdb
import yaml

# Контракт: правила проверки, по одному на каждое измерение качества (DAMA)
CONTRACT = yaml.safe_load("""
dataset: orders
owner: team-delivery
rules:
  - {dimension: validity,       name: заказ в рабочие часы,  ok: "order_hour BETWEEN 9 AND 18"}
  - {dimension: completeness,   name: полная дата рождения,  ok: "regexp_matches(birth_date, '^\\\\d{4}-\\\\d{2}-\\\\d{2}$')"}
  - {dimension: consistency,    name: код магазина из 3 цифр, ok: "regexp_matches(store_code, '^\\\\d{3}$')"}
  - {dimension: integrity,      name: город в своей стране,  ok: "NOT (city = 'San Francisco' AND country <> 'USA')"}
  - {dimension: timeliness,     name: данные не позже 1 дня, ok: "received_at - event_date <= 1"}
  - {dimension: currency,       name: обновлено за 30 дней,  ok: "DATE '2026-01-10' - refreshed_at <= 30"}
  - {dimension: reasonableness, name: месяц от 1 до 12,      ok: "delivery_month BETWEEN 1 AND 12"}
  - {dimension: uniqueness,     name: order_id уникален,     ok: "id_count = 1"}
  - {dimension: accuracy,       name: возраст 21+ (США),     ok: "age >= 21"}
""")

con = duckdb.connect()
con.execute("""
CREATE TABLE orders AS SELECT * FROM (VALUES
  (1,  '1990-05-17', 35, 'Berlin',        'Germany', 10,  3, '101', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (2,  '1988-02-03', 37, 'San Francisco', 'USA',     14,  5, '102', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (3,  '1992-07',    33, 'Berlin',        'Germany', 11,  6, '101', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (4,  '2006-01-20', 19, 'Austin',        'USA',     12,  2, '103', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (5,  '1985-09-09', 40, 'San Francisco', 'Germany', 15,  8, '102', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (6,  '1991-03-30', 34, 'Austin',        'USA',      3, 11, '103', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (7,  '1979-12-01', 46, 'Berlin',        'Germany', 16, 13, '101', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (8,  '1995-04-12', 30, 'Austin',        'USA',     13,  4, 'B-7', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (2,  '1988-02-03', 37, 'San Francisco', 'USA',     14,  5, '102', DATE '2026-01-08', DATE '2026-01-09', DATE '2026-01-09'),
  (10, '1993-08-25', 32, 'Berlin',        'Germany', 17,  9, '101', DATE '2026-01-08', DATE '2026-01-12', DATE '2026-01-12'),
  (11, '1987-06-14', 38, 'Austin',        'USA',     10,  1, '103', DATE '2026-01-08', DATE '2026-01-09', DATE '2025-10-01')
) t(order_id, birth_date, age, city, country, order_hour, delivery_month, store_code,
    event_date, received_at, refreshed_at)
""")
# Для правила уникальности считаем, сколько раз встречается order_id
con.execute("CREATE VIEW checked AS SELECT *, count(*) OVER (PARTITION BY order_id) AS id_count FROM orders")

print(f"{'dimension':<15}{'правило':<28}{'нарушений':<10}строки (order_id)")
for r in CONTRACT["rules"]:
    # Нарушение = условие ложно или неизвестно (NULL)
    ids = [x[0] for x in con.execute(
        f"SELECT order_id FROM checked WHERE NOT coalesce({r['ok']}, false) ORDER BY order_id").fetchall()]
    print(f"{r['dimension']:<15}{r['name']:<28}{len(ids):<10}{ids}")
```

```text
dimension      правило                     нарушений строки (order_id)
validity       заказ в рабочие часы        1         [6]
completeness   полная дата рождения        1         [3]
consistency    код магазина из 3 цифр      1         [8]
integrity      город в своей стране        1         [5]
timeliness     данные не позже 1 дня       1         [10]
currency       обновлено за 30 дней        1         [11]
reasonableness месяц от 1 до 12            1         [7]
uniqueness     order_id уникален           2         [2, 2]
accuracy       возраст 21+ (США)           1         [4]
```

### Статический анализ и оповещение

Модуль `ast` находит поля события `signup` в коде `main` и ветки. Если контракт требует поля, которых больше нет, скрипт формирует оповещение «5 W и 1 H» (в Slack оно только показано как JSON).

```python
import ast
import json
import yaml

CONTRACT = yaml.safe_load("""
asset: signup_events
owner: team-growth
event: signup
fields: [first_name, last_name, plan]
notify:
  data_developer: "olga"
  business: "#growth-analytics"
""")

MAIN = '''
def track_signup(user, log):
    log({"event": "signup", "first_name": user.first, "last_name": user.last, "plan": user.plan})
'''
BRANCH = '''
def track_signup(user, log):
    log({"event": "signup", "full_name": user.full, "plan": user.plan})
'''


def logged_fields(source):
    """Статический анализ: ищем в коде словари с ключом "event" и собираем их поля."""
    events = {}
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Dict):
            keys = [k.value for k in node.keys if isinstance(k, ast.Constant)]
            if "event" in keys:
                name = node.values[keys.index("event")].value
                events[name] = [k for k in keys if k != "event"]
    return events


before, after = logged_fields(MAIN), logged_fields(BRANCH)
print("main:  ", before)
print("branch:", after)

event = CONTRACT["event"]
lost = [f for f in CONTRACT["fields"] if f not in after.get(event, [])]
if lost:
    # Alert по схеме «5 W и 1 H»: кто, что, когда, где, зачем, как
    alert = {
        "who": CONTRACT["notify"]["data_developer"],
        "what": f"в событии {event} пропали поля {lost}; asset {CONTRACT['asset']}",
        "when": "при коммите в ветку pull request",
        "where": ["PR comment", CONTRACT["notify"]["business"]],
        "why": f"контракт {CONTRACT['asset']} (владелец {CONTRACT['owner']}) обещает эти поля",
        "how": "верните поля или согласуйте новую версию контракта до merge",
    }
    print("VIOLATION: merge заблокирован")
    print(json.dumps(alert, ensure_ascii=False, indent=2))
```

```text
main:   {'signup': ['first_name', 'last_name', 'plan']}
branch: {'signup': ['full_name', 'plan']}
VIOLATION: merge заблокирован
{
  "who": "olga",
  "what": "в событии signup пропали поля ['first_name', 'last_name']; asset signup_events",
  "when": "при коммите в ветку pull request",
  "where": [
    "PR comment",
    "#growth-analytics"
  ],
  "why": "контракт signup_events (владелец team-growth) обещает эти поля",
  "how": "верните поля или согласуйте новую версию контракта до merge"
}
```

### Шаг 1. Создаём staging

Таблица `staging_orders` — это «Write» из `WAP`: пять строк с проблемами и три хорошие.

```sql
CREATE TABLE staging_orders AS SELECT * FROM (VALUES
  (1, 101,  'new',      25.0, DATE '2026-01-09'),
  (2, 102,  'paid',     40.0, DATE '2026-01-05'),
  (3, NULL, 'paid',     15.0, DATE '2026-01-09'),
  (4, 103,  'shipped',  -5.0, DATE '2026-01-09'),
  (5, 104,  'lost',     30.0, DATE '2026-01-10'),
  (6, 105,  'paid',     60.0, DATE '2026-01-10'),
  (6, 106,  'paid',     70.0, DATE '2026-01-10'),
  (8, 107,  'new',      20.0, DATE '2026-01-10')
) t(order_id, customer_id, status, amount, order_date);
```

### Шаг 2. Audit

Представление собирает нарушения: одна строка на нарушение.

```sql
CREATE VIEW audit_failures AS
SELECT order_id, 'customer_id пустой' AS reason FROM staging_orders WHERE customer_id IS NULL
UNION ALL
SELECT order_id, 'amount вне 0..10000' FROM staging_orders WHERE amount NOT BETWEEN 0 AND 10000
UNION ALL
SELECT order_id, 'недопустимый status' FROM staging_orders WHERE status NOT IN ('new', 'paid', 'shipped')
UNION ALL
SELECT order_id, 'order_id повторяется' FROM staging_orders GROUP BY order_id HAVING count(*) > 1;

SELECT * FROM audit_failures ORDER BY order_id;
```

```text
┌──────────┬──────────────────────┐
│ order_id │        reason        │
│  int32   │       varchar        │
├──────────┼──────────────────────┤
│        3 │ customer_id пустой   │
│        4 │ amount вне 0..10000  │
│        5 │ недопустимый status  │
│        6 │ order_id повторяется │
└──────────┴──────────────────────┘
```

### Шаг 3. Publish и карантин

Чистые строки идут в `prod_orders`, остальные — в `dead_letter` с причинами.

```sql
CREATE TABLE prod_orders AS
SELECT * FROM staging_orders WHERE order_id NOT IN (SELECT order_id FROM audit_failures);

CREATE TABLE dead_letter AS
SELECT s.*, string_agg(f.reason, '; ') AS reasons
FROM staging_orders s JOIN audit_failures f USING (order_id)
GROUP BY ALL;

SELECT (SELECT count(*) FROM staging_orders) AS staged,
       (SELECT count(*) FROM prod_orders)    AS published,
       (SELECT count(*) FROM dead_letter)    AS quarantined;
```

```text
┌────────┬───────────┬─────────────┐
│ staged │ published │ quarantined │
│ int64  │   int64   │    int64    │
├────────┼───────────┼─────────────┤
│      8 │         3 │           5 │
└────────┴───────────┴─────────────┘
```

### Шаг 4. Проверяем

Ни одна строка не должна попасть и туда, и туда. Обе строки с `order_id` 6 уходят в карантин, поэтому 3 + 5 = 8.

```sql
SELECT count(*) AS must_be_zero
FROM prod_orders WHERE order_id IN (SELECT order_id FROM dead_letter);
```

```text
┌──────────────┐
│ must_be_zero │
│    int64     │
├──────────────┤
│            0 │
└──────────────┘
```

### Задания

1. Посчитайте, сколько строк не прошли каждое правило.
2. Покажите, что лежит в карантине и почему.
3. Новое правило: заказ не старше `2026-01-09`. Найдите нарушения в `prod_orders`.

<details><summary>Решение</summary>

```sql
SELECT reason, count(*) AS rows_failed FROM audit_failures GROUP BY reason ORDER BY reason;
```

```text
┌──────────────────────┬─────────────┐
│        reason        │ rows_failed │
│       varchar        │    int64    │
├──────────────────────┼─────────────┤
│ amount вне 0..10000  │           1 │
│ customer_id пустой   │           1 │
│ order_id повторяется │           1 │
│ недопустимый status  │           1 │
└──────────────────────┴─────────────┘
```

```sql
SELECT order_id, customer_id, reasons FROM dead_letter ORDER BY order_id, customer_id;
```

```text
┌──────────┬─────────────┬──────────────────────┐
│ order_id │ customer_id │       reasons        │
│  int32   │    int32    │       varchar        │
├──────────┼─────────────┼──────────────────────┤
│        3 │        NULL │ customer_id пустой   │
│        4 │         103 │ amount вне 0..10000  │
│        5 │         104 │ недопустимый status  │
│        6 │         105 │ order_id повторяется │
│        6 │         106 │ order_id повторяется │
└──────────┴─────────────┴──────────────────────┘
```

```sql
SELECT order_id, order_date FROM prod_orders WHERE order_date < DATE '2026-01-09';
```

```text
┌──────────┬────────────┐
│ order_id │ order_date │
│  int32   │    date    │
├──────────┼────────────┤
│        2 │ 2026-01-05 │
└──────────┴────────────┘
```

Задание 3 — это `historical detection`: заказ 2 прошёл аудит, потому что правила не было.

</details>

## Вопросы для самопроверки

1. Почему авторы считают, что нарушения надо искать в коде, а не только в данных?
2. Когда плохие данные лучше отправить в карантин, а когда пропустить?
3. Чем `source code flow graph` отличается от `data lineage` и зачем их соединять?
4. Какие три проблемы привели авторов к `SCA`?
5. Почему `CI/CD` называют самым важным компонентом `prevention`?
6. Чему учит история Epic Sepsis Model?

Предыдущая: [Компоненты контракта: data assets и описание контракта](/book-summaries/engineering/data-contracts/05-assets-and-definition/). Следующая: [Внедрение data contracts на практике](/book-summaries/engineering/data-contracts/07-implementing-data-contracts/).
