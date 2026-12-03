---
title: "Stanford Databases, лекция 7: Ограничения BCNF и 4NF"
head:
  - tag: title
    content: "Ограничения BCNF и 4NF: когда нормализация вредит | Инжиниринг Данных"
description: "Конспект лекции 7 курса Databases: Modeling and Theory (Stanford) на русском: потеря зависимостей, порядок декомпозиции, денормализация, лишние отношения."
sidebar:
  order: 7
  label: "7. Ограничения BCNF и 4NF"
tags:
  - lectures
  - databases
---

**Главная мысль:** нормальная форма (`normal form`) — это инструмент, а не цель. Схема (`schema`) в `BCNF` (нормальная форма Бойса — Кодда) или `4NF` (четвёртая нормальная форма) бывает неудобной. После декомпозиции (`decomposition`) проверка зависимости может требовать соединения, запросы могут собирать все части заново, а отношений (`relation`) может стать слишком много. Проверяйте форму, но смотрите и на запросы.

🎬 [Видео лекции](https://www.youtube.com/watch?v=mYEc-5-C4bo) (12 мин) · Лектор: Дженнифер Видом (Jennifer Widom)

## О чём лекция

В [предыдущей лекции](/lecture-summaries/data/stanford-databases-modeling/06-multivalued-dependencies/) мы закончили теорию нормальных форм. Напомним два правила и связь между ними:

- `BCNF`: у каждой нетривиальной функциональной зависимости (`functional dependency`) левая часть содержит ключ (`key`).
- `4NF`: то же правило для многозначных зависимостей (`multivalued dependency`).
- Каждая функциональная зависимость — это и многозначная зависимость. Поэтому `4NF` сильнее `BCNF`: что в `4NF`, то и в `BCNF`.

Лекция показывает три ограничения: зависимость, которую нельзя проверить без соединения, запросы, которым нужны все данные сразу, и слишком мелкое разбиение. Примеры — из базы заявок в колледжи.

![Три ограничения BCNF и 4NF и что с ними делать: 3NF, денормализация, слияние отношений](/assets/stanford-databases-modeling/lec07-overview.png)

Рисунок читается сверху вниз: у схемы, которая формально в норме, три проблемы, и у каждой есть свой выход.

## Ограничение 1: зависимость не проверить без соединения

▶ [00:00](https://youtu.be/mYEc-5-C4bo?t=0)

**Пример.** Отношение (`relation`) `Apply(ssn, college, apply_date, major)` — заявка студента в колледж. Два правила:

- Студент подаёт в колледж одну заявку: на одну дату и одну специальность.
- У колледжей даты приёма не пересекаются. Лектор называет это условие искусственным: оно нужно только для примера.

Отсюда две зависимости:

- `ssn, college → apply_date, major`
- `apply_date → college` (одна дата — один колледж)

Лектор называет ключом пару `ssn, college`. Но из второй зависимости следует, что ключом служит и пара `ssn, apply_date`.

**Что делает `BCNF`.** Зависимость `apply_date → college` нарушает `BCNF`: слева не ключ. Декомпозиция даёт два отношения: `college_dates(apply_date, college)` и `applications(ssn, apply_date, major)`. Оба в `BCNF`.

**В чём проблема.** Заявка студента и колледж теперь лежат в разных отношениях. Правило «одна заявка в колледж» (`ssn, college → apply_date`) нельзя записать ни в одном из них. Чтобы его проверить, надо соединить обе части. Значит, декомпозиция не сохранила зависимость. Нужное свойство называют сохранением зависимостей (`dependency preservation`). Декомпозиция в `BCNF` идёт без потерь (`lossless join`): соединение частей возвращает исходные строки. Но она не гарантирует сохранение зависимостей.

![Apply до и после декомпозиции: зависимость SC → D нельзя проверить внутри одной части](/assets/stanford-databases-modeling/lec07-apply-split.png)

Слева исходное отношение, справа две части. Пунктир показывает, что правило видно только при соединении частей.

Проверим на данных. В одном отношении ограничение `UNIQUE (ssn, college)` само отклоняет вторую заявку. В двух отношениях принимаются обе.

```python
# Пример 1: зависимость SC -> D работает в одном отношении и пропадает в двух
import duckdb

con = duckdb.connect()

# Одно отношение: UNIQUE (ssn, college) хранит правило «одна заявка в колледж»
con.execute("""
    CREATE TABLE apply (ssn INT, college TEXT, apply_date DATE, major TEXT,
                        UNIQUE (ssn, college))""")
con.execute("INSERT INTO apply VALUES (1, 'Stanford', '2027-01-05', 'CS')")
try:
    con.execute("INSERT INTO apply VALUES (1, 'Stanford', '2027-01-12', 'EE')")
except duckdb.ConstraintException:
    print("apply: вторая заявка в Stanford отклонена")

# Два отношения после декомпозиции по D -> C. Правило SC -> D негде записать.
con.execute("CREATE TABLE college_dates (apply_date DATE PRIMARY KEY, college TEXT)")
con.execute("""CREATE TABLE applications (ssn INT, apply_date DATE, major TEXT,
                                         PRIMARY KEY (ssn, apply_date))""")
con.execute("""INSERT INTO college_dates VALUES
    ('2027-01-05', 'Stanford'), ('2027-01-12', 'Stanford'), ('2027-01-08', 'MIT')""")
con.execute("""INSERT INTO applications VALUES
    (1, '2027-01-05', 'CS'), (1, '2027-01-12', 'EE'), (2, '2027-01-08', 'CS')""")
print("после декомпозиции: обе заявки студента 1 приняты")

# Нарушение видно только после соединения
rows = con.execute("""
    SELECT a.ssn, c.college, count(*) AS n
    FROM applications a JOIN college_dates c USING (apply_date)
    GROUP BY a.ssn, c.college HAVING count(*) > 1""").fetchall()
print("нарушение SC -> D:", rows)
```

```text
apply: вторая заявка в Stanford отклонена
после декомпозиции: обе заявки студента 1 приняты
нарушение SC -> D: [(1, 'Stanford', 2)]
```

### Третья нормальная форма

▶ [03:06](https://youtu.be/mYEc-5-C4bo?t=186)

`3NF` (третья нормальная форма) мягче `BCNF`. Лектор не даёт определения, отсылает к материалам курса. Важно одно: `3NF` оставляет `Apply` как есть, без декомпозиции. Формы вложены: всё из `4NF` лежит в `BCNF`, всё из `BCNF` лежит в `3NF`, но не наоборот.

![Вложенные нормальные формы: 4NF внутри BCNF внутри 3NF, Apply только в 3NF](/assets/stanford-databases-modeling/lec07-normal-forms.png)

> **Пояснение:** по определению `3NF` зависимость `apply_date → college` допустима, потому что `college` входит в ключ `ssn, college`. Цена — избыточность (`redundancy`): колледж повторяется в каждой заявке.

## Ограничение 1, вторая часть: порядок декомпозиции

▶ [04:07](https://youtu.be/mYEc-5-C4bo?t=247)

**Пример.** Отношение `S(ssn, high_school, gpa, priority)`. Студент учился в нескольких школах, GPA у него один, а приоритет зависит от GPA. Зависимости: `ssn → gpa`, `gpa → priority` и, по транзитивности, `ssn → priority`. Ключ — `ssn, high_school`. Все три зависимости нарушают `BCNF`.

Лектор начинает с `ssn → priority`. Получается `(ssn, priority)` и `(ssn, high_school, gpa)`. Второе разбивается по `ssn → gpa` на `(ssn, gpa)` и `(ssn, high_school)`. Итог: три части, и зависимость `gpa → priority` потеряна. Чтобы её проверить, надо соединить `(ssn, priority)` и `(ssn, gpa)`.

**Урок:** результат зависит от того, с какой зависимости начать. Если начать с `gpa → priority`, потерь нет. Раньше лектор упоминал совет: начинать с самых больших зависимостей. В этом примере такой путь даёт две части, но с оговоркой (см. ниже).

Проверим скриптом. Он считает замыкание атрибутов (`attribute closure`), ищет нарушения `BCNF` и находит зависимости, которых нет внутри одной части. Буквы: `S` — `ssn`, `H` — школа, `G` — GPA, `P` — приоритет, для примера 1 `C` — college, `D` — дата, `M` — major.

```python
# Проверяем разбиение отношения: каждая часть в BCNF? все зависимости сохранены?
from itertools import combinations


def closure(attrs, fds):
    """Замыкание атрибутов: всё, что следует из attrs по зависимостям fds."""
    result = set(attrs)
    changed = True
    while changed:
        changed = False
        for left, right in fds:
            if set(left) <= result and not set(right) <= result:
                result |= set(right)
                changed = True
    return result


def first_violation(rel, fds):
    """Первая зависимость X -> Y внутри rel, где X не суперключ."""
    for n in range(1, len(rel)):
        for x in combinations(sorted(rel), n):
            inside = closure(x, fds) & set(rel)
            if inside > set(x) and inside != set(rel):
                return "".join(x) + " -> " + "".join(sorted(inside - set(x)))
    return None


def not_preserved(rels, fds):
    """Зависимости, которые нельзя проверить без соединения частей."""
    lost = []
    for left, right in fds:
        z = set(left)
        grown = True
        while grown:
            grown = False
            for r in rels:
                new = z | (closure(z & set(r), fds) & set(r))
                if new != z:
                    z, grown = new, True
        if not set(right) <= z:
            lost.append(left + " -> " + right)
    return lost


def report(title, rels, fds):
    bad = [first_violation(r, fds) for r in rels]
    bad = [b for b in bad if b]
    lost = not_preserved(rels, fds)
    print(title, [("".join(r)) for r in rels])
    print("  BCNF:", "да" if not bad else "нет, нарушение " + bad[0])
    print("  потеряны:", ", ".join(lost) if lost else "ничего")


if __name__ == "__main__":
    # Пример 1. S=ssn, C=college, D=date, M=major
    fds1 = [("SC", "DM"), ("D", "C")]
    print("Исходное SCDM, BCNF:", "да" if not first_violation("SCDM", fds1) else "нет, " + first_violation("SCDM", fds1))
    report("Пример 1:", ["DC", "SDM"], fds1)

    # Пример 2. S=ssn, H=школа, G=GPA, P=приоритет
    fds2 = [("S", "G"), ("G", "P"), ("S", "P")]
    report("Пример 2, порядок лектора:", ["SP", "SG", "SH"], fds2)
    report("Пример 2, начать с G -> P:", ["GP", "SG", "SH"], fds2)
    report("Пример 2, две части:", ["SGP", "SH"], fds2)
```

```text
Исходное SCDM, BCNF: нет, D -> C
Пример 1: ['DC', 'SDM']
  BCNF: да
  потеряны: SC -> DM
Пример 2, порядок лектора: ['SP', 'SG', 'SH']
  BCNF: да
  потеряны: G -> P
Пример 2, начать с G -> P: ['GP', 'SG', 'SH']
  BCNF: да
  потеряны: ничего
Пример 2, две части: ['SGP', 'SH']
  BCNF: нет, нарушение G -> P
  потеряны: ничего
```

![Две декомпозиции S: с S → P теряется G → P, с G → P все зависимости сохранены](/assets/stanford-databases-modeling/lec07-priority-orders.png)

Две колонки: один и тот же вход, разный порядок. Красный блок — потеря, жёлтый — всё проверяется на месте.

Лектор говорит, что есть вариант из двух отношений: начать с `ssn → gpa, priority`. Скрипт показывает, что тогда `(ssn, gpa, priority)` остаётся с зависимостью `gpa → priority`, где слева не ключ. Это `3NF`, не `BCNF`. Строго по `BCNF` ответ — три части с `(gpa, priority)`.

Общий вывод двух примеров: после декомпозиции в `BCNF` или `4NF` не все исходные зависимости обязательно проверяются на частях. Иногда для этого нужно соединение.

## Ограничение 2: запросы читают все атрибуты

▶ [06:22](https://youtu.be/mYEc-5-C4bo?t=382)

**Пример.** Отношение `Scores(ssn, name, sat, act)`. У студента может быть много результатов `SAT` и много `ACT`. Одна функциональная зависимость: `ssn → name`. Ключа нет.

Результаты `SAT` не зависят от результатов `ACT`. Это многозначная зависимость `ssn, name →→ sat`: для студента есть все пары `SAT × ACT`. Слева не ключ, значит, отношение нарушает `4NF`.

**Декомпозиция.**

1. По многозначной зависимости: `(ssn, name, sat)` и `(ssn, name, act)`.
2. Теперь `ssn → name` нарушает форму в обеих частях: слева не ключ. Режем дальше.
3. Итог: `(ssn, name)`, `(ssn, sat)`, `(ssn, act)`.

Схема в `4NF`, каждый факт хранится один раз. Выглядит правильно.

**Проблема в нагрузке.** Допустим, каждый запрос берёт `ssn` и возвращает имя и составной балл по всем `SAT` и `ACT`. Тогда каждый запрос соединяет все три отношения. Исходное отношение читалось бы за один проход, хоть и с повторами и большим размером. Такое отношение называют денормализованным (`denormalized relation`). Оно лучше, когда запросы почти всегда читают все атрибуты.

Сравним на данных: три студента, у каждого 4 результата `SAT` и 3 `ACT`.

```python
# Пример 3: нормализованные SAT и ACT против одной широкой таблицы
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE student AS SELECT * FROM (VALUES (1, 'Ann'), (2, 'Bob'), (3, 'Eva')) t(ssn, name)")
# У каждого студента 4 результата SAT и 3 результата ACT
con.execute("CREATE TABLE sat AS SELECT ssn, 1300 + 50 * ssn + 20 * i AS score FROM student, range(4) r(i)")
con.execute("CREATE TABLE act AS SELECT ssn, 24 + ssn + j AS score FROM student, range(3) r(j)")
# Денормализованное отношение: все пары SAT x ACT каждого студента
con.execute("""CREATE TABLE scores AS
    SELECT s.ssn, s.name, a.score AS sat, b.score AS act
    FROM student s JOIN sat a USING (ssn) JOIN act b USING (ssn)""")

def count(table):
    return con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]

print("строк в 3 нормализованных таблицах:", count("student") + count("sat") + count("act"))
print("строк в одной широкой таблице:", count("scores"))

# Один и тот же запрос: имя и составной балл по ssn
q_norm = """SELECT name, round((max(a.score) / 1600.0 + max(b.score) / 36.0) / 2, 3) AS composite
            FROM student s JOIN sat a USING (ssn) JOIN act b USING (ssn)
            GROUP BY name ORDER BY name"""
q_wide = """SELECT name, round((max(sat) / 1600.0 + max(act) / 36.0) / 2, 3) AS composite
            FROM scores GROUP BY name ORDER BY name"""
print("ответы равны:", con.execute(q_norm).fetchall() == con.execute(q_wide).fetchall())
print(con.execute(q_wide).fetchall())

def joins(query):
    plan = " ".join(row[1] for row in con.execute("EXPLAIN " + query).fetchall())
    return plan.count("HASH_JOIN")

print("соединений в плане, нормализованная схема:", joins(q_norm))
print("соединений в плане, широкая таблица:", joins(q_wide))
```

```text
строк в 3 нормализованных таблицах: 24
строк в одной широкой таблице: 36
ответы равны: True
[('Ann', 0.816), ('Bob', 0.845), ('Eva', 0.875)]
соединений в плане, нормализованная схема: 2
соединений в плане, широкая таблица: 0
```

Ответы одинаковы. Широкая таблица занимает больше строк (36 против 24), зато запрос не требует соединений. Это компромисс: место и риск аномалии (`anomaly`) при записи против скорости чтения.

> **Пояснение:** в хранилищах данных так и делают. Таблицы фактов и «широкие» витрины денормализуют ради чтения, а рабочие системы (OLTP) держат нормализованными ради записи.

Типичная ошибка: считать нормальную форму целью. Она убирает аномалии при записи, но ничего не знает о том, как схему читают. Нагрузку запросов (`query workload`) нужно учитывать отдельно.

## Ограничение 3: слишком мелкая декомпозиция

▶ [10:02](https://youtu.be/mYEc-5-C4bo?t=602)

**Пример.** Данные о колледже разложили так: `(college, state)`, `(college, students)`, `(college, avg_sat)`, `(college, avg_gpa)` и другие, по одному факту в каждом. В каждом отношении зависимость `college → факт`, и слева ключ. Значит, все они в `BCNF` и в `4NF`.

Но разбиение слишком мелкое (`over-decomposition`): чтобы собрать карточку колледжа, надо соединить все отношения. Всё то же можно хранить в одном отношении или в паре, и они тоже будут в `BCNF`: ключ `college` определяет всё остальное. Нормальная форма не запрещает такое дробление и не подсказывает, когда отношения стоит слить.

Лектор оставляет идею для размышления: нужна теория, обратная декомпозиции. Когда можно слить несколько отношений и остаться в нужной нормальной форме? Практика ниже показывает один такой случай.

## Итоги лекции

▶ [11:03](https://youtu.be/mYEc-5-C4bo?t=663)

Для одной задачи возможно много схем, и они сильно различаются. Теория нормальных форм и декомпозиция помогают выбрать, но у них есть ограничения. Выводы:

- `BCNF` и `4NF` не гарантируют, что все зависимости проверяются внутри одного отношения.
- Декомпозиция без потерь не значит сохранение зависимостей: `ssn, college → apply_date` пропал.
- Результат зависит от порядка: начав с `gpa → priority`, мы ничего не теряем.
- `3NF` мягче `BCNF`: она сохраняет зависимости, но допускает избыточность.
- Если каждый запрос читает все атрибуты, денормализованное отношение может быть лучше схемы в `4NF`.
- Нормальные формы не знают про нагрузку запросов.
- Отношения с одним ключом можно слить, и `BCNF` сохранится, если других зависимостей нет.

## Ключевые термины

| Термин | English | Значение |
|---|---|---|
| `BCNF` (нормальная форма Бойса — Кодда) | Boyce-Codd normal form | Слева у каждой нетривиальной функциональной зависимости есть ключ |
| `4NF` (четвёртая нормальная форма) | fourth normal form | То же правило для многозначных зависимостей |
| `3NF` (третья нормальная форма) | third normal form | Мягче `BCNF`, сохраняет зависимости |
| сохранение зависимостей | dependency preservation | Каждую зависимость можно проверить внутри одного отношения |
| декомпозиция без потерь | lossless join | Соединение частей даёт исходное отношение |
| денормализованное отношение | denormalized relation | Данные хранятся вместе, с повторами, ради быстрого чтения |
| нагрузка запросов | query workload | Какие запросы идут к данным и как часто |
| слишком мелкая декомпозиция | over-decomposition | Отношений больше, чем нужно |
| замыкание атрибутов | attribute closure | Всё, что следует из набора атрибутов по зависимостям |

## Что это значит на практике

- Проверяйте, какие правила целостности нельзя записать в одной таблице после разбиения.
- Такое правило проверяйте отдельным запросом или в коде загрузки.
- Для витрин, где каждый запрос читает одни и те же столбцы, берите широкую таблицу.
- Не дробите по одному факту на таблицу. Сначала выпишите типичные запросы, потом смотрите на формы.

## Практика

Запустите `duckdb` в терминале или откройте [shell.duckdb.org](https://shell.duckdb.org). Блоки `sql` идут по порядку в одной сессии. Задания 3 и 4 на Python: `pip install duckdb`.

### Шаг 1. Создаём отношения после декомпозиции

```sql
CREATE TABLE college_dates (apply_date DATE PRIMARY KEY, college TEXT);
CREATE TABLE applications (ssn INT, apply_date DATE, major TEXT, PRIMARY KEY (ssn, apply_date));
INSERT INTO college_dates VALUES ('2027-01-05', 'Stanford'), ('2027-01-12', 'Stanford'), ('2027-01-08', 'MIT');
INSERT INTO applications VALUES (1, '2027-01-05', 'CS'), (1, '2027-01-12', 'EE'), (2, '2027-01-08', 'CS');
```

### Шаг 2. Проверяем

```sql
SELECT count(*) AS applications_rows FROM applications;
```
```text
┌───────────────────┐
│ applications_rows │
│       int64       │
├───────────────────┤
│                 3 │
└───────────────────┘
```

Должно быть 3 строки.

### Задания

**Задание 1.** Найдите пары `(ssn, college)`, где у студента больше одной заявки в один колледж. Ожидается одна строка: студент 1, `Stanford`, 2 заявки.

<details><summary>Решение</summary>

```sql
SELECT a.ssn, c.college, count(*) AS n
FROM applications a JOIN college_dates c USING (apply_date)
GROUP BY a.ssn, c.college
HAVING count(*) > 1;
```
```text
┌───────┬──────────┬───────┐
│  ssn  │ college  │   n   │
│ int32 │ varchar  │ int64 │
├───────┼──────────┼───────┤
│     1 │ Stanford │     2 │
└───────┴──────────┴───────┘
```

Нарушение видно только после `JOIN`.

</details>

**Задание 2.** Даны три нормализованные таблицы `student`, `sat`, `act`. Соберите из них широкую таблицу `scores` и посчитайте составной балл `(max SAT / 1600 + max ACT / 36) / 2` по каждому студенту. Ожидается 36 строк в `scores` и три результата: Ann 0.816, Bob 0.845, Eva 0.875.

```sql
CREATE TABLE student AS SELECT * FROM (VALUES (1, 'Ann'), (2, 'Bob'), (3, 'Eva')) t(ssn, name);
CREATE TABLE sat AS SELECT ssn, 1300 + 50 * ssn + 20 * i AS score FROM student, range(4) r(i);
CREATE TABLE act AS SELECT ssn, 24 + ssn + j AS score FROM student, range(3) r(j);
```

<details><summary>Решение</summary>

```sql
CREATE TABLE scores AS
SELECT s.ssn, s.name, a.score AS sat, b.score AS act
FROM student s JOIN sat a USING (ssn) JOIN act b USING (ssn);

SELECT count(*) AS rows_in_scores FROM scores;
```
```text
┌────────────────┐
│ rows_in_scores │
│     int64      │
├────────────────┤
│             36 │
└────────────────┘
```

```sql
SELECT name, round((max(sat) / 1600.0 + max(act) / 36.0) / 2, 3) AS composite
FROM scores GROUP BY name ORDER BY name;
```
```text
┌─────────┬───────────┐
│  name   │ composite │
│ varchar │  double   │
├─────────┼───────────┤
│ Ann     │     0.816 │
│ Bob     │     0.845 │
│ Eva     │     0.875 │
└─────────┴───────────┘
```

Запрос идёт по одной таблице, без соединений.

</details>

**Задание 3 (Python).** Слейте четыре отношения «один факт о колледже» в одно. Проверьте, что `name` остался ключом, и посчитайте соединения в плане запроса до и после. Ожидается 3 соединения до и 0 после.

<details><summary>Решение</summary>

```python
# Задание 3: четыре отношения «один факт о колледже» собираем в одно
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE college_state AS SELECT * FROM (VALUES ('Stanford', 'CA'), ('MIT', 'MA')) t(name, state)")
con.execute("CREATE TABLE college_size AS SELECT * FROM (VALUES ('Stanford', 7000), ('MIT', 4500)) t(name, students)")
con.execute("CREATE TABLE college_sat AS SELECT * FROM (VALUES ('Stanford', 1500), ('MIT', 1540)) t(name, avg_sat)")
con.execute("CREATE TABLE college_gpa AS SELECT * FROM (VALUES ('Stanford', 3.9), ('MIT', 3.95)) t(name, avg_gpa)")

# У всех четырёх отношений один ключ name: их можно слить, ключ не меняется
con.execute("""CREATE TABLE college AS
    SELECT name, state, students, avg_sat, avg_gpa
    FROM college_state JOIN college_size USING (name)
         JOIN college_sat USING (name) JOIN college_gpa USING (name)""")
print(con.execute("SELECT * FROM college ORDER BY name").fetchall())
print("name остаётся ключом:", con.execute("SELECT count(*) = count(DISTINCT name) FROM college").fetchone()[0])

def joins(query):
    plan = " ".join(row[1] for row in con.execute("EXPLAIN " + query).fetchall())
    return plan.count("HASH_JOIN")

before = """SELECT * FROM college_state JOIN college_size USING (name)
            JOIN college_sat USING (name) JOIN college_gpa USING (name)"""
print("соединений для полной карточки колледжа, до:", joins(before))
print("соединений для полной карточки колледжа, после:", joins("SELECT * FROM college"))
```

```text
[('MIT', 'MA', 4500, 1540, Decimal('3.95')), ('Stanford', 'CA', 7000, 1500, Decimal('3.90'))]
name остаётся ключом: True
соединений для полной карточки колледжа, до: 3
соединений для полной карточки колледжа, после: 0
```

У всех четырёх отношений один ключ `name`, поэтому соединение не размножает строки.

</details>

**Задание 4 (Python).** Сохраните второй скрипт страницы в файл `lec07_checker.py` и используйте из него `first_violation`. Проверьте, что слитое отношение `college` в `BCNF`. Потом добавьте регион, который определяется штатом (`state → region`), и проверьте снова. Ожидается: сначала `BCNF`, потом нарушение `S -> R`.

<details><summary>Решение</summary>

```python
# Задание 4: сливаем отношения с одним ключом. Когда BCNF ломается?
from lec07_checker import first_violation

# N=name, S=state, Z=students, A=avg_sat, G=avg_gpa, R=region
college = [("N", "SZAG")]
print("college(N, S, Z, A, G):", first_violation("NSZAG", college) or "BCNF")

# Добавили регион: он определяется штатом
college_region = [("N", "SZAGR"), ("S", "R")]
print("college с регионом:", first_violation("NSZAGR", college_region) or "BCNF")
```

```text
college(N, S, Z, A, G): BCNF
college с регионом: S -> R
```

Слияние по одному ключу безопасно. Но `state → region` ставит слева `state`, а он не ключ.

</details>

## Вопросы для самопроверки

1. Почему декомпозиция в `BCNF` может потерять зависимость, хотя соединение частей даёт исходные данные?
<details><summary>Ответ</summary>

Соединение без потерь гарантирует, что мы вернём те же строки. Но зависимость проверяется на данных одной части. Если её атрибуты разошлись по двум отношениям, нужен `JOIN`.

</details>

2. Как порядок зависимостей в декомпозиции меняет результат?
<details><summary>Ответ</summary>

Каждое разбиение отрезает атрибуты. Если начать с `ssn → priority`, зависимость `gpa → priority` разойдётся по двум частям. Если начать с `gpa → priority`, она останется в одной части.

</details>

3. Когда денормализованное отношение лучше схемы в `4NF`?
<details><summary>Ответ</summary>

Когда почти каждый запрос читает все атрибуты. Тогда нормализованная схема соединяет все части при каждом чтении, а широкая таблица читается за один проход. Цена: больше места и повторы данных.

</details>

4. Почему схема из отношений «ключ + один факт» тоже в `BCNF`, но это плохо?
<details><summary>Ответ</summary>

В каждом отношении слева ключ, поэтому `BCNF` выполняется. Но карточку объекта приходится собирать соединениями. Все факты с одним ключом можно слить в одно отношение, и `BCNF` сохранится.

</details>

Предыдущая: [Многозначные зависимости и 4NF](/lecture-summaries/data/stanford-databases-modeling/06-multivalued-dependencies/). Следующая: [Моделирование данных с UML](/lecture-summaries/data/stanford-databases-modeling/08-uml-data-modeling/).
