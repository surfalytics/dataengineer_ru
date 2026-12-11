---
title: "97 Things Every Data Engineer Should Know — конспект книги"
head:
  - tag: title
    content: "Советы дата-инженеру: конспект 97 Things | Инжиниринг Данных"
description: "Конспект книги 97 Things Every Data Engineer Should Know на русском: 97 эссе практиков о карьере, pipeline, хранилищах, потоках, качестве данных и приватности."
author: "Tobias Macey (ред.)"
about: "97 коротких эссе практиков: карьера, люди и проекты, выбор технологий, `pipeline`, хранилища, потоки, качество данных, метаданные, приватность и ML. 11 глав по темам"
sidebar:
  order: 0
  label: "Обзор книги"
tags:
  - books
  - career
  - data-engineering
---

**97 Things Every Data Engineer Should Know: Collective Wisdom from the Experts** — сборник под редакцией Tobias Macey (O'Reilly, 2021). Тобиас Мэйси ведёт подкаст Data Engineering Podcast, и многие авторы книги — гости этого подкаста. В книге 97 коротких эссе, каждое на две-три страницы. Их написали почти 80 практиков: дата-инженеры, архитекторы, руководители команд и основатели компаний, а некоторые авторы написали по несколько эссе. В оригинале эссе идут по алфавиту названий, без деления на темы. Мы собрали их в 11 глав по темам.

> Это подробный пересказ на русском, а не перевод. За полным текстом идите в оригинал.

📥 [Скачать конспект в EPUB](/downloads/97-things-every-data-engineer-should-know.epub) — для телефона и электронной книги.

![Карта конспекта: 11 глав в пяти темах — профессия и люди, технологии и pipeline, данные в движении, качество и доверие, данные для ML](/assets/97-things-every-data-engineer-should-know/ch00-book-map.png)

Читайте карту по колонкам слева направо. Первая колонка о профессии и людях вокруг дата-инженера. Вторая и третья — о том, как выбирать технологии, строить `pipeline`, хранить данные и работать с потоками. Четвёртая колонка о том, как сделать данные надёжными, понятными и защищёнными, а пятая — о работе рядом с `data scientist`.

## О чём книга простыми словами

Это не учебник, а сборник советов от людей, которые уже много лет строят системы данных. Каждое эссе отвечает на один вопрос, например: как войти в профессию, почему проект провалился, когда не нужен Spark, что делать с опоздавшими событиями, как назвать колонки, кто должен проверять бизнес-правила. Эссе короткие, и в каждом одна главная мысль.

Авторы не всегда согласны друг с другом. Один советует принять `data lake`, другой предупреждает, что в нём нет `ACID`. Один хвалит `NoSQL`, другой напоминает, что большинство задач — не `big data`. Мы сохранили эти споры: они показывают, что у каждого решения есть цена.

Однако через всю книгу проходит одна общая мысль: инструмент вторичен. Важнее понять задачу и потребителей данных, проверять данные автоматически и выбирать решения, которые потом можно поменять. Технологии с 2021 года сменились, но эти советы не устарели.

## Как мы собрали главы

В оригинале эссе идут от A до Z, поэтому рядом могут стоять эссе о карьере и о теореме `CAP`. Поэтому мы сгруппировали 97 эссе в 11 глав по темам. На странице главы у каждого эссе свой раздел «Эссе N», где N — номер эссе в книге. Под заголовком стоят английское название и автор, так что эссе легко найти в оригинале. Полный список эссе с главами конспекта — в конце этой страницы.

## Что нужно знать заранее

- **Что делает дата-инженер.** Если тема новая, начните с нашей страницы [Кто такой дата-инженер](/start/what-is-de/).
- **Базовые понятия:** хранилище данных, `ETL`, `pipeline`, пакетная и потоковая обработка. Основа есть в [конспекте Fundamentals of Data Engineering](/book-summaries/engineering/fundamentals-of-data-engineering/) и на страницах [ETL](/processing/etl/) и [потоковая обработка](/processing/streaming/).
- **SQL на уровне чтения запросов.** Кода в книге почти нет, но эссе часто ссылаются на SQL. Потренироваться можно в [практике по SQL](/practice/sql/).
- Большой опыт работы не нужен, потому что эссе короткие и написаны для широкого круга читателей.

## Зачем читать

- Чтобы за один вечер увидеть всю профессию: от карьеры и общения с людьми до потоков, метаданных и приватности.
- Чтобы узнать типичные ошибки, которые авторы сделали сами: «серебряная пуля», `dual-write`, `data lake` без правил, тесты без плана действий.
- Чтобы получить готовые списки вопросов и проверок: десять вопросов перед проектом, пять практик стабильной обработки, семь проблем ML-проектов.
- Чтобы услышать разные точки зрения на одни и те же решения и научиться выбирать с учётом цены.
- Чтобы найти темы для углублённого чтения: почти каждое эссе — вход в большую тему.

## Как устроена книга

Главы конспекта сгруппированы в пять тем. Темы идут от человека к технике и обратно к людям, которым нужны данные.

| Тема | Главы | О чём |
|---|---|---|
| Профессия и люди | 1–2 | Как войти в профессию и расти в ней, как работать с потребителями данных и не провалить проект |
| Технологии и `pipeline` | 3–5 | Как выбирать инструменты, проектировать `pipeline` и хранить данные: хранилище, `data lake`, `data mesh` |
| Данные в движении | 6–7 | `CDC`, лог событий, время событий, распределённые системы и производительность |
| Качество и доверие | 8–10 | Тесты и проверки данных, платформа и метаданные, безопасность и приватность |
| Данные для ML | 11 | A/B-тесты, проекты `data science` и ML с точки зрения дата-инженера |

Главы не зависят друг от друга, поэтому их можно читать в любом порядке. Эссе внутри главы тоже независимы, так что удобно читать по одному эссе за раз.

## Главные идеи

| Идея | Глава |
|---|---|
| В профессии остаются те, кто знает основы, автоматизирует проверки и показывает бизнесу ценность своей работы | [1. Профессия и карьера](/book-summaries/engineering/97-things-every-data-engineer-should-know/01-profession-and-career/) |
| Проекты проваливаются из-за людей и вопросов, которые не задали вовремя, а не из-за технологий | [2. Люди, команды и проекты](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) |
| Сначала поймите задачу и полную цену решения, потом выбирайте инструмент. Выбор должен оставлять путь назад | [3. Инструменты и выбор технологий](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/) |
| Скорость `pipeline` уже не главное: важнее масштабируемость, цена и простота поддержки | [4. Проектирование pipeline](/book-summaries/engineering/97-things-every-data-engineer-should-know/04-pipeline-design/) |
| У хранилища данных, `data lake` и `data mesh` есть своя цена, и её надо знать заранее | [5. Хранилища, data lake и архитектура](/book-summaries/engineering/97-things-every-data-engineer-should-know/05-storage-and-architecture/) |
| Изменения базы лучше брать из её журнала (`CDC`), а не писать в две системы сразу. Время события и время обработки — разные вещи | [6. Потоки, события и время](/book-summaries/engineering/97-things-every-data-engineer-should-know/06-streaming-and-events/) |
| В распределённой системе приходится выбирать между согласованностью, доступностью и задержкой | [7. Распределённые системы и производительность](/book-summaries/engineering/97-things-every-data-engineer-should-know/07-distributed-systems/) |
| Данные проверяют на входе, внутри и на выходе `pipeline`, а план на случай упавшего теста готовят заранее | [8. Качество данных и тесты](/book-summaries/engineering/97-things-every-data-engineer-should-know/08-data-quality-and-testing/) |
| Платформу данных строят как продукт и описывают метаданными, чтобы знать, что есть, откуда оно и когда ломается | [9. Платформа, метаданные и observability](/book-summaries/engineering/97-things-every-data-engineer-should-know/09-platform-and-metadata/) |
| Через дата-инженера проходят чужие личные данные, поэтому приватность и этика — часть его работы | [10. Безопасность, приватность и этика](/book-summaries/engineering/97-things-every-data-engineer-should-know/10-security-and-privacy/) |
| Проекты `data science` и ML чаще ломаются из-за данных и организации, чем из-за моделей | [11. Data science и ML](/book-summaries/engineering/97-things-every-data-engineer-should-know/11-data-science-and-ml/) |

## Как читать

- **Новичок.** Начните с [главы 1](/book-summaries/engineering/97-things-every-data-engineer-should-know/01-profession-and-career/) о профессии и [главы 2](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) о работе с людьми. Затем прочитайте [главу 3](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/): она учит не гнаться за модными инструментами.
- **Analytics engineer.** Вам будут ближе всего [глава 4](/book-summaries/engineering/97-things-every-data-engineer-should-know/04-pipeline-design/) о проектировании `pipeline` и SQL, [глава 8](/book-summaries/engineering/97-things-every-data-engineer-should-know/08-data-quality-and-testing/) о проверках данных и [глава 9](/book-summaries/engineering/97-things-every-data-engineer-should-know/09-platform-and-metadata/) о метаданных и `lineage`.
- **Data engineer.** Прочитайте технические главы [5](/book-summaries/engineering/97-things-every-data-engineer-should-know/05-storage-and-architecture/), [6](/book-summaries/engineering/97-things-every-data-engineer-should-know/06-streaming-and-events/) и [7](/book-summaries/engineering/97-things-every-data-engineer-should-know/07-distributed-systems/), а затем [главу 10](/book-summaries/engineering/97-things-every-data-engineer-should-know/10-security-and-privacy/) о приватности: эту тему часто пропускают.
- **Руководитель.** Вам пригодятся [глава 2](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) о проектах и командах, [глава 3](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/) о цене технологий и [глава 11](/book-summaries/engineering/97-things-every-data-engineer-should-know/11-data-science-and-ml/) о том, почему проекты `data science` не дают ценности.

## Разбор по главам

| Глава | Эссе | На какой вопрос отвечает |
|---|---|---|
| [1. Профессия и карьера](/book-summaries/engineering/97-things-every-data-engineer-should-know/01-profession-and-career/) | 9 | Как войти в профессию, какие знания нужны и как показать свою ценность |
| [2. Люди, команды и проекты](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) | 10 | Как работать с потребителями данных, когда говорить «нет» и что спросить до старта проекта |
| [3. Инструменты и выбор технологий](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/) | 10 | Как выбирать между Spark, SQL, `NoSQL`, open source и облаком и считать полную цену выбора |
| [4. Проектирование pipeline](/book-summaries/engineering/97-things-every-data-engineer-should-know/04-pipeline-design/) | 10 | Как выбрать модель батчей, разбить `ETL` на простые задачи и сделать `pipeline` надёжным |
| [5. Хранилища, data lake и архитектура](/book-summaries/engineering/97-things-every-data-engineer-should-know/05-storage-and-architecture/) | 10 | Как устроен слой хранения и когда выбирать хранилище данных, `data lake` или `data mesh` |
| [6. Потоки, события и время](/book-summaries/engineering/97-things-every-data-engineer-should-know/06-streaming-and-events/) | 9 | Как передавать изменения через `CDC` и лог и как работать со временем событий и `late data` |
| [7. Распределённые системы и производительность](/book-summaries/engineering/97-things-every-data-engineer-should-know/07-distributed-systems/) | 8 | Что дают согласованность и `CAP` и от чего на самом деле зависит скорость |
| [8. Качество данных и тесты](/book-summaries/engineering/97-things-every-data-engineer-should-know/08-data-quality-and-testing/) | 10 | Где ставить проверки, кто пишет бизнес-правила и что делать, когда тест упал |
| [9. Платформа, метаданные и observability](/book-summaries/engineering/97-things-every-data-engineer-should-know/09-platform-and-metadata/) | 9 | Как автоматизировать инфраструктуру, вести метаданные и `lineage` и наблюдать за данными |
| [10. Безопасность, приватность и этика](/book-summaries/engineering/97-things-every-data-engineer-should-know/10-security-and-privacy/) | 5 | Как собирать данные с согласием, защищать их и когда делиться ими опасно |
| [11. Data science и ML](/book-summaries/engineering/97-things-every-data-engineer-should-know/11-data-science-and-ml/) | 7 | Как помочь A/B-тестам и ML-проектам и почему командам нужны `generalist` |

## Все 97 эссе

В таблице эссе идут в порядке книги. Название дано по-английски, как в оригинале, а ссылка ведёт на главу конспекта с пересказом.

| № | Эссе | Автор | Глава |
|---|---|---|---|
| 1 | *A (Book) Case for Eventual Consistency* | Denise Koessler Gosnell | [Глава 7](/book-summaries/engineering/97-things-every-data-engineer-should-know/07-distributed-systems/) |
| 2 | *A/B and How to Be* | Sonia Mehta | [Глава 11](/book-summaries/engineering/97-things-every-data-engineer-should-know/11-data-science-and-ml/) |
| 3 | *About the Storage Layer* | Julien Le Dem | [Глава 5](/book-summaries/engineering/97-things-every-data-engineer-should-know/05-storage-and-architecture/) |
| 4 | *Analytics as the Secret Glue for Microservice Architectures* | Elias Nema | [Глава 6](/book-summaries/engineering/97-things-every-data-engineer-should-know/06-streaming-and-events/) |
| 5 | *Automate Your Infrastructure* | Christiano Anderson | [Глава 9](/book-summaries/engineering/97-things-every-data-engineer-should-know/09-platform-and-metadata/) |
| 6 | *Automate Your Pipeline Tests* | Tom White | [Глава 8](/book-summaries/engineering/97-things-every-data-engineer-should-know/08-data-quality-and-testing/) |
| 7 | *Be Intentional About the Batching Model in Your Data Pipelines* | Raghotham Murthy | [Глава 4](/book-summaries/engineering/97-things-every-data-engineer-should-know/04-pipeline-design/) |
| 8 | *Beware of Silver-Bullet Syndrome* | Thomas Nield | [Глава 3](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/) |
| 9 | *Building a Career as a Data Engineer* | Vijay Kiran | [Глава 1](/book-summaries/engineering/97-things-every-data-engineer-should-know/01-profession-and-career/) |
| 10 | *Business Dashboards for Data Pipelines* | Valliappa (Lak) Lakshmanan | [Глава 9](/book-summaries/engineering/97-things-every-data-engineer-should-know/09-platform-and-metadata/) |
| 11 | *Caution: Data Science Projects Can Turn into the Emperor's New Clothes* | Shweta Katre | [Глава 11](/book-summaries/engineering/97-things-every-data-engineer-should-know/11-data-science-and-ml/) |
| 12 | *Change Data Capture* | Raghotham Murthy | [Глава 6](/book-summaries/engineering/97-things-every-data-engineer-should-know/06-streaming-and-events/) |
| 13 | *Column Names as Contracts* | Emily Riederer | [Глава 8](/book-summaries/engineering/97-things-every-data-engineer-should-know/08-data-quality-and-testing/) |
| 14 | *Consensual, Privacy-Aware Data Collection* | Katharine Jarmul | [Глава 10](/book-summaries/engineering/97-things-every-data-engineer-should-know/10-security-and-privacy/) |
| 15 | *Cultivate Good Working Relationships with Data Consumers* | Ido Shlomo | [Глава 2](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) |
| 16 | *Data Engineering != Spark* | Jesse Anderson | [Глава 3](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/) |
| 17 | *Data Engineering for Autonomy and Rapid Innovation* | Jeff Magnusson | [Глава 2](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) |
| 18 | *Data Engineering from a Data Scientist's Perspective* | Bill Franks | [Глава 11](/book-summaries/engineering/97-things-every-data-engineer-should-know/11-data-science-and-ml/) |
| 19 | *Data Pipeline Design Patterns for Reusability and Extensibility* | Mukul Sood | [Глава 4](/book-summaries/engineering/97-things-every-data-engineer-should-know/04-pipeline-design/) |
| 20 | *Data Quality for Data Engineers* | Katharine Jarmul | [Глава 8](/book-summaries/engineering/97-things-every-data-engineer-should-know/08-data-quality-and-testing/) |
| 21 | *Data Security for Data Engineers* | Katharine Jarmul | [Глава 10](/book-summaries/engineering/97-things-every-data-engineer-should-know/10-security-and-privacy/) |
| 22 | *Data Validation Is More Than Summary Statistics* | Emily Riederer | [Глава 8](/book-summaries/engineering/97-things-every-data-engineer-should-know/08-data-quality-and-testing/) |
| 23 | *Data Warehouses Are the Past, Present, and Future* | James Densmore | [Глава 5](/book-summaries/engineering/97-things-every-data-engineer-should-know/05-storage-and-architecture/) |
| 24 | *Defining and Managing Messages in Log-Centric Architectures* | Boris Lublinsky | [Глава 6](/book-summaries/engineering/97-things-every-data-engineer-should-know/06-streaming-and-events/) |
| 25 | *Demystify the Source and Illuminate the Data Pipeline* | Meghan Kwartler | [Глава 2](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) |
| 26 | *Develop Communities, Not Just Code* | Emily Riederer | [Глава 2](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) |
| 27 | *Effective Data Engineering in the Cloud World* | Dipti Borkar | [Глава 3](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/) |
| 28 | *Embrace the Data Lake Architecture* | Vinoth Chandar | [Глава 5](/book-summaries/engineering/97-things-every-data-engineer-should-know/05-storage-and-architecture/) |
| 29 | *Embracing Data Silos* | Bin Fan и Amelia Wong | [Глава 5](/book-summaries/engineering/97-things-every-data-engineer-should-know/05-storage-and-architecture/) |
| 30 | *Engineering Reproducible Data Science Projects* | Tianhui Michael Li | [Глава 11](/book-summaries/engineering/97-things-every-data-engineer-should-know/11-data-science-and-ml/) |
| 31 | *Five Best Practices for Stable Data Processing* | Christian Lauer | [Глава 4](/book-summaries/engineering/97-things-every-data-engineer-should-know/04-pipeline-design/) |
| 32 | *Focus on Maintainability and Break Up Those ETL Tasks* | Chris Moradi | [Глава 4](/book-summaries/engineering/97-things-every-data-engineer-should-know/04-pipeline-design/) |
| 33 | *Friends Don't Let Friends Do Dual-Writes* | Gunnar Morling | [Глава 6](/book-summaries/engineering/97-things-every-data-engineer-should-know/06-streaming-and-events/) |
| 34 | *Fundamental Knowledge* | Pedro Marcelino | [Глава 1](/book-summaries/engineering/97-things-every-data-engineer-should-know/01-profession-and-career/) |
| 35 | *Getting the Structured Back into SQL* | Elias Nema | [Глава 4](/book-summaries/engineering/97-things-every-data-engineer-should-know/04-pipeline-design/) |
| 36 | *Give Data Products a Frontend with Latent Documentation* | Emily Riederer | [Глава 9](/book-summaries/engineering/97-things-every-data-engineer-should-know/09-platform-and-metadata/) |
| 37 | *How Data Pipelines Evolve* | Chris Heinzmann | [Глава 4](/book-summaries/engineering/97-things-every-data-engineer-should-know/04-pipeline-design/) |
| 38 | *How to Build Your Data Platform like a Product* | Barr Moses и Atul Gupte | [Глава 9](/book-summaries/engineering/97-things-every-data-engineer-should-know/09-platform-and-metadata/) |
| 39 | *How to Prevent a Data Mutiny* | Sean Knapp | [Глава 2](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) |
| 40 | *Know the Value per Byte of Your Data* | Dhruba Borthakur | [Глава 3](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/) |
| 41 | *Know Your Latencies* | Dhruba Borthakur | [Глава 7](/book-summaries/engineering/97-things-every-data-engineer-should-know/07-distributed-systems/) |
| 42 | *Learn to Use a NoSQL Database, but Not like an RDBMS* | Kirk Kirkconnell | [Глава 5](/book-summaries/engineering/97-things-every-data-engineer-should-know/05-storage-and-architecture/) |
| 43 | *Let the Robots Enforce the Rules* | Anthony Burdi | [Глава 8](/book-summaries/engineering/97-things-every-data-engineer-should-know/08-data-quality-and-testing/) |
| 44 | *Listen to Your Users—but Not Too Much* | Amanda Tomlinson | [Глава 2](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) |
| 45 | *Low-Cost Sensors and the Quality of Data* | Shivanand Prabhoolall Guness | [Глава 8](/book-summaries/engineering/97-things-every-data-engineer-should-know/08-data-quality-and-testing/) |
| 46 | *Maintain Your Mechanical Sympathy* | Tobias Macey | [Глава 7](/book-summaries/engineering/97-things-every-data-engineer-should-know/07-distributed-systems/) |
| 47 | *Metadata ≥ Data* | Jonathan Seidman | [Глава 9](/book-summaries/engineering/97-things-every-data-engineer-should-know/09-platform-and-metadata/) |
| 48 | *Metadata Services as a Core Component of the Data Platform* | Lohit VijayaRenu | [Глава 9](/book-summaries/engineering/97-things-every-data-engineer-should-know/09-platform-and-metadata/) |
| 49 | *Mind the Gap: Your Data Lake Provides No ACID Guarantees* | Einat Orr | [Глава 5](/book-summaries/engineering/97-things-every-data-engineer-should-know/05-storage-and-architecture/) |
| 50 | *Modern Metadata for the Modern Data Stack* | Prukalpa Sankar | [Глава 9](/book-summaries/engineering/97-things-every-data-engineer-should-know/09-platform-and-metadata/) |
| 51 | *Most Data Problems Are Not Big Data Problems* | Thomas Nield | [Глава 3](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/) |
| 52 | *Moving from Software Engineering to Data Engineering* | John Salinas | [Глава 1](/book-summaries/engineering/97-things-every-data-engineer-should-know/01-profession-and-career/) |
| 53 | *Observability for Data Engineers* | Barr Moses | [Глава 9](/book-summaries/engineering/97-things-every-data-engineer-should-know/09-platform-and-metadata/) |
| 54 | *Perfect Is the Enemy of Good* | Bob Haffner | [Глава 3](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/) |
| 55 | *Pipe Dreams* | Scott Haines | [Глава 6](/book-summaries/engineering/97-things-every-data-engineer-should-know/06-streaming-and-events/) |
| 56 | *Preventing the Data Lake Abyss* | Scott Haines | [Глава 5](/book-summaries/engineering/97-things-every-data-engineer-should-know/05-storage-and-architecture/) |
| 57 | *Prioritizing User Experience in Messaging Systems* | Jowanza Joseph | [Глава 6](/book-summaries/engineering/97-things-every-data-engineer-should-know/06-streaming-and-events/) |
| 58 | *Privacy Is Your Problem* | Stephen Bailey | [Глава 10](/book-summaries/engineering/97-things-every-data-engineer-should-know/10-security-and-privacy/) |
| 59 | *QA and All Its Sexiness* | Sonia Mehta | [Глава 8](/book-summaries/engineering/97-things-every-data-engineer-should-know/08-data-quality-and-testing/) |
| 60 | *Seven Things Data Engineers Need to Watch Out for in ML Projects* | Sandeep Uttamchandani | [Глава 11](/book-summaries/engineering/97-things-every-data-engineer-should-know/11-data-science-and-ml/) |
| 61 | *Six Dimensions for Picking an Analytical Data Warehouse* | Gleb Mezhanskiy | [Глава 5](/book-summaries/engineering/97-things-every-data-engineer-should-know/05-storage-and-architecture/) |
| 62 | *Small Files in a Big Data World* | Adi Polak | [Глава 5](/book-summaries/engineering/97-things-every-data-engineer-should-know/05-storage-and-architecture/) |
| 63 | *Streaming Is Different from Batch* | Dean Wampler | [Глава 6](/book-summaries/engineering/97-things-every-data-engineer-should-know/06-streaming-and-events/) |
| 64 | *Tardy Data* | Ariel Shaqed | [Глава 6](/book-summaries/engineering/97-things-every-data-engineer-should-know/06-streaming-and-events/) |
| 65 | *Tech Should Take a Back Seat for Data Project Success* | Andrew Stevenson | [Глава 2](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) |
| 66 | *Ten Must-Ask Questions for Data-Engineering Projects* | Haidar Hadi | [Глава 2](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) |
| 67 | *The Data Pipeline Is Not About Speed* | Rustem Feyzkhanov | [Глава 4](/book-summaries/engineering/97-things-every-data-engineer-should-know/04-pipeline-design/) |
| 68 | *The Dos and Don'ts of Data Engineering* | Christopher Bergh | [Глава 1](/book-summaries/engineering/97-things-every-data-engineer-should-know/01-profession-and-career/) |
| 69 | *The End of ETL as We Know It* | Paul Singman | [Глава 4](/book-summaries/engineering/97-things-every-data-engineer-should-know/04-pipeline-design/) |
| 70 | *The Haiku Approach to Writing Software* | Mitch Seymour | [Глава 4](/book-summaries/engineering/97-things-every-data-engineer-should-know/04-pipeline-design/) |
| 71 | *The Hidden Cost of Data Input/Output* | Lohit VijayaRenu | [Глава 7](/book-summaries/engineering/97-things-every-data-engineer-should-know/07-distributed-systems/) |
| 72 | *The Holy War Between Proprietary and Open Source Is a Lie* | Paige Roberts | [Глава 3](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/) |
| 73 | *The Implications of the CAP Theorem* | Paul Doran | [Глава 7](/book-summaries/engineering/97-things-every-data-engineer-should-know/07-distributed-systems/) |
| 74 | *The Importance of Data Lineage* | Julien Le Dem | [Глава 9](/book-summaries/engineering/97-things-every-data-engineer-should-know/09-platform-and-metadata/) |
| 75 | *The Many Meanings of Missingness* | Emily Riederer | [Глава 8](/book-summaries/engineering/97-things-every-data-engineer-should-know/08-data-quality-and-testing/) |
| 76 | *The Six Words That Will Destroy Your Career* | Bartosz Mikulski | [Глава 1](/book-summaries/engineering/97-things-every-data-engineer-should-know/01-profession-and-career/) |
| 77 | *The Three Invaluable Benefits of Open Source for Testing Data Quality* | Tom Baeyens | [Глава 8](/book-summaries/engineering/97-things-every-data-engineer-should-know/08-data-quality-and-testing/) |
| 78 | *The Three Rs of Data Engineering* | Tobias Macey | [Глава 4](/book-summaries/engineering/97-things-every-data-engineer-should-know/04-pipeline-design/) |
| 79 | *The Two Types of Data Engineering and Data Engineers* | Jesse Anderson | [Глава 1](/book-summaries/engineering/97-things-every-data-engineer-should-know/01-profession-and-career/) |
| 80 | *The Yin and Yang of Big Data Scalability* | Paul Brebner (Instaclustr) | [Глава 7](/book-summaries/engineering/97-things-every-data-engineer-should-know/07-distributed-systems/) |
| 81 | *Threading and Concurrency in Data Processing* | Matthew Housley | [Глава 7](/book-summaries/engineering/97-things-every-data-engineer-should-know/07-distributed-systems/) |
| 82 | *Three Important Distributed Programming Concepts* | Adi Polak | [Глава 7](/book-summaries/engineering/97-things-every-data-engineer-should-know/07-distributed-systems/) |
| 83 | *Time (Semantics) Won't Wait* | Marta Paes Moreira и Fabian Hueske | [Глава 6](/book-summaries/engineering/97-things-every-data-engineer-should-know/06-streaming-and-events/) |
| 84 | *Tools Don't Matter, Patterns and Practices Do* | Bas Geerdink | [Глава 3](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/) |
| 85 | *Total Opportunity Cost of Ownership* | Joe Reis | [Глава 3](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/) |
| 86 | *Understanding the Ways Different Data Domains Solve Problems* | Matthew Seal | [Глава 2](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) |
| 87 | *What Is a Data Engineer? Clue: We're Data Science Enablers* | Lewis Gavin | [Глава 1](/book-summaries/engineering/97-things-every-data-engineer-should-know/01-profession-and-career/) |
| 88 | *What Is a Data Mesh, and How Not to Mesh It Up* | Barr Moses и Lior Gavish | [Глава 5](/book-summaries/engineering/97-things-every-data-engineer-should-know/05-storage-and-architecture/) |
| 89 | *What Is Big Data?* | Ami Levin | [Глава 1](/book-summaries/engineering/97-things-every-data-engineer-should-know/01-profession-and-career/) |
| 90 | *What to Do When You Don't Get Any Credit* | Jesse Anderson | [Глава 1](/book-summaries/engineering/97-things-every-data-engineer-should-know/01-profession-and-career/) |
| 91 | *When Our Data Science Team Didn't Produce Value* | Joel Nantais | [Глава 11](/book-summaries/engineering/97-things-every-data-engineer-should-know/11-data-science-and-ml/) |
| 92 | *When to Avoid the Naive Approach* | Nimrod Parasol | [Глава 3](/book-summaries/engineering/97-things-every-data-engineer-should-know/03-tools-and-choices/) |
| 93 | *When to Be Cautious About Sharing Data* | Thomas Nield | [Глава 10](/book-summaries/engineering/97-things-every-data-engineer-should-know/10-security-and-privacy/) |
| 94 | *When to Talk and When to Listen* | Steven Finkelstein | [Глава 2](/book-summaries/engineering/97-things-every-data-engineer-should-know/02-people-and-projects/) |
| 95 | *Why Data Science Teams Need Generalists, Not Specialists* | Eric Colson | [Глава 11](/book-summaries/engineering/97-things-every-data-engineer-should-know/11-data-science-and-ml/) |
| 96 | *With Great Data Comes Great Responsibility* | Lohit VijayaRenu | [Глава 10](/book-summaries/engineering/97-things-every-data-engineer-should-know/10-security-and-privacy/) |
| 97 | *Your Data Tests Failed! Now What?* | Sam Bail | [Глава 8](/book-summaries/engineering/97-things-every-data-engineer-should-know/08-data-quality-and-testing/) |
