---
title: "Deciphering Data Architectures — конспект книги"
head:
  - tag: title
    content: "Deciphering Data Architectures: конспект на русском | Инжиниринг Данных"
description: "Подробный конспект книги Джеймса Серры на русском: хранилище, data lake, MDW, data fabric, lakehouse и data mesh. Как выбрать архитектуру данных. 16 глав."
author: "James Serra"
about: "Как выбрать архитектуру данных: реляционное хранилище, `data lake`, `modern data warehouse`, `data fabric`, `lakehouse` и `data mesh`. Моделирование, загрузка, роли в команде и выбор облака. 16 глав"
sidebar:
  order: 0
  label: "Обзор книги"
tags:
  - books
  - architecture
  - data-warehouse
  - data-mesh
---

**Deciphering Data Architectures: Choosing Between a Modern Data Warehouse, Data Fabric, Data Lakehouse, and Data Mesh** — книга Джеймса Серры (James Serra), вышла в O'Reilly в 2024 году. К моменту выхода книги автор девять лет работал архитектором данных в Microsoft и много раз рассказывал клиентам об этих архитектурах. Книга объясняет, как устроены главные архитектуры данных, откуда они взялись и как выбрать подходящую для вашей компании. В книге 16 глав в четырёх частях.

> Это подробный пересказ на русском, а не перевод. За полным текстом идите в оригинал.

📥 [Скачать конспект в EPUB](/downloads/deciphering-data-architectures.epub) — для телефона и электронной книги.

![Карта книги: 16 глав в четырёх частях — основа, общие понятия, четыре архитектуры, люди и технологии](/assets/deciphering-data-architectures/ch00-book-map.png)

Читайте карту по колонкам слева направо. Первая часть объясняет, что такое `big data` и как начать проект с разговора с бизнесом. Вторая разбирает строительные блоки: хранилище, `data lake`, модели и загрузку данных. Третья собирает из этих блоков четыре архитектуры, а четвёртая говорит о команде и выборе платформы.

## О чём книга простыми словами

Компании путаются в названиях архитектур: `data warehouse`, `data lake`, `lakehouse`, `data fabric`, `data mesh`. Продавцы называют одно и то же разными словами, а разное одинаковыми. Поэтому архитекторы и руководители часто выбирают платформу по моде или по совету поставщика, а не по своим задачам. Серра пишет книгу как раз для них, чтобы они могли разобраться в понятиях и спокойно сравнить варианты.

Главная мысль книги такая: каждая новая архитектура появилась как ответ на слабое место предыдущей. Реляционное хранилище плохо принимало сырые данные большого объёма, поэтому появился `data lake`. Озеро без порядка стало свалкой, и тогда их соединили в `modern data warehouse`. Потом к нему добавили слой доступа и поиска (`data fabric`), затем убрали отдельное хранилище (`lakehouse`). Наконец, `data mesh` предложил отдать данные доменным командам. Если понимать эту цепочку, легко увидеть, какую проблему решает каждая архитектура и сколько она стоит.

Автор не продаёт одно решение. Он советует начинать с вопросов к бизнесу, а не с продукта. Кроме того, он напоминает, что проекты данных чаще проваливаются из-за людей и процессов, чем из-за технологий. К `data mesh` Серра относится осторожно: идею он уважает, но считает, что подходит она лишь очень крупным компаниям.

## Что нужно знать заранее

- **Что такое база данных и SQL.** Хватит общего понимания таблиц и запросов. Основы есть в [практике по SQL](/practice/sql/).
- **Как данные попадают в отчёты:** источник, загрузка, хранилище, дашборд. Обзор есть на страницах [ETL](/processing/etl/) и [хранилища данных](/processing/dw/).
- **Основы моделирования.** Глава 8 опирается на звезду и нормальные формы. Подробнее о них рассказывают [страница о моделировании данных](/processing/data-modelling/) и [конспект The Data Warehouse Toolkit](/book-summaries/engineering/data-warehouse-toolkit/).
- **Что такое облако** и чем `IaaS` отличается от `PaaS`. Глава 16 объясняет это сама, но страница [Облачные вычисления](/tools/cloud/) поможет.

## Зачем читать

- Чтобы понять разницу между `MDW`, `data fabric`, `lakehouse` и `data mesh` и не путаться в словах поставщиков.
- Чтобы увидеть, какую проблему решает каждая архитектура и какую цену за неё придётся заплатить.
- Чтобы научиться проводить `architecture design session`, то есть встречу, на которой собирают требования к архитектуре.
- Чтобы разобраться в базовых понятиях: `data mart`, `ODS`, `MDM`, `data virtualization`, `Data Vault`, `lambda` и `kappa`.
- Чтобы трезво оценить `data mesh`: его мифы, риски и случаи, когда он действительно нужен.
- Чтобы узнать, из-за каких ошибок в ролях и процессах проваливаются проекты данных и как их избежать.

## Как устроена книга

Книга идёт от основ к готовым архитектурам, а потом к людям и технологиям, которые эти архитектуры воплощают.

| Часть | Главы | О чём |
|---|---|---|
| I. Основа | 1–3 | Что такое `big data`, какие бывают архитектуры и как начать проект с `architecture design session` |
| II. Общие понятия архитектуры данных | 4–9 | Реляционное хранилище, `data lake`, `data mart`, `MDM`, подходы к проектированию, моделированию и загрузке данных |
| III. Архитектуры данных | 10–14 | `Modern data warehouse`, `data fabric`, `lakehouse`, основы `data mesh` и вопрос, нужен ли он вам |
| IV. Люди, процессы и технологии | 15–16 | Роли в команде, причины провала проектов, выбор облака и платформы |

Вторая часть даёт словарь для третьей: без глав о хранилище и `data lake` трудно понять, чем `MDW` отличается от `lakehouse`. Главы 13 и 14 стоит читать вместе, потому что первая излагает идеи `data mesh`, а вторая их критикует. Четвёртую часть можно читать отдельно, если архитектура уже выбрана.

## Главные идеи

| Идея | Глава |
|---|---|
| `Big data` — это все данные компании любого объёма, скорости и типа, а архитектура нужна, чтобы люди строили отчёты сами | [1. Big data](/book-summaries/engineering/deciphering-data-architectures/01-big-data/) |
| Каждая новая архитектура появилась как ответ на слабое место прежней | [2. Типы архитектур данных](/book-summaries/engineering/deciphering-data-architectures/02-types-of-architectures/) |
| Архитектура начинается со встречи с бизнесом и вопросов, а не с выбора продукта | [3. Architecture design session](/book-summaries/engineering/deciphering-data-architectures/03-architecture-design-session/) |
| Реляционное хранилище даёт `single source of truth`, то есть один источник верных цифр, но требует много работы заранее | [4. Реляционное хранилище данных](/book-summaries/engineering/deciphering-data-architectures/04-relational-data-warehouse/) |
| `Data lake` принимает сырые данные без схемы, а слои и папки не дают ему стать свалкой | [5. Data lake](/book-summaries/engineering/deciphering-data-architectures/05-data-lake/) |
| `Data mart`, `ODS`, `MDM` и каталог данных вместе дают цельную стратегию работы с данными | [6. Хранение данных и процессы](/book-summaries/engineering/deciphering-data-architectures/06-storage-solutions/) |
| Лучшего подхода к проектированию нет: `OLTP` и `OLAP`, `SMP` и `MPP`, `lambda` и `kappa` сочетают под задачу | [7. Подходы к проектированию](/book-summaries/engineering/deciphering-data-architectures/07-approaches-to-design/) |
| Реляционная модель хороша для записи, звезда — для отчётов, `Data Vault` — для истории | [8. Подходы к моделированию данных](/book-summaries/engineering/deciphering-data-architectures/08-data-modeling/) |
| Способ загрузки зависит от задачи, а без `data governance` проект часто проваливается | [9. Подходы к загрузке данных](/book-summaries/engineering/deciphering-data-architectures/09-data-ingestion/) |
| `MDW` готовит данные в озере, а хранилище быстро и безопасно отдаёт их бизнесу | [10. Modern data warehouse](/book-summaries/engineering/deciphering-data-architectures/10-modern-data-warehouse/) |
| `Data fabric` — это `MDW` с дополнительным слоем доступа, поиска и безопасности | [11. Data fabric](/book-summaries/engineering/deciphering-data-architectures/11-data-fabric/) |
| `Delta Lake` даёт озеру функции хранилища, поэтому отдельное `RDW` можно убрать | [12. Data lakehouse](/book-summaries/engineering/deciphering-data-architectures/12-data-lakehouse/) |
| `Data mesh` меняет организацию: данными владеют доменные команды, а не центральная IT | [13. Основы data mesh](/book-summaries/engineering/deciphering-data-architectures/13-data-mesh-foundation/) |
| `Data mesh` дорог и подходит только очень крупным компаниям, поэтому вводить его лучше по шагам | [14. Нужен ли вам data mesh](/book-summaries/engineering/deciphering-data-architectures/14-should-you-adopt-data-mesh/) |
| Проекты проваливаются из-за неясных ролей, нереальных сроков и плохого общения с бизнесом | [15. Люди и процессы](/book-summaries/engineering/deciphering-data-architectures/15-people-and-processes/) |
| Автор советует облако, по возможности `PaaS`, и одного облачного провайдера | [16. Технологии](/book-summaries/engineering/deciphering-data-architectures/16-technologies/) |

## Как читать

- **Новичок.** Начните с глав 1 и 2: они дают общую картину. Потом читайте главы 4 и 5 о хранилище и `data lake`, а после них главу 10 о `MDW`, которая их соединяет.
- **Analytics engineer.** Вам ближе всего главы 6, 8 и 9 о `data mart`, моделировании и загрузке. Глава 12 объяснит, как `Delta Lake` меняет работу с моделями в озере.
- **Data engineer.** Читайте вторую и третью части целиком, то есть главы 4–14. Глава 16 поможет сравнить облачные сервисы и открытый код.
- **Руководитель.** Начните с глав 2 и 3, чтобы понять варианты и знать, как провести первую встречу. Потом прочитайте главы 14 и 15: о цене `data mesh` и о причинах провала проектов.

## Разбор по главам

| Глава | На какой вопрос отвечает |
|---|---|
| [1. Big data](/book-summaries/engineering/deciphering-data-architectures/01-big-data/) | Что такое `big data`, какие у неё шесть V и зачем компании архитектура данных |
| [2. Типы архитектур данных](/book-summaries/engineering/deciphering-data-architectures/02-types-of-architectures/) | Какие архитектуры бывают и почему одна сменяла другую |
| [3. Architecture design session](/book-summaries/engineering/deciphering-data-architectures/03-architecture-design-session/) | Как подготовить и провести встречу, на которой рождается архитектура |
| [4. Реляционное хранилище данных](/book-summaries/engineering/deciphering-data-architectures/04-relational-data-warehouse/) | Зачем нужно хранилище, как его строят и почему озёра его не заменили |
| [5. Data lake](/book-summaries/engineering/deciphering-data-architectures/05-data-lake/) | Чем `data lake` отличается от хранилища и как разбить его на слои и папки |
| [6. Хранение данных и процессы](/book-summaries/engineering/deciphering-data-architectures/06-storage-solutions/) | Когда нужны `data mart`, `ODS`, `data hub`, `MDM`, виртуализация и каталог данных |
| [7. Подходы к проектированию](/book-summaries/engineering/deciphering-data-architectures/07-approaches-to-design/) | Чем различаются `OLTP` и `OLAP`, `SMP` и `MPP`, `lambda` и `kappa`, и как их выбрать |
| [8. Подходы к моделированию данных](/book-summaries/engineering/deciphering-data-architectures/08-data-modeling/) | Какую модель данных выбрать и чем отличаются подходы Inmon и Kimball |
| [9. Подходы к загрузке данных](/book-summaries/engineering/deciphering-data-architectures/09-data-ingestion/) | Как выбрать между `ETL` и `ELT`, `batch` и `real-time` и зачем нужен `data governance` |
| [10. Modern data warehouse](/book-summaries/engineering/deciphering-data-architectures/10-modern-data-warehouse/) | Как `data lake` и хранилище работают вместе и как к этому прийти |
| [11. Data fabric](/book-summaries/engineering/deciphering-data-architectures/11-data-fabric/) | Что `data fabric` добавляет к `MDW` и когда это нужно |
| [12. Data lakehouse](/book-summaries/engineering/deciphering-data-architectures/12-data-lakehouse/) | Как `Delta Lake` позволяет обойтись без отдельного хранилища и какая у этого цена |
| [13. Основы data mesh](/book-summaries/engineering/deciphering-data-architectures/13-data-mesh-foundation/) | На каких четырёх принципах стоит `data mesh` и чем он отличается от централизованных архитектур |
| [14. Нужен ли вам data mesh](/book-summaries/engineering/deciphering-data-architectures/14-should-you-adopt-data-mesh/) | Какие мифы и риски есть у `data mesh` и кому он действительно подходит |
| [15. Люди и процессы](/book-summaries/engineering/deciphering-data-architectures/15-people-and-processes/) | Какие роли нужны в команде данных и почему проекты проваливаются |
| [16. Технологии](/book-summaries/engineering/deciphering-data-architectures/16-technologies/) | Как выбрать между открытым кодом, своими серверами и облаком, а также между одним и несколькими провайдерами |
