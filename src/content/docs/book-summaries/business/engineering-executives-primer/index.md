---
title: "The Engineering Executive's Primer — конспект книги"
head:
  - tag: title
    content: "Engineering Executive's Primer Ларсона: конспект | Инжиниринг Данных"
description: "Конспект книги The Engineering Executive's Primer Уилла Ларсона на русском. Как стать CTO или VP of engineering: стратегия, планирование, найм, оценка, команда."
author: "Will Larson"
about: "Как работать `CTO` или `VP of engineering`: получение роли, первые 90 дней, стратегия, планирование, найм, оценка, команда руководителей и уход"
sidebar:
  order: 0
  label: "Обзор книги"
tags:
  - books
  - career
  - leadership
---

<!-- ru-proofread:ignore-line -->
**The Engineering Executive's Primer: Impactful Technical Leadership** — книга Уилла Ларсона (Will Larson), вышла в издательстве O'Reilly в 2024 году. Ларсон — `CTO` в Carta, до этого он руководил инженерией в Stripe, Uber и Calm. Эта книга — его практическое руководство для `engineering executive`, то есть для человека, который отвечает за всю инженерию компании. Она объясняет, как получить такую роль, как работать в ней и как из неё уйти. В книге 24 главы, и в нашем конспекте каждой главе соответствует одна страница.

> Это подробный пересказ на русском, а не перевод. За полным текстом идите в оригинал.

📥 [Скачать конспект в EPUB](/downloads/engineering-executives-primer.epub) — для телефона и электронной книги.

![Карта книги: 24 главы в шести группах — вход в роль, стратегия и план, ваша работа, люди вокруг вас, как работает организация, выход из роли](/assets/engineering-executives-primer/ch00-book-map.png)

## О чём книга простыми словами

Когда инженер становится `CTO` или `VP of engineering`, правила его работы резко меняются. Раньше у него был руководитель из той же области, который подсказывал, что важно. Теперь его руководитель — CEO, а коллеги — руководители продукта, финансов и продаж. Никто из них не объяснит, как писать `engineering strategy`, как планировать бюджет инженерии или как устроить `calibration`. Поэтому многие новые руководители учатся на своих ошибках, а некоторые теряют роль в первый же год.

Ларсон собрал в книге то, что сам хотел бы знать при первом назначении. Под руководителем он понимает того, кто отвечает за инженерию перед всей компанией, а не любого человека с должностью Vice President. Главная модель книги такая: `engineering executive` работает не внутри инженерии, а на стыке инженерии и бизнеса. Поэтому он пишет стратегию и правила, строит системы найма, оценки и `onboarding`, а потом проверяет, как они работают. Для такой проверки Ларсон вводит идею `inspected trust`: команде доверяют, но смотрят на данные сами.

Автор пишет, что книгу можно читать двумя способами. Новому руководителю лучше прочитать её целиком, чтобы увидеть всю роль. А тот, кто уже работает в роли, может открыть нужную главу, когда встретит конкретную проблему: главы связаны, но каждая понятна сама по себе.

## Что нужно знать заранее

- Как устроена инженерная организация: команды, `engineering manager`, Staff-инженеры, `spec review`, `incident review`. Опыт руководства помогает, но не обязателен.
- Чем отличаются менеджерская и техническая линии роста: см. [карьерные треки](/career/career-tracks/) и [Staff и Principal](/career/staff-principal/).
<!-- ru-proofread:ignore-line -->
- Полезно, но не обязательно: конспекты [The Manager's Path](/book-summaries/business/managers-path/) Камиллы Фурнье и [Staff Engineer](/book-summaries/business/staff-engineer/) того же автора.

## Зачем читать

- **Понять роль заранее.** Вы узнаете, чем `CTO` и `VP of engineering` заняты каждый день и чем их работа отличается от работы `manager of managers`.
- **Готовые процессы.** В книге есть рабочие схемы для планирования, найма, `onboarding`, `performance review` и компенсаций.
- **Стратегия на бумаге.** Глава 3 показывает, как записать `engineering strategy` из трёх частей и не застрять в спорах.
- **Отношения наверху.** Вы узнаете, как работать с CEO, коллегами-руководителями и своей командой руководителей.
- **Полезно и не руководителю.** Data engineer или техлид лучше понимает решения руководства, если знает, как планируют бюджет и почему меняют процессы.

## Как устроена книга

В книге нет частей: 24 главы идут подряд. Чтобы было легче ориентироваться, мы разделили их на шесть групп. Это наше деление, а не авторское.

<!-- ru-proofread:ignore-start -->
| Группа | Главы | О чём |
|---|---|---|
| Вход в роль | 1–2 | Как найти и получить роль, что делать в первые 90 дней |
| Стратегия и план | 3–7 | Стратегия, планирование, ценности, метрики, слияния и поглощения |
| Ваша работа | 8–12 | Стили лидерства, приоритеты и энергия, встречи, коммуникации, престиж |
| Люди вокруг вас | 13–16 | CEO и коллеги, команда руководителей, сеть контактов, `onboarding` коллег |
| Как работает организация | 17–23 | `Inspected trust`, стандарты, процессы, найм, `onboarding`, оценка, опросы |
| Выход из роли | 24 | Когда и как уходить |
| Приложения A–E | — | Не пересказаны: список материалов, интервью с руководителями, чтение P&L, инженерные хабы, пример стратегии Stripe |
<!-- ru-proofread:ignore-end -->

Группы идут в порядке пути руководителя. Сначала он получает роль и в первые месяцы изучает компанию. Затем пишет стратегию и план, а потом настраивает свою работу и отношения с людьми вокруг. Главы 17–23 описывают системы, на которых держится организация: процессы, найм, оценку, опросы. Последняя глава закрывает путь и объясняет, как уйти, не навредив команде.

Пять приложений мы не пересказывали. В них список книг и статей, вопросы для собеседования с руководителем инженерии и разбор отчёта о прибылях и убытках (P&L). Ещё там есть советы по открытию инженерных хабов в других городах, а последнее приложение — обезличенная `engineering strategy` Stripe 2019 года как пример к главе 3. Предисловие и послесловие тоже не вошли: новых идей в них нет.

## Главные идеи

| Идея | Глава |
|---|---|
| Поиск executive-роли хаотичен, поэтому решают сеть контактов и готовность отказаться | [Глава 1](/book-summaries/business/engineering-executives-primer/01-getting-the-job/) |
| В первые 90 дней учитесь и стройте доверие, а меняйте не больше одного-двух процессов | [Глава 2](/book-summaries/business/engineering-executives-primer/02-first-90-days/) |
| Стратегия — это `diagnosis`, `guiding policies` и `coherent actions`, и её достаточно записать | [Глава 3](/book-summaries/business/engineering-executives-primer/03-engineering-strategy/) |
| Планирование идёт в три шага: финансовый план, распределение ресурсов, `roadmap` | [Глава 4](/book-summaries/business/engineering-executives-primer/04-how-to-plan/) |
| Начинайте с метрик для себя, а отчёты для других собирайте из них | [Глава 6](/book-summaries/business/engineering-executives-primer/06-measuring-engineering/) |
| Нужны три стиля решений: `policy`, `consensus` и `conviction` | [Глава 8](/book-summaries/business/engineering-executives-primer/08-leadership-styles/) |
| CEO, коллеги и инженеры видят одну проблему по-разному, и руководитель собирает версии вместе | [Глава 13](/book-summaries/business/engineering-executives-primer/13-working-with-ceo-peers/) |
| Доверяйте команде, но проверяйте сами: это `inspected trust` | [Глава 17](/book-summaries/business/engineering-executives-primer/17-inspected-trust/) |
| Процесс — это обмен качества на накладные расходы, и по умолчанию хватает паттерна `Baseline` | [Глава 19](/book-summaries/business/engineering-executives-primer/19-engineering-processes/) |
| Руководитель не проводит собеседования сам, а строит и чинит систему найма | [Глава 20](/book-summaries/business/engineering-executives-primer/20-hiring/) |
| Уход начинается за годы до решения: растите команду, которая справится без вас | [Глава 24](/book-summaries/business/engineering-executives-primer/24-leaving-the-job/) |

## Как читать

- **Новичок.** Начните с глав 1 и 2: они показывают роль целиком. Затем прочитайте главу 17, потому что идея `inspected trust` встречается во многих других главах.
- **Analytics engineer.** Главы 6 и 23 о метриках инженерии и опросах о культуре: в них много работы с данными. Затем глава 4, чтобы понимать, откуда берутся бюджеты и `headcount`.
- **Data engineer.** Главы 3 и 19: как пишут `engineering strategy` и кто ведёт процессы. Глава 7 пригодится, если ваша компания покупает другие компании и их данные.
- **Руководитель.** Читайте подряд. Если времени мало, возьмите главы 2, 3, 13, 14 и 17: первые месяцы, стратегия, отношения наверху, своя команда и проверка работы.
- **Тот, кто ищет роль.** Главы 1, 15 и 24: как найти роль, как растить сеть контактов и как уйти, когда придёт время.

## Разбор по главам

| Глава | О чём |
|---|---|
| [1. Как получить работу](/book-summaries/business/engineering-executives-primer/01-getting-the-job/) | Как найти executive-роль, пройти собеседования, обсудить контракт и решить, брать ли её |
| [2. Первые 90 дней](/book-summaries/business/engineering-executives-primer/02-first-90-days/) | Что изучить первым, как строить доверие и какие изменения можно делать сразу |
| [3. Engineering strategy](/book-summaries/business/engineering-executives-primer/03-engineering-strategy/) | Из чего состоит стратегия инженерии и как её написать |
| [4. Как планировать](/book-summaries/business/engineering-executives-primer/04-how-to-plan/) | Как пройти три шага планирования и каких ловушек избегать |
| [5. Ценности организации](/book-summaries/business/engineering-executives-primer/05-org-values/) | Какие ценности полезны, чем они отличаются от стратегии и когда их объявлять |
| [6. Измерение инженерной организации](/book-summaries/business/engineering-executives-primer/06-measuring-engineering/) | Что измерять для себя, для CEO и коллег и в каком порядке внедрять метрики |
| [7. Слияния и поглощения](/book-summaries/business/engineering-executives-primer/07-mergers-acquisitions/) | Как инженерия оценивает сделку и готовит `integration plan` |
| [8. Стили лидерства](/book-summaries/business/engineering-executives-primer/08-leadership-styles/) | Когда решать через `policy`, `consensus` или `conviction` и где граница с микроменеджментом |
| [9. Приоритеты и энергия](/book-summaries/business/engineering-executives-primer/09-priorities-energy/) | Как совместить пользу для компании и свою энергию, чтобы не выгореть |
| [10. Встречи в инженерной организации](/book-summaries/business/engineering-executives-primer/10-meetings/) | Какие шесть встреч задают ритм организации и как их вести |
| [11. Внутренние коммуникации](/book-summaries/business/engineering-executives-primer/11-internal-communications/) | Какие пять приёмов делают общение с организацией регулярным и понятным |
| [12. Престиж руководителя и организации](/book-summaries/business/engineering-executives-primer/12-prestige/) | Чем престиж отличается от бренда и как его создать несколькими материалами |
| [13. Работа с CEO, коллегами и инженерами](/book-summaries/business/engineering-executives-primer/13-working-with-ceo-peers/) | Почему новые руководители проваливаются и как собрать разные версии проблемы в одну |
| [14. Сплочение команды руководителей](/book-summaries/business/engineering-executives-primer/14-leadership-team/) | Как проверить состав своей команды руководителей и превратить её в команду |
| [15. Свой круг контактов](/book-summaries/business/engineering-executives-primer/15-network/) | Зачем руководителю сеть контактов и как её растить |
| [16. Onboarding коллег-руководителей](/book-summaries/business/engineering-executives-primer/16-onboarding-peers/) | Как помочь новому коллеге-руководителю войти в компанию |
| [17. Inspected trust](/book-summaries/business/engineering-executives-primer/17-inspected-trust/) | Почему одного доверия мало и какими инструментами проверять работу |
| [18. Калибровка стандартов](/book-summaries/business/engineering-executives-primer/18-calibrating-standards/) | Что делать, если ваши стандарты выше, чем готова поддержать компания |
| [19. Инженерные процессы](/book-summaries/business/engineering-executives-primer/19-engineering-processes/) | Кто ведёт процессы инженерии и когда менять паттерн |
| [20. Найм](/book-summaries/business/engineering-executives-primer/20-hiring/) | Из каких частей состоит система найма и когда её правила можно нарушить |
| [21. Onboarding инженеров](/book-summaries/business/engineering-executives-primer/21-engineering-onboarding/) | Как построить простую программу `onboarding` и не дать ей развалиться |
| [22. Оценка работы и компенсации](/book-summaries/business/engineering-executives-primer/22-performance-compensation/) | Как устроить `performance review`, `calibration`, повышения и компенсации |
| [23. Опросы о культуре](/book-summaries/business/engineering-executives-primer/23-culture-surveys/) | Как читать результаты опроса и превращать их в одно-два реальных дела |
| [24. Уход с работы](/book-summaries/business/engineering-executives-primer/24-leaving-the-job/) | Как решить, что пора уходить, и как уйти чисто |
