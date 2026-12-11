---
title: "Data Engineering Best Practices — конспект книги"
head:
  - tag: title
    content: "Data Engineering Best Practices: конспект | Инжиниринг Данных"
description: "Подробный конспект книги Шиллера и Ларошеля на русском: архитектура данных, зоны, data factory, тесты, эксплуатация, доставка данных, MLOps. 18 глав."
author: "Richard J. Schiller, David Larochelle"
about: "Практики построения системы данных: зоны и `data factory`, три уровня архитектуры, разработка, тесты, эксплуатация, доставка данных, пересчёты, MLOps и `knowledge graph`. 18 глав"
sidebar:
  order: 0
  label: "Обзор книги"
tags:
  - books
  - architecture
  - dataops
  - data-quality
---

**Data Engineering Best Practices: Architect robust and cost-effective data solutions in the cloud era** — книга Ричарда Шиллера (Richard J. Schiller) и Дэвида Ларошеля (David Larochelle), вышла в Packt в 2024 году. Книга собирает практики, по которым строят систему данных в облаке так, чтобы она была надёжной и не слишком дорогой. В ней 18 глав: от постановки бизнес-задачи через три уровня архитектуры к разработке, эксплуатации, доставке данных и машинному обучению.

> Это подробный пересказ на русском, а не перевод. За полным текстом идите в оригинал.

📥 [Скачать конспект в EPUB](/downloads/data-engineering-best-practices.epub) — для телефона и электронной книги.

![Карта книги: 18 глав в пяти группах — зачем и с чего начать, архитектура, разработка и эксплуатация, работа с данными, итоги и примеры](/assets/data-engineering-best-practices/ch00-book-map.png)

Читайте карту по колонкам слева направо. Сначала авторы объясняют, зачем нужна система данных и что мешает её построить. Потом они идут сверху вниз по архитектуре, а затем переходят к тому, как систему разрабатывают, тестируют и держат в работе. В конце они разбирают сами данные, от сервисов до ML, и подводят итоги. Группы на карте наши, в книге их нет.

## О чём книга простыми словами

Платформы данных меняются каждые несколько лет, и вместе с ними меняются модные паттерны: `data warehouse`, `data lake`, `lakehouse`, `data mesh`. Компания покупает новые инструменты, но данные от этого не становятся надёжнее. Авторы видят причину в том, что данные хранят без смысла и контекста, поэтому через год никто не может сказать, что значит поле и откуда оно взялось.

Поэтому книга предлагает смотреть на систему данных как на завод, `data factory`. Данные проходят по зонам (`raw`, `bronze`, `silver`, `gold`, зона потребления), и на каждой границе их проверяют. У каждого набора данных есть владелец, `data contract`, метаданные и `lineage`. Архитектуру описывают на трёх уровнях: концептуальном для бизнеса, логическом для инженеров и физическом для эксплуатации.

Вторая половина книги говорит о том, как держать такой завод в работе. В ней разобраны практики разработки ПО, свой манифест `Agile`, `shift-left testing`, `SLA` и наблюдаемость. Кроме того, авторы описывают сервисы данных с безопасностью с первого дня, доставку данных потребителю, пересчёты истории и `pipeline` машинного обучения. В конце они делают вывод: работа дата-инженера смещается от перемещения данных к инженерии знаний, где нужны `knowledge graph` и `RAG`.

## Что нужно знать заранее

- **Как данные попадают в отчёты:** источник, загрузка, хранилище, дашборд. Обзор есть на страницах [ETL](/processing/etl/) и [хранилища данных](/processing/dw/).
- **Что такое качество данных** и зачем его проверять. См. [Качество данных](/processing/data-quality/).
- **Основы облака:** хранилище, управляемые сервисы, оплата за ресурсы. См. [Облачные вычисления](/tools/cloud/).
- **Основы DevOps:** `CI/CD`, среды, выпуск версий. См. [DevOps](/tools/devops/).
- Для глав с практикой нужны базовый SQL и Python. Код запускается в DuckDB и pandas.

## Зачем читать

- Чтобы увидеть систему данных целиком: от бизнес-задачи и архитектуры до эксплуатации и ML.
- Чтобы получить готовые списки практик: 15 принципов архитектуры, 15 практик разработки (`SBP`) и 15 практик сервисов данных.
- Чтобы научиться описывать архитектуру на трёх уровнях и объяснять её бизнесу на одной странице.
- Чтобы понять, как зоны, `data contract`, `lineage` и метаданные сохраняют смысл данных.
- Чтобы разобраться с задачами, о которых редко пишут: пропуски, пересчёты истории, календари, неаддитивные меры.
- Чтобы подготовиться к роли инженера знаний: `knowledge graph`, `RAG` и `LLM` поверх данных.

## Как устроена книга

Деления на части в книге нет. Для удобства мы собрали главы в пять групп.

| Группа | Главы | О чём |
|---|---|---|
| Зачем и с чего начать | 1–3 | Бизнес-задача, три вызова дата-инженера, видение, миссия и паттерны |
| Архитектура | 4–7 | 15 принципов, затем концептуальный, логический и физический уровни |
| Разработка и эксплуатация | 8–11 | Практики разработки ПО, `Agile`, тестирование, эксплуатация и наблюдаемость |
| Работа с данными | 12–16 | Сервисы данных, профилирование и метаданные, доставка, меры и пересчёты, ML |
| Итоги и примеры | 17–18 | Люди, процессы и доверие, потом `knowledge graph`, `Graph-of-Thoughts` и примеры из практики |

Группы идут одна за другой. Первая объясняет, зачем строить систему, и задаёт принципы. Из принципов вырастает архитектура, причём каждый уровень опирается на предыдущий. Третья группа показывает, как эту архитектуру реализовать и держать в работе. Четвёртая применяет всё это к самим данным, а пятая собирает выводы и смотрит в будущее.

## Главные идеи

| Идея | Глава |
|---|---|
| Данные без смысла, происхождения и времени превращаются в «ложные факты» | [1](/book-summaries/engineering/data-engineering-best-practices/01-business-problem/) |
| Платформы меняются быстро, поэтому самые тяжёлые решения принимают заранее, а не покупают всё подряд | [2](/book-summaries/engineering/data-engineering-best-practices/02-background-challenges/) |
| Система начинается с видения, миссии и принципов, а не с технологий | [3](/book-summaries/engineering/data-engineering-best-practices/03-it-vision-and-mission/) |
| В центре архитектуры стоит путь данных через зоны, а не `data lake` | [4](/book-summaries/engineering/data-engineering-best-practices/04-architecture-principles/) |
| Концептуальная архитектура помещается на одной странице и нужна бизнесу | [5](/book-summaries/engineering/data-engineering-best-practices/05-conceptual-architecture/) |
| На логическом уровне выбирают инструменты и правила движения данных, и ошибки здесь дороже всего | [6](/book-summaries/engineering/data-engineering-best-practices/06-logical-architecture/) |
| Физическую архитектуру держат актуальной всю жизнь системы, иначе эксплуатация не выполнит `SLA` | [7](/book-summaries/engineering/data-engineering-best-practices/07-physical-architecture/) |
| Данные строят по правилам хорошего софта: 15 практик `SBP` работают вместе | [8](/book-summaries/engineering/data-engineering-best-practices/08-software-engineering/) |
| Готовый `Agile` не работает: компания пишет свой манифест | [9](/book-summaries/engineering/data-engineering-best-practices/09-agile-sdlc/) |
| Тесты переносят в начало проекта и проверяют не только код, но и данные | [10](/book-summaries/engineering/data-engineering-best-practices/10-quality-testing/) |
| `SLA`, `data contract`, ворота в `CI/CD` и наблюдаемость закладывают в архитектуру заранее | [11](/book-summaries/engineering/data-engineering-best-practices/11-it-operations/) |
| Безопасность и приватность закладывают с первого дня, а не латают потом | [12](/book-summaries/engineering/data-engineering-best-practices/12-data-services/) |
| Пропуски, исправления, календари и метаданные — часть архитектуры, а не работа `data scientist` | [13](/book-summaries/engineering/data-engineering-best-practices/13-management/) |
| Доставка — это синхронная копия у потребителя, а в будущем алгоритм идёт к данным | [14](/book-summaries/engineering/data-engineering-best-practices/14-data-delivery/) |
| Неаддитивные меры нельзя складывать, а пересчёты ведут через `lineage` | [15](/book-summaries/engineering/data-engineering-best-practices/15-measures-and-restatements/) |
| ML-модель — последний отрезок `pipeline`, её можно воспроизвести, проверить и откатить | [16](/book-summaries/engineering/data-engineering-best-practices/16-ml-pipelines/) |
| Успех держится на людях, процессах и доверии к данным | [17](/book-summaries/engineering/data-engineering-best-practices/17-putting-it-all-together/) |
| Для `RAG` и `LLM` нужен `knowledge graph`, а дата-инженер становится инженером знаний | [18](/book-summaries/engineering/data-engineering-best-practices/18-appendix-and-use-cases/) |

## Как читать

- **Новичок.** Начните с глав 1, 4 и 5: они дают словарь книги, то есть зоны, `data factory` и три уровня архитектуры. Потом читайте главы 10 и 14, потому что тесты и доставку данных вы встретите в работе сразу.
- **Analytics engineer.** Вам ближе всего главы 13 и 15: пропуски, календари, метаданные, неаддитивные меры и пересчёты. Добавьте главу 10 о тестах данных.
- **Data engineer.** Читайте главы 4–8 и 10–14 подряд. Это ядро книги: архитектура, практики разработки, эксплуатация, сервисы и доставка данных. Глава 16 полезна, если вы готовите данные для ML.
- **Руководитель.** Достаточно глав 2, 3, 5, 9 и 17. В них описаны выбор платформы, видение и миссия, разговор с бизнесом, процесс `Agile` и то, как построить доверие к данным.

## Как работать с практикой

В книге почти нет кода, поэтому примеры на наших страницах свои. Они показывают идеи глав на маленьких данных. В главах 4 и 5 это профилирование, неизменяемый `raw` и путь набора через зоны. В главах 10 и 11 — тесты данных, `data probe` и обработка ошибок. В главах 15 и 16 — меры, пересчёты, порог решения модели и `smoke test`. В главах 10 и 15 есть задачи на DuckDB.

Скрипты лежат в `scripts/de-best-practices-code/`. Они работают на Python 3.12, DuckDB 1.4.3 и pandas 3.1.2, а команды для запуска есть в `README.md` этой папки.

## Разбор по главам

| Глава | О чём |
|---|---|
| [1. Постановка бизнес-задачи](/book-summaries/engineering/data-engineering-best-practices/01-business-problem/) | Почему данным нужен контекст и как выглядят зоны и `DataOps` |
| [2. Три вызова на пути дата-инженера](/book-summaries/engineering/data-engineering-best-practices/02-background-challenges/) | Что мешает: быстрые смены платформ, стоимость решений и мода на паттерны хранения |
| [3. Видение и миссия IT](/book-summaries/engineering/data-engineering-best-practices/03-it-vision-and-mission/) | Как от видения и миссии перейти к принципам и паттернам |
| [4. Принципы архитектуры](/book-summaries/engineering/data-engineering-best-practices/04-architecture-principles/) | 15 принципов: данные как продукт, зоны, неизменяемый `raw`, `data mesh` |
| [5. Концептуальная архитектура](/book-summaries/engineering/data-engineering-best-practices/05-conceptual-architecture/) | Как показать бизнесу `capabilities` системы на одной странице |
| [6. Логическая архитектура](/book-summaries/engineering/data-engineering-best-practices/06-logical-architecture/) | Как превратить `capabilities` в функции, выбрать инструменты и модель затрат |
| [7. Физическая архитектура](/book-summaries/engineering/data-engineering-best-practices/07-physical-architecture/) | Что реально развёрнуто: среды, процессы `ITIL` и роли людей |
| [8. Практики разработки ПО](/book-summaries/engineering/data-engineering-best-practices/08-software-engineering/) | 15 практик `SBP`: итерации, ранние тесты, автоматический выпуск, конфигурация |
| [9. Agile и жизненный цикл разработки](/book-summaries/engineering/data-engineering-best-practices/09-agile-sdlc/) | Как написать свой манифест `Agile` и перейти к `Lean`, что такое `POC`, `MVP`, `OKR` |
| [10. Тестирование качества](/book-summaries/engineering/data-engineering-best-practices/10-quality-testing/) | Как снизить цену тестов: `shift-left testing`, уровни тестов, профилирование данных |
| [11. Эксплуатация IT-сервисов](/book-summaries/engineering/data-engineering-best-practices/11-it-operations/) | Как держать систему в production: `SLA`, наблюдаемость, обработка ошибок, модели выпуска |
| [12. Сервисы данных](/book-summaries/engineering/data-engineering-best-practices/12-data-services/) | Кто и как получает данные: безопасность, приватность, выбор инструментов, 15 практик |
| [13. Профилирование данных и метаданные](/book-summaries/engineering/data-engineering-best-practices/13-management/) | Как закрывать пропуски, переживать исправления, учитывать календарь и вести `semantic layer` |
| [14. Доставка данных](/book-summaries/engineering/data-engineering-best-practices/14-data-delivery/) | Как держать копию потребителя синхронной и когда алгоритм идёт к данным |
| [15. Меры, расчёты, пересчёты и data science](/book-summaries/engineering/data-engineering-best-practices/15-measures-and-restatements/) | Как считать неаддитивные меры, вести пересчёты и вывести идею сайентиста в production |
| [16. Pipeline машинного обучения](/book-summaries/engineering/data-engineering-best-practices/16-ml-pipelines/) | Цикл `MLOps`, обучающие данные, проверки модели и `RAG` |
| [17. Итоги: всё вместе](/book-summaries/engineering/data-engineering-best-practices/17-putting-it-all-together/) | Люди, процессы и доверие к данным, путь к инженерии знаний |
| [18. Приложение: примеры из практики](/book-summaries/engineering/data-engineering-best-practices/18-appendix-and-use-cases/) | Зачем `RAG` нужен `knowledge graph`: `Graph-of-Thoughts`, Stardog Voicebox, Elsevier и Dataminr |
