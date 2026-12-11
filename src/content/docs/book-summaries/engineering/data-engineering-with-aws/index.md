---
title: "Data Engineering with AWS — конспект книги"
head:
  - tag: title
    content: "Data Engineering with AWS: конспект книги на русском | Инжиниринг Данных"
description: "Подробный конспект книги Data Engineering with AWS на русском: data lake на S3, Glue, Redshift, Athena, QuickSight, Iceberg, data mesh и DataOps. 17 глав."
author: "Gareth Eagar"
about: "Аналитические `pipeline` на AWS: `data lake` на S3, загрузка через DMS и Kinesis, Glue, Redshift, Athena, QuickSight, оркестрация, Iceberg, `data mesh` и DataOps. Практика на DuckDB. 17 глав"
sidebar:
  order: 0
  label: "Обзор книги"
tags:
  - books
  - aws
  - data-lake
  - pipeline
---

**Data Engineering with AWS, 2-е издание** — книга Gareth Eagar (Packt, октябрь 2023). Автор работает в AWS с 2017 года архитектором решений и помогает компаниям строить платформы данных. Книга учит строить аналитические `pipeline` в облаке AWS: от загрузки данных в `data lake` на Amazon S3 до дашбордов, ML и `data mesh`. Почти в каждой главе есть практика в консоли AWS. В книге 17 глав в трёх частях.

> Это подробный пересказ на русском, а не перевод. За полным текстом идите в оригинал.

📥 [Скачать конспект в EPUB](/downloads/data-engineering-with-aws.epub) — для телефона и электронной книги.

![Карта книги: 17 глав в трёх частях — понятия и инструменты, pipeline на AWS, анализ, ML и современные подходы](/assets/data-engineering-with-aws/ch00-book-map.png)

Читайте карту по колонкам слева направо. Первая часть даёт понятия и обзор сервисов AWS. Вторая часть идёт по `pipeline` шаг за шагом: проект, загрузка, трансформации, потребители, Redshift и оркестрация. Третья часть показывает, кто и как пользуется готовыми данными, а потом переходит к новым подходам: транзакционный `data lake`, `data mesh` и DataOps.

## О чём книга простыми словами

Компании собирают всё больше данных, но сырые данные почти бесполезны. Чтобы аналитик построил отчёт, а дата-сайентист обучил модель, данные нужно загрузить, очистить, объединить и положить туда, где их удобно читать. Эту работу делает дата-инженер, а облако снимает с него заботу о серверах и позволяет платить только за то, что он использует.

Главная модель книги — `data lake` на Amazon S3 с тремя зонами. В `landing zone` данные лежат как пришли, в `clean zone` они уже очищены и переведены в Parquet, а в `curated zone` подготовлены под задачу конкретного потребителя. Вокруг этого озера автор собирает сервисы AWS. Например, DMS и Kinesis загружают данные, а Glue преобразует их и ведёт каталог. Athena и Redshift отвечают на SQL, QuickSight строит дашборды, а Step Functions запускает шаги по порядку.

Автор повторяет одну мысль во многих главах: `pipeline` проектируют от потребителей, а не от источников. Иначе говоря, сначала узнают, кому и зачем нужны данные, и только потом выбирают инструменты. Ещё одна сквозная тема — безопасность и `data governance`: данные нужно защитить и описать в каталоге, иначе им никто не будет доверять.

## Что нужно знать заранее

- **SQL на уровне `SELECT`, `JOIN` и `GROUP BY`.** Если нужна база, начните с [практики по SQL](/practice/sql/).
- **Основы хранилищ данных и `ETL`.** Помогут наши страницы о [хранилищах данных](/processing/dw/) и [ETL](/processing/etl/).
- **Что такое облако.** Обзор есть на странице [об облачных платформах](/tools/cloud/). Для практики нужен свой аккаунт AWS: как его завести безопасно, описано в главе 1.
- **Python на уровне чтения кода.** Примеры с AWS Lambda и Glue написаны на Python и PySpark.
- Общую картину профессии даёт [конспект Fundamentals of Data Engineering](/book-summaries/engineering/fundamentals-of-data-engineering/).

## Зачем читать

- Чтобы получить карту сервисов AWS для данных и понять, когда брать каждый из них.
- Чтобы научиться проектировать `pipeline` от требований потребителей на сессии у доски.
- Чтобы понять, как устроены `data lake`, хранилище и `lakehouse` и чем они отличаются.
- Чтобы узнать, как сократить счёт за Athena и Redshift с помощью Parquet, `partition` и правильного распределения данных.
- Чтобы увидеть, как Iceberg, Hudi и Delta Lake добавляют транзакции в `data lake`.
- Чтобы понять, как `data mesh` и DataOps меняют работу команды данных.

## Как устроена книга

Книга идёт от понятий к практике, а потом к общей картине и новым подходам.

| Часть | Главы | О чём |
|---|---|---|
| I. Понятия и тренды | 1–4 | Роль дата-инженера, архитектуры для аналитики, обзор сервисов AWS, безопасность, `data governance` и каталог |
| II. `Data lake` и `lakehouse` на практике | 5–10 | Проектирование `pipeline`, загрузка пакетных и потоковых данных, трансформации, потребители, `data mart` в Redshift и оркестрация |
| III. Большая картина | 11–17 | Athena, QuickSight, AI и ML, транзакционный `data lake`, `data mesh`, современная платформа данных и тренды |

Первая часть даёт словарь и обзор инструментов, поэтому без неё трудно читать остальное. Вторая часть строит один большой `pipeline`: каждая глава отвечает за свой шаг, а глава 10 связывает шаги вместе. Третья часть сначала показывает потребителей готовых данных, а потом выходит за рамки одного `pipeline`: к формату таблиц, организации команд и работе платформы в целом.

## Главные идеи

| Идея | Глава |
|---|---|
| Хранилище, `data lake` и `lakehouse` решают разные задачи, и `lakehouse` пытается соединить их сильные стороны | [2](/book-summaries/engineering/data-engineering-with-aws/02-data-management-architectures/) |
| Для одной задачи в AWS почти всегда есть несколько сервисов, и выбор зависит от объёма, свежести и навыков команды | [3](/book-summaries/engineering/data-engineering-with-aws/03-aws-toolkit/) |
| Без защиты, каталога и контроля качества данным никто не доверяет | [4](/book-summaries/engineering/data-engineering-with-aws/04-governance-security-catalog/) |
| `Pipeline` проектируют от потребителей к источникам, а начинают с одного проекта с понятной пользой | [5](/book-summaries/engineering/data-engineering-with-aws/05-architecting-pipelines/) |
| Перед выбором инструмента загрузки нужно оценить источник по пяти V | [6](/book-summaries/engineering/data-engineering-with-aws/06-ingesting-batch-streaming/) |
| Сначала идут общие шаги подготовки (Parquet, `partitioning`, очистка), потом бизнес-трансформации | [7](/book-summaries/engineering/data-engineering-with-aws/07-transforming-data/) |
| В Redshift грузят только `hot` data, а историю читают из озера через Spectrum | [9](/book-summaries/engineering/data-engineering-with-aws/09-data-marts-redshift/) |
| В продакшене шаги `pipeline` запускает оркестратор, а не человек | [10](/book-summaries/engineering/data-engineering-with-aws/10-orchestration/) |
| В Athena платят за просканированные данные, поэтому запрос должен читать как можно меньше | [11](/book-summaries/engineering/data-engineering-with-aws/11-athena/) |
| `Open table format` даёт озеру транзакции, обновление строк и `time travel` | [14](/book-summaries/engineering/data-engineering-with-aws/14-transactional-data-lakes/) |
| `Data mesh` — это прежде всего смена ответственности за данные, а не набор технологий | [15](/book-summaries/engineering/data-engineering-with-aws/15-data-mesh/) |
| Платформу делает надёжной DataOps: код в Git, автоматическая выкладка и мониторинг | [16](/book-summaries/engineering/data-engineering-with-aws/16-modern-data-platform/) |

## Как читать

- **Новичок:** читайте по порядку. Главы 1–3 дают основу, а главы 5–7 показывают, как собрать первый `pipeline`.
- **Analytics engineer:** начните с глав 2, 7 и 8, а затем переходите к главам 9, 11 и 12 о Redshift, Athena и QuickSight.
- **Data engineer:** главное для вас — главы 3–7 и 10. Если работаете с озером, добавьте главу 14 об Iceberg и главу 11 об оптимизации запросов.
- **Руководитель:** прочитайте главы 1, 5, 15 и 16. Они о том, как выбрать проект, как устроить команды и какой должна быть платформа. Глава 17 добавляет тренды и `FinOps`.

## Как работать с практикой

Практика в книге идёт в консоли AWS, поэтому для неё нужен свой аккаунт. Глава 1 объясняет, как завести его безопасно, а глава 17 — как удалить всё созданное, чтобы не платить лишнего. Мы пересказали шаги списками.

При этом многие идеи можно проверить и без AWS. В главах 7, 9, 11 и 14 есть задачи на DuckDB: Parquet и `partition`, распределение данных, сокращение сканирования и транзакционные таблицы. Код из глав лежит в папке `scripts/de-with-aws-code/` репозитория сайта, а инструкция по запуску — в её `README.md`. Скрипты используют Python 3.12, DuckDB 1.4.3, pandas и pyarrow и ничего не запускают в облаке.

## Разбор по главам

| Глава | О чём |
|---|---|
| [1. Введение в data engineering](/book-summaries/engineering/data-engineering-with-aws/01-introduction/) | Почему данные стали ценны, что делает дата-инженер и как безопасно завести аккаунт AWS |
| [2. Архитектуры данных для аналитики](/book-summaries/engineering/data-engineering-with-aws/02-data-management-architectures/) | Чем отличаются хранилище данных, `data lake` и `lakehouse` и как они появились |
| [3. Инструменты AWS для дата-инженера](/book-summaries/engineering/data-engineering-with-aws/03-aws-toolkit/) | Какими сервисами AWS загружать, преобразовывать, оркестрировать и читать данные |
| [4. Governance, безопасность и каталог](/book-summaries/engineering/data-engineering-with-aws/04-governance-security-catalog/) | Как защитить `PII`, раздать права в Lake Formation и описать данные в каталоге |
| [5. Проектирование pipeline](/book-summaries/engineering/data-engineering-with-aws/05-architecting-pipelines/) | Как провести сессию у доски и спроектировать `pipeline` от потребителей |
| [6. Загрузка пакетных и потоковых данных](/book-summaries/engineering/data-engineering-with-aws/06-ingesting-batch-streaming/) | Как выбрать между DMS, Glue, Kinesis и MSK для разных источников |
| [7. Трансформации для аналитики](/book-summaries/engineering/data-engineering-with-aws/07-transforming-data/) | Как перевести данные в Parquet, разбить на `partition`, обработать `CDC` и подготовить под бизнес |
| [8. Потребители данных](/book-summaries/engineering/data-engineering-with-aws/08-data-consumers/) | Кто пользуется данными, какие инструменты им нужны и как с ними работает Glue DataBrew |
| [9. Data marts и Amazon Redshift](/book-summaries/engineering/data-engineering-with-aws/09-data-marts-redshift/) | Как устроен Redshift, как распределять данные и когда читать озеро через Spectrum |
| [10. Оркестрация pipeline](/book-summaries/engineering/data-engineering-with-aws/10-orchestration/) | Как запускать шаги по порядку и обрабатывать сбои в Step Functions, Airflow и Glue |
| [11. Ad hoc запросы в Amazon Athena](/book-summaries/engineering/data-engineering-with-aws/11-athena/) | Как ускорить и удешевить SQL по файлам в S3 и ограничить расходы через `workgroup` |
| [12. Визуализация в Amazon QuickSight](/book-summaries/engineering/data-engineering-with-aws/12-quicksight/) | Как QuickSight читает данные, что такое SPICE и как строить дашборды |
| [13. AI и машинное обучение](/book-summaries/engineering/data-engineering-with-aws/13-ai-and-ml/) | Какие готовые AI-сервисы есть в AWS, как работает SageMaker и что нужно от дата-инженера |
| [14. Транзакционный data lake](/book-summaries/engineering/data-engineering-with-aws/14-transactional-data-lakes/) | Как Iceberg, Hudi и Delta Lake добавляют в озеро транзакции и `time travel` |
| [15. Стратегия data mesh](/book-summaries/engineering/data-engineering-with-aws/15-data-mesh/) | На каких принципах стоит `data mesh` и как собрать его на Lake Formation и DataZone |
| [16. Современная платформа данных на AWS](/book-summaries/engineering/data-engineering-with-aws/16-modern-data-platform/) | Какой должна быть платформа данных, купить её или собрать и как выкладывать код через `CI/CD` |
| [17. Итоги и следующие шаги](/book-summaries/engineering/data-engineering-with-aws/17-wrapping-up/) | Как устроены `pipeline` Spotify и Netflix, какие тренды ждут профессию и как убрать за собой в AWS |
