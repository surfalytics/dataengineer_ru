---
title: Конспекты лекций
head:
  - tag: title
    content: "Конспекты лекций Stanford и Harvard на русском | Инжиниринг Данных"
description: "Конспекты курсов Stanford и Harvard на русском: трансформер, LLM, AI-агенты, основы программирования, SQL и базы данных. Схемы, код и ответы."
sidebar:
  order: 1
  label: Обзор
tags:
  - lectures
---

Здесь собраны конспекты университетских курсов на русском: от устройства трансформера (`transformer`) и `LLM` (большие языковые модели) до основ программирования и баз данных. Каждый курс разбит по лекциям, и на каждую лекцию есть страница. Её можно прочитать без видео, но видео при этом остаётся под рукой: ссылки ведут к нужной минуте.

> Это собственные пересказы лекций, а не переводы. Видео, слайды и задания — на сайте каждого курса.

## Курсы

У курсов со статусом «скоро» пока есть только страница «О курсе», то есть описание и ссылки на видео.

| Раздел | Курс | О чём | Статус |
|---|---|---|---|
| AI и ML | [Stanford CME295: Transformers and Large Language Models](/lecture-summaries/ai/stanford-cme295/) | Как устроены трансформер и `LLM`: токены, внимание (`attention`), обучение, `RL` (обучение с подкреплением), `inference` (работа обученной модели), агенты (`agent`), оценка. 7 лекций | все 7 лекций |
| AI и ML | [Harvard CS50 AI: Introduction to Artificial Intelligence with Python](/lecture-summaries/ai/harvard-cs50-ai/) | Основы `AI` (искусственный интеллект) на Python: поиск, логика, вероятность, оптимизация, машинное обучение, нейросети и обработка языка. 7 лекций | все 7 лекций |
| AI и ML | [Stanford CS336: Language Modeling from Scratch](/lecture-summaries/ai/stanford-cs336/) | Как построить `LLM` с нуля: токенизатор (`tokenizer`), трансформер, GPU, данные, обучение. 18 лекций | скоро |
| AI и ML | [Stanford CS329Z: Engineering AI Agents](/lecture-summaries/ai/stanford-cs329z/) | Как строить AI-агентов: RAG, вызов инструментов (`tool calling`), MCP, DSPy, память, оценка. 12 лекций | скоро |
| AI и ML | [Stanford CS193T: Thinking with AI](/lecture-summaries/ai/stanford-cs193t/) | Как работать с AI без программирования: `prompt` (запрос к модели), источники, агенты, риски, цена. 8 лекций | скоро |
| Computer Science | [Harvard CS50x: Introduction to Computer Science](/lecture-summaries/cs/harvard-cs50x/) | Введение в информатику: Scratch, C, алгоритмы, память, Python, `SQL` (язык запросов к базам данных), веб, Flask и `AI`. 12 лекций | все 12 лекций |
| Computer Science | [Harvard CS50P: Introduction to Programming with Python](/lecture-summaries/cs/harvard-cs50p/) | Python для тех, кто знает основы: модульные тесты (`unit test`) и `pytest`, файлы и `CSV`, регулярные выражения (`regular expression`), классы (`class`) и генераторы (`generator`). 10 лекций | лекции 5–9 |
| Базы данных | [Harvard CS50 SQL: Introduction to Databases with SQL](/lecture-summaries/data/harvard-cs50-sql/) | Базы данных (`database`) и `SQL`: запросы (`query`), соединение таблиц (`JOIN`), схема (`schema`) и нормализация (`normalization`), индексы (`index`), транзакции (`transaction`), репликация (`replication`). Примеры на DuckDB и Python. 7 лекций | все 7 лекций |
| Базы данных | [Stanford Databases: Modeling and Theory](/lecture-summaries/data/stanford-databases-modeling/) | Теория под `SQL`: реляционная алгебра (`relational algebra`), функциональные зависимости (`functional dependency`), `BCNF` (нормальная форма Бойса — Кодда) и `4NF`, моделирование на `UML`. Примеры на DuckDB и Python. 9 лекций | все 9 лекций |

## Как устроен конспект

- **Обзор курса:** о чём курс, что знать заранее, карта лекций и главные идеи.
- **Страница лекции:** главная мысль, разбор по темам в порядке лекции и ссылки ▶ на нужную минуту видео.
- **Схемы:** наши собственные схемы для сложных механизмов, например внимания, с подписями на русском.
- **Практика:** небольшие задачи на Python, C или `SQL` с решениями. Код запускается на обычном компьютере.
- **Вопросы для самопроверки:** у каждого вопроса есть короткий ответ под спойлером.
