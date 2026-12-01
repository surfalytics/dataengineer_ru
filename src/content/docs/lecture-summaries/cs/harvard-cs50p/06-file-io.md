---
title: "CS50P, лекция 6: Работа с файлами"
head:
  - tag: title
    content: "Файлы и CSV в Python: open, with, csv | Инжиниринг Данных"
description: "Конспект лекции 6 курса CS50P (Harvard) на русском: open и with, режимы w и a, CSV, DictReader и DictWriter, sorted с key и lambda, двоичные файлы."
sidebar:
  order: 6
  label: "6. Работа с файлами"
tags:
  - lectures
  - python
  - csv
---

**Главная мысль:** переменные живут, пока работает программа, а файл живёт дольше. Функция `open` открывает файл, оператор `with` сам его закрывает, а модуль `csv` читает и пишет файлы формата `CSV` (текст с колонками через запятую). Модуль сам справляется с запятыми и кавычками внутри значений. Данные из файла удобно держать списком словарей (`dictionary`) и сортировать через `key`.

🎬 [Видео лекции](https://www.youtube.com/watch?v=KD-Yoel6EVQ) (1 ч 32 мин) · [Заметки к лекции](https://cs50.harvard.edu/python/notes/6/) · Лектор: David J. Malan

## О чём лекция

Вопрос лекции: как сохранить данные так, чтобы они пережили выход из программы. В [прошлой лекции](/lecture-summaries/cs/harvard-cs50p/05-unit-tests/) мы учились проверять функции тестами. Теперь функции начинают читать и писать файлы. Списки, словари, `sorted`, `sys.argv` и исключения (`exception`) мы здесь не объясняем заново: их разбирает [лекция CS50x про Python](/lecture-summaries/cs/harvard-cs50x/06-python/) и [практика по Python](/practice/python/).

Главные темы:

- запись и чтение текстовых файлов: `open`, режимы `w`, `a`, `r`;
- `with`: файл закрывается сам;
- чтение файла в список и сортировка;
- `CSV`: что это такое и почему не стоит разбирать его вручную;
- `sorted` с `key`, `lambda`;
- `csv.reader`, `csv.DictReader`, `csv.writer`, `csv.DictWriter`;
- двоичные файлы (`binary file`) и библиотека Pillow.

Все программы ниже — наши короткие версии того, что лектор писал вживую. Их можно повторить. Они лежат в папке [scripts/cs50p-code](https://github.com/surfalytics/dataengineer_ru/tree/main/scripts/cs50p-code). Строки с `tempfile` в начале нужны только для того, чтобы файлы создавались во временной папке, а не рядом с вашим кодом.

![Путь данных: текстовый файл, CSV, DictReader, список словарей, sorted, печать или DictWriter и новый файл](/assets/harvard-cs50p/lec06-map.png)

Схема показывает путь данных через всю лекцию. Файл читаем в список словарей, сортируем и либо печатаем, либо пишем в новый файл.

## Зачем программе файлы

▶ [00:24](https://youtu.be/KD-Yoel6EVQ?t=24)

До сих пор программы хранили всё в памяти: в переменных и списках. Когда программа завершается, память очищается, и всё, что ввёл пользователь, пропадает.

Файл решает эту проблему: он лежит на диске телефона, ноутбука или сервера и ждёт следующего запуска. Ввод-вывод файлов (`file I/O`) — это код, который читает данные из файла (загружает их) или пишет данные в файл (сохраняет их).

Лектор начинает с привычного примера. Программа просит ввести три имени, кладёт их в список через `append` и печатает отсортированными. Всё работает, но после запуска имена исчезают. Чтобы не вводить имена каждый раз заново, их нужно записать в файл.

## Запись в файл: open

▶ [05:54](https://youtu.be/KD-Yoel6EVQ?t=354)

**Что это.** `open` — встроенная функция, которая открывает файл из кода. Это аналог двойного щелчка по файлу, только с точным указанием, что мы хотим делать: читать или писать.

**Как работает.** У `open` два главных аргумента: имя файла и режим открытия (`mode`). Функция возвращает файловый объект (`file object`), и через него мы вызываем `write` и `close`. `close` — это «Сохранить» в программе: файл закрыт, данные записаны.

| Режим | Что делает | Если файла нет |
|---|---|---|
| `"r"` | Читать. Это режим по умолчанию | Ошибка |
| `"w"` | Писать с нуля: старое содержимое стирается | Файл создаётся |
| `"a"` | Дописывать в конец (`append`) | Файл создаётся |

Лектор запускает программу с режимом `"w"` три раза и вводит Hermione, Harry и Ron. Но в файле остаётся только Ron: каждое открытие в режиме `"w"` создаёт файл заново. Лектор называет эту ловушку «clobbering»: файл затирается.

Режим `"a"` дописывает в конец, и первая проблема уходит. Появляется вторая: имена слиплись в `HermioneHarryRon`. Причина в том, что `print` сам добавляет перевод строки (`newline`, символ `\n`), а `write` нет. `write` пишет ровно то, что ему дали, поэтому перевод строки нужно добавить самим.

Вот три шага из лекции в одной программе. Она не спрашивает имена у пользователя, а берёт их из списка:

```python
# Режимы открытия файла: "w" пишет заново, "a" дописывает в конец
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

names = ["Hermione", "Harry", "Ron"]

# 1. Режим "w": каждое открытие стирает файл
for name in names:
    file = open("names.txt", "w")
    file.write(name)
    file.close()
print("w:", repr(Path("names.txt").read_text()))

# 2. Режим "a", но без перевода строки: имена слиплись
os.remove("names.txt")
for name in names:
    file = open("names.txt", "a")
    file.write(name)
    file.close()
print("a без \\n:", repr(Path("names.txt").read_text()))

# 3. Режим "a" и "\n" после каждого имени
os.remove("names.txt")
for name in names:
    file = open("names.txt", "a")
    file.write(f"{name}\n")
    file.close()
print("a с \\n:", repr(Path("names.txt").read_text()))
```

```text
w: 'Ron'
a без \n: 'HermioneHarryRon'
a с \n: 'Hermione\nHarry\nRon\n'
```

Через `repr` видно скрытые символы: в последней строке между именами стоят `\n`.

**Частые ошибки.**

- Открыть файл на запись в режиме `"w"` и потерять всё, что в нём было.
- Забыть `\n`: записи сливаются, и разобрать (`parse`) файл можно только догадками.
- Забыть `close()`. Про это следующий раздел.

Лектор советует хранить данные в файле аккуратно: одно значение на строку. Тогда файл легко читать обратно.

## Оператор with

▶ [13:55](https://youtu.be/KD-Yoel6EVQ?t=835)

**Что это.** `with` — конструкция, которая открывает файл и сама закрывает его при выходе из блока. Такой объект называют менеджером контекста (`context manager`).

**Зачем.** Закрыть файл легко забыть. Незакрытый файл может испортиться или даже пропасть: это зависит от того, что потом случится в коде. С `with` забыть нечего: Python закроет файл сам, когда блок кончится, даже если внутри произошла ошибка.

**Как пишется.** Вместо `file = open(...)` пишем `with open(...) as file:`. Переменная идёт в конце строки после `as`. Строки внутри блока сдвигаем вправо, и как только отступ закончился, файл закрыт.

![Схема with: открыли файл, выполнили блок, файл закрыт при обычном выходе и при ошибке](/assets/harvard-cs50p/lec06-with.png)

Схема показывает два пути выхода из блока: обычный и через ошибку. На обоих файл закрывается.

Теперь читаем файл. Режим `"r"` можно не писать, это режим по умолчанию. У файлового объекта есть метод `readlines`: он читает все строки сразу и возвращает список. Лектор находит здесь типичную ошибку: каждая строка файла уже кончается на `\n`, а `print` добавляет ещё один. В итоге между приветствиями появляются пустые строки.

Исправить можно двумя способами: `print(..., end="")` или убрать `\n` из строки методом `rstrip()`. Лектор выбирает `rstrip`. Его довод: перевод строки — это деталь хранения, мы сами выбрали разделитель (`delimiter`) между именами. Печатать должна `print`, а не данные из файла.

Ещё короче: по файлу можно ходить циклом `for line in file`. Файл отдаёт строки по одной, и не нужно сначала читать все строки, а потом проходить по ним ещё раз.

```python
# Запись и чтение через with: readlines, rstrip, цикл по файлу
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

# Готовим файл. with сам закроет его после записи каждого имени
for name in ["Hermione", "Harry", "Ron", "Draco"]:
    with open("names.txt", "a") as file:
        file.write(f"{name}\n")

# readlines отдаёт список строк вместе с "\n"
with open("names.txt") as file:
    lines = file.readlines()
print(lines)

# Ошибка: print добавляет свой "\n", получаются пустые строки
for line in lines[:2]:
    print("hello,", line)

# Исправление: rstrip() убирает "\n" справа
for line in lines[:2]:
    print("hello,", line.rstrip())

# Короче: цикл по самому файлу, строка за строкой
with open("names.txt") as file:
    for line in file:
        print("hello,", line.rstrip())
```

```text
['Hermione\n', 'Harry\n', 'Ron\n', 'Draco\n']
hello, Hermione

hello, Harry

hello, Hermione
hello, Harry
hello, Hermione
hello, Harry
hello, Ron
hello, Draco
```

В выводе видно обе ошибки и обе правки: пустые строки после `hello,` и ровные строки после `rstrip`.

> **Пояснение:** `with` работает так же, как аккуратная работа с соединением к базе: взяли ресурс, поработали, вернули. Забытое закрытие файла — это как незакрытое соединение. Одна такая утечка ничего не ломает, но в долгой программе они копятся.

## Чтение в список и сортировка

▶ [21:39](https://youtu.be/KD-Yoel6EVQ?t=1299)

Теперь хотим печатать приветствия по алфавиту, как бы ни были записаны имена в файле. Печатать и сортировать одновременно нельзя: строка уже напечатана, когда мы её увидели. Поэтому сначала нужно прочитать всё, и только потом сортировать.

Лектор показывает общую схему работы с данными из файла: завести список, дописать в него (`append`) каждую строку, а затем сделать с этим списком что-то интересное. Здесь `append` добавляет в список в памяти, а не в файл. Цикл по файлу заканчивается, файл закрывается, и дальше мы работаем только с памятью.

```python
# Сначала читаем все имена в список, потом сортируем
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

Path("names.txt").write_text("Hermione\nHarry\nRon\nDraco\n")

names = []
with open("names.txt") as file:
    for line in file:
        names.append(line.rstrip())

for name in sorted(names):
    print(f"hello, {name}")

print(sorted(names, reverse=True))
```

```text
hello, Draco
hello, Harry
hello, Hermione
hello, Ron
['Ron', 'Hermione', 'Harry', 'Draco']
```

`sorted(iterable, key=None, reverse=False)` принимает любой итерируемый объект (`iterable`): то, что можно пройти циклом. Список, строка и сам файл подходят. Параметр `reverse=True` разворачивает порядок. Его лектор показывает в ответ на вопрос студента про обратную сортировку и советует: ответ ищите в документации.

**Вопрос из зала:** почему `readlines` не убирает `\n` сам? Ответ лектора: в нашем файле каждая строка — это имя, и перевод строки только разделяет значения. В другом файле строка может быть абзацем, и `\n` нужен. Поэтому `readlines` читает всё как есть, а убирать лишнее решаем мы.

Другие вопросы из зала сводятся к одному: ограничить число имён или найти конкретное имя можно обычным кодом. Для этого читаем файл и применяем условия и циклы из прошлых лекций.

## CSV: несколько значений в строке

▶ [29:31](https://youtu.be/KD-Yoel6EVQ?t=1771)

**Что это.** `CSV` (текст с колонками через запятую; название расшифровывается как comma-separated values) — это таблица в текстовом файле. Одна строка файла — одна строка таблицы, а значения внутри строки разделены запятой. Excel, Numbers и Google Sheets умеют импортировать и экспортировать такие файлы.

**Зачем.** Мы хотим хранить рядом с именем ещё и дом студента. Если писать имя и дом на соседних строках, получится смесь: одна строка — имя, другая — дом. Файл становится двусмысленным, а договорённость «одна запись в строке, поля через запятую» решает проблему.

**Как читать вручную.** Цикл по файлу отдаёт строку целиком. Нужно убрать `\n`, а затем разрезать строку методом `split(",")`: получится список из двух значений. Лектор сначала берёт их по номеру, `row[0]` и `row[1]`, а потом показывает короче: распаковку (`unpacking`) в две переменные, `name, house = ...`. Так код читается легче.

Следующий шаг — сортировка. Лектор сначала собирает в список готовые фразы «Draco is in Slytherin» и сортирует их. Работает, но это обходной путь: мы сортируем предложения, и результат верен только потому, что имя стоит в начале. Лучше хранить данные студента вместе, пока они нужны. Для этого годится словарь (`dictionary`): `{"name": name, "house": house}`. В списке получается по одному словарю на студента.

Заметим про кавычки в f-строке: если строка в двойных кавычках, ключи словаря внутри неё пишем в одинарных: `f"{student['name']}"`. Иначе Python запутается, где строка кончается.

**Вопрос из зала:** можно ли изменить строку в середине файла, а не только дописывать в конец? Ответ лектора: это нетривиально. Проще прочитать весь файл, поправить нужную запись в памяти, закрыть файл и записать всё заново. Для очень больших файлов есть более хитрые способы. Эту схему мы повторим в задаче 3.

> **Пояснение:** схема «прочитать всё, поправить в памяти, записать всё» знакома по озёрам данных. Там файлы не правят на месте, а перезаписывают партицию целиком.

Теперь слабое место ручного разбора. Лектор меняет файл: вместо дома в Хогвартсе пишет адрес, где вырос студент. У Гарри адрес `"Number Four, Privet Drive"` содержит запятую. `split(",")` режет и по ней:

```python
# Разбор CSV вручную: split и распаковка. И почему этого мало
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

Path("students.csv").write_text(
    "Hermione,Gryffindor\nHarry,Gryffindor\nRon,Gryffindor\nDraco,Slytherin\n"
)
students = []
with open("students.csv") as file:
    for line in file:
        name, house = line.rstrip().split(",")
        students.append({"name": name, "house": house})
for student in students:
    print(f"{student['name']} is in {student['house']}")

# Адрес с запятой внутри кавычек ломает split
Path("homes.csv").write_text('Harry,"Number Four, Privet Drive"\nRon,The Burrow\n')
with open("homes.csv") as file:
    for line in file:
        parts = line.rstrip().split(",")
        print(parts)
        try:
            name, home = parts
        except ValueError as error:
            print("ошибка:", error)
```

```text
Hermione is in Gryffindor
Harry is in Gryffindor
Ron is in Gryffindor
Draco is in Slytherin
['Harry', '"Number Four', ' Privet Drive"']
ошибка: too many values to unpack (expected 2, got 3)
['Ron', 'The Burrow']
```

У Гарри получилось три части вместо двух. Распаковка в две переменные падает с `ValueError` (исключение, `exception`): `too many values to unpack`.

Что можно сделать? Заменить запятую на другой разделитель, например `|`. Но он тоже может попасться в данных. Можно обернуть такие значения в кавычки, но тогда `split` не годится: нужно резать только по запятым вне кавычек. Код быстро усложняется. Здесь лектор делает важный вывод: проблема общая, её уже решили до нас. Это повод поискать готовую библиотеку, а не писать свой разбор с нуля.

## Ключ сортировки

▶ [46:37](https://youtu.be/KD-Yoel6EVQ?t=2797)

Вернёмся к списку словарей. Сортировать его простым `sorted(students)` нельзя: Python не знает, как сравнивать словари.

**Что это.** Ключ сортировки (`sort key`) — это функция, которая для каждого элемента отдаёт значение, по которому его и сравнивают. Её передают в `sorted` именованным аргументом (`keyword argument`) `key=`.

**Зачем.** Авторы Python не знали, что у нас будут студенты с полями `name` и `house`. Поэтому они не зашили в `sorted` никаких полей. Они дали параметр `key`, и мы сами говорим, как вытащить значение для сравнения.

**Как работает.** Мы пишем функцию `get_name(student)`, которая возвращает `student["name"]`, и передаём её в `sorted(students, key=get_name)`. Python позволяет передавать функции в другие функции. `sorted` сам вызывает `get_name` для каждого словаря и сортирует по полученным значениям.

![Схема sorted с key: функция key вызывается для каждого словаря, из результатов получается порядок](/assets/harvard-cs50p/lec06-sort-key.png)

Схема показывает, что функцию `key` вызывает `sorted`, а не мы. На выходе остаются сами словари, только в новом порядке.

```python
# Сортировка списка словарей: key и reverse
students = [
    {"name": "Hermione", "house": "Gryffindor"},
    {"name": "Harry", "house": "Gryffindor"},
    {"name": "Ron", "house": "Gryffindor"},
    {"name": "Draco", "house": "Slytherin"},
]


def get_name(student):
    return student["name"]


def get_house(student):
    return student["house"]


# Передаём саму функцию, без скобок: sorted вызовет её для каждого словаря
print([s["name"] for s in sorted(students, key=get_name)])

# reverse=True меняет порядок на обратный
print([s["name"] for s in sorted(students, key=get_name, reverse=True)])

# Другой ключ: сортируем по дому. Внутри дома порядок остаётся прежним
print([(s["house"], s["name"]) for s in sorted(students, key=get_house)])

# Частая ошибка: скобки после имени функции
try:
    sorted(students, key=get_name())
except TypeError as error:
    print("ошибка:", error)
```

```text
['Draco', 'Harry', 'Hermione', 'Ron']
['Ron', 'Hermione', 'Harry', 'Draco']
[('Gryffindor', 'Hermione'), ('Gryffindor', 'Harry'), ('Gryffindor', 'Ron'), ('Slytherin', 'Draco')]
ошибка: get_name() missing 1 required positional argument: 'student'
```

Чтобы сортировать по дому, достаточно сменить функцию на `get_house`, а остальной код не меняется. Это и есть выигрыш от того, что мы держали все поля студента вместе до самой печати. Заметьте: внутри одного дома порядок остался таким, как в списке, потому что сортировка в Python устойчива (`stable`): равные ключи не переставляются.

**Частая ошибка.** Написать `key=get_name()` со скобками. Тогда функция вызывается сразу, без аргумента, и Python падает с `TypeError`. Поэтому нужно передать имя функции без скобок. Лектор подчёркивает это в ответ на вопрос из зала: функцию вызовет сама `sorted`, по одному разу на каждый элемент.

## Анонимная функция lambda

▶ [53:01](https://youtu.be/KD-Yoel6EVQ?t=3181)

Функция `get_name` нужна ровно в одном месте, и имя после этого никому не пригодится. Для таких случаев в Python есть анонимная функция (`anonymous function`), которая пишется через `lambda`.

**Как читать.** `lambda student: student["name"]` значит: «вот функция без имени, она получает `student` и возвращает `student["name"]`». Нет слова `def`, нет имени, нет скобок вокруг параметров и нет слова `return`: значение выражения возвращается само.

В ответ на вопросы из зала лектор уточняет два момента. Лямбд в программе может быть сколько угодно. И параметров у лямбды может быть несколько: их перечисляют через запятую, `lambda x, y: x + y`.

```python
# lambda: функция без имени, записанная прямо в месте использования
students = [
    {"name": "Hermione", "house": "Gryffindor"},
    {"name": "Harry", "house": "Gryffindor"},
    {"name": "Ron", "house": "Gryffindor"},
    {"name": "Draco", "house": "Slytherin"},
]


def get_name(student):
    return student["name"]


# Эти две записи делают одно и то же
by_def = sorted(students, key=get_name)
by_lambda = sorted(students, key=lambda student: student["name"])
print(by_def == by_lambda)

# У lambda может быть несколько параметров
add = lambda x, y: x + y
print(add(2, 3))

# Ключ может быть кортежем: сначала дом, потом имя
for s in sorted(students, key=lambda s: (s["house"], s["name"])):
    print(s["house"], s["name"])
```

```text
True
5
Gryffindor Harry
Gryffindor Hermione
Gryffindor Ron
Slytherin Draco
```

Первая строка вывода (`True`) показывает, что `lambda` и `def` дают один и тот же результат. Ключ из пары значений `(house, name)` — наш пример: Python сравнивает кортежи (`tuple`) по первому элементу, а при равенстве по второму.

**Когда не использовать.** Если выражение не помещается в одну строку или нужно в нескольких местах, лучше обычная `def` с именем. `lambda` хороша там, где функция короткая и нужна один раз.

## Библиотека csv: reader

▶ [57:13](https://youtu.be/KD-Yoel6EVQ?t=3433)

Лектор повторяет мысль: хранить данные в файлах и читать CSV — самая обычная задача. Ею занимались до нас, значит, есть модуль `csv` в стандартной библиотеке. Он знает про запятые в кавычках и другие тонкие места, и нам не нужно решать их самим.

Функция `csv.reader(file)` оборачивает открытый файл, и теперь цикл идёт не по файлу, а по `reader` ([▶ 1:02:17](https://youtu.be/KD-Yoel6EVQ?t=3737)). На каждом шаге мы получаем строку таблицы в виде списка: `row[0]` — первая колонка, `row[1]` — вторая. Если колонок ровно две, можно распаковать сразу в `for name, home in reader`.

```python
# Модуль csv: reader отдаёт строки файла списками
import csv
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

# reader: строка файла приходит списком. Что за колонка — знаем только мы
Path("students.csv").write_text(
    'Harry,"Number Four, Privet Drive"\nRon,The Burrow\nDraco,Malfoy Manor\n'
)
students = []
with open("students.csv") as file:
    reader = csv.reader(file)
    for name, home in reader:
        students.append({"name": name, "home": home})
for student in sorted(students, key=lambda s: s["name"]):
    print(f"{student['name']} is from {student['home']}")
```

```text
Draco is from Malfoy Manor
Harry is from Number Four, Privet Drive
Ron is from The Burrow
```

Запятая в адресе Гарри больше не мешает. Остальной код остался прежним, изменилась только строка, откуда берём значения.

**Вопрос из зала:** можно ли открыть файл одновременно для чтения и записи? Ответ лектора: можно, но это сложнее. Файл похож на кассету: его проходят по порядку, от начала к концу, и нельзя сразу прыгнуть в нужное место. Поэтому программа или библиотека должна следить за текущей позицией в файле. Для наших задач проще прочитать файл целиком, а потом записать заново.

## DictReader: колонки по именам

▶ [1:07:49](https://youtu.be/KD-Yoel6EVQ?t=4069)

У `csv.reader` есть слабость: мы опираемся на номера колонок. Если порядок колонок в файле изменится, программа начнёт работать неверно, и ошибки не будет.

**Что это.** `csv.DictReader` читает строки файла как словари. Ключи берутся из первой строки файла — заголовка (`header`).

**Зачем.** Информацию о колонках лучше хранить в самих данных. Тогда программа не гадает, что в какой колонке: имена написаны в файле. Заголовок есть почти в каждой таблице, которую вы открывали в Excel или Google Sheets.

**Как работает.** В первой строке пишем `name,home` и заменяем `csv.reader` на `csv.DictReader`. Теперь `row["name"]` и `row["home"]` дают значения по именам.

![Схема DictReader: заголовок задаёт ключи, каждая строка файла становится словарём](/assets/harvard-cs50p/lec06-csv-dicts.png)

Схема показывает, как три строки файла превращаются в три словаря с одними и теми же ключами.

```python
# DictReader: первая строка файла — имена колонок
import csv
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

def read_students(path):
    with open(path) as file:
        reader = csv.DictReader(file)
        return sorted(reader, key=lambda row: row["name"])


Path("students2.csv").write_text(
    'name,home\nHarry,"Number Four, Privet Drive"\nRon,The Burrow\nDraco,Malfoy Manor\n'
)
print("--- DictReader")
for row in read_students("students2.csv"):
    print(f"{row['name']} is from {row['home']}")

# Меняем порядок колонок и добавляем новую: код не трогаем
Path("students3.csv").write_text(
    "home,name,house\n"
    '"Number Four, Privet Drive",Harry,Gryffindor\n'
    "The Burrow,Ron,Gryffindor\n"
    "Malfoy Manor,Draco,Slytherin\n"
)
print("--- другой порядок колонок")
for row in read_students("students3.csv"):
    print(f"{row['name']} is from {row['home']}")
print(dict(read_students("students3.csv")[0]))
```

```text
--- DictReader
Draco is from Malfoy Manor
Harry is from Number Four, Privet Drive
Ron is from The Burrow
--- другой порядок колонок
Draco is from Malfoy Manor
Harry is from Number Four, Privet Drive
Ron is from The Burrow
{'home': 'Malfoy Manor', 'name': 'Draco', 'house': 'Slytherin'}
```

Лектор меняет колонки местами, добавляет третью колонку `house`, и код не нужно трогать. Он работает, потому что смотрит на имена, а не на позиции. Лектор называет это защитным программированием (`defensive programming`): код переживает безобидные изменения данных, например, когда кто-то пересортировал колонки в Excel.

Одно наблюдение студента: `row` из `DictReader` уже словарь, и его можно сразу добавлять в список. Не нужно копировать поля вручную.

> **Пояснение:** `DictReader` — это то же, что в SQL писать `SELECT name, home`, а не `SELECT $1, $2`. Запрос по именам колонок переживает изменение порядка.

**Вопрос из зала:** как проверить, что при чтении CSV ничего не сломалось? Ответ лектора: если один и тот же код пишет и читает файл с хорошей библиотекой, ломаться нечему. Проблемы приходят от людей и инструментов, которые правят файл руками. Тогда остаются ручные исправления и проверки в коде с `try` и `except`.

## Запись CSV: writer и DictWriter

▶ [1:14:05](https://youtu.be/KD-Yoel6EVQ?t=4445)

Теперь пишем. `csv.writer(file)` принимает открытый на запись файл. Метод `writerow` берёт список и записывает его строкой. Режим `"a"` дописывает в конец, а не затирает файл, как делал режим записи с нуля в начале лекции. Библиотека сама ставит кавычки вокруг значений с запятой. Например, лектор вводит адрес `Number Four, Privet Drive` и видит в файле кавычки, о которых мы не заботились. Такую расстановку кавычек называют экранированием (`escape`).

У `writer` порядок значений задаёт список, и за порядком следим мы. Поэтому лектор показывает ещё один вариант ([▶ 1:16:28](https://youtu.be/KD-Yoel6EVQ?t=4588)): `csv.DictWriter(file, fieldnames=["name", "home"])`. Метод `writerow` теперь принимает словарь. Порядок колонок задаёт `fieldnames`, а не порядок ключей в словаре: можно написать `{"home": ..., "name": ...}`.

```python
# Запись CSV: writer (список) и DictWriter (словарь)
import csv
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

people = [
    ("Harry", "Number Four, Privet Drive"),
    ("Ron", "The Burrow"),
    ("Draco", "Malfoy Manor"),
]

# 1. writer: значения идут слева направо в том порядке, как в списке
with open("students.csv", "w", newline="") as file:
    writer = csv.writer(file)
    for name, home in people:
        writer.writerow([name, home])
print(Path("students.csv").read_text())

# 2. DictWriter: порядок колонок задаёт fieldnames, а не словарь
with open("students2.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["name", "home"])
    writer.writeheader()
    for name, home in people:
        writer.writerow({"home": home, "name": name})

# 3. Режим "a" добавляет строку в конец
with open("students2.csv", "a", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["name", "home"])
    writer.writerow({"name": "Luna", "home": "Ottery St Catchpole"})
print(Path("students2.csv").read_text())
```

```text
Harry,"Number Four, Privet Drive"
Ron,The Burrow
Draco,Malfoy Manor

name,home
Harry,"Number Four, Privet Drive"
Ron,The Burrow
Draco,Malfoy Manor
Luna,Ottery St Catchpole
```

Две детали в коде добавили мы. `writeheader()` пишет строку заголовка: лектор набрал её руками. А `newline=""` в `open` советует документация `csv`: без него на Windows между строками появляются пустые строки. Пустая строка после вывода появляется потому, что файл уже кончается переводом строки, а `print` добавляет ещё один.

## Двоичные файлы и Pillow

▶ [1:23:00](https://youtu.be/KD-Yoel6EVQ?t=4980)

Текстовые файлы и CSV — не единственный формат. Лектор называет ещё двоичный файл (`binary file`): просто нули и единицы. В нём нет строк и запятых, и байты можно расположить в любом порядке, какой нужен формату. Так хранятся картинки, музыка и видео. Текст — тоже набор байтов (`byte`, число от 0 до 255), а кодировка (`encoding`) говорит, какое число какой букве соответствует.

Наш пример: запишем шесть байтов, с которых начинается настоящий GIF-файл, и прочитаем их обратно. Режим `"wb"` значит «писать двоично», `"rb"` — «читать двоично». В конце покажем кодировку: шесть русских букв занимают двенадцать байтов в `utf-8`. Параметр `encoding="utf-8"` стоит указывать для текстов не на английском: так программа даёт одинаковый результат на любой системе.

```python
# Двоичный файл: байты записываем и читаем как есть
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

# Первые байты настоящего GIF-файла: 71 73 70 56 57 97 = "GIF89a"
data = bytes([71, 73, 70, 56, 57, 97])
with open("picture.bin", "wb") as file:
    file.write(data)

with open("picture.bin", "rb") as file:
    raw = file.read()
print(raw)
print(list(raw))
print(raw.decode("ascii"))

# Текстовый файл — те же байты, а кодировка решает, как буквы стали байтами
text = "Привет"
with open("hello.txt", "w", encoding="utf-8") as file:
    file.write(text)
print(len(text), "букв,", len(Path("hello.txt").read_bytes()), "байт в utf-8")
```

```text
b'GIF89a'
[71, 73, 70, 56, 57, 97]
GIF89a
6 букв, 12 байт в utf-8
```

Для работы с картинками в Python есть библиотека Pillow (импортируется как `PIL`). Лектор собирает из двух картинок `costume1.gif` и `costume2.gif` анимированный GIF: это файл с несколькими кадрами, которые показываются друг за другом по кругу.

Программа получает имена файлов из командной строки. Первый элемент `sys.argv` — имя самой программы, поэтому берём срез `sys.argv[1:]`: всё, кроме нулевого. `Image.open` открывает каждую картинку, `save` сохраняет первую и добавляет к ней остальные. Параметр `duration=200` задаёт 200 миллисекунд на кадр, `loop=0` значит «повторять бесконечно». Файл закрывать не нужно: это делает Pillow. Лектор берёт `images[1]`, а у нас `images[1:]`, поэтому программа работает для любого числа кадров.

```python
# не запускается: нужна библиотека Pillow
# Собираем анимированный GIF из картинок, имена которых даны в командной строке
import sys

from PIL import Image

images = []
for arg in sys.argv[1:]:
    images.append(Image.open(arg))

images[0].save(
    "costumes.gif", save_all=True, append_images=images[1:], duration=200, loop=0
)
```

```text
$ python costumes.py costume1.gif costume2.gif
```

Этот пример не запускается без установки Pillow (`pip install pillow`) и двух картинок. Результат лектора — анимированный кот, который переступает лапами.

Лектор заканчивает мыслью: умея читать и писать файлы, мы можем работать с текстом, CSV и двоичными форматами, будь то картинки, звук или видео.

## Итоги лекции

- Данные в переменных пропадают при выходе из программы. Файл хранит их дольше.
- `open(name, mode)` возвращает файловый объект. Режим `"r"` читает, `"w"` пишет заново и стирает старое, `"a"` дописывает в конец.
- `write` не добавляет `\n`, в отличие от `print`: перевод строки нужно писать самим.
- `with open(...) as file:` закрывает файл сам, даже если в блоке произошла ошибка. Это основной способ работать с файлами.
- Файл можно пройти циклом `for line in file`. Строки приходят с `\n` на конце: его убирают через `rstrip()`.
- Чтобы отсортировать данные из файла, сначала читаем их все в список, потом вызываем `sorted`.
- `sorted(items, key=func, reverse=True)` сортирует по значению, которое возвращает `func`. Функцию передают без скобок, её вызывает сам `sorted`.
- `lambda` — анонимная функция для короткого ключа. Для сложной логики лучше `def`.
- CSV с запятыми внутри значений нельзя разбирать через `split`. Для этого есть модуль `csv`.
- `csv.DictReader` и `csv.DictWriter` работают с колонками по именам. Код не ломается, когда порядок колонок меняется.
- Изменить запись в файле — значит прочитать всё, поправить в памяти и записать заново.
- Двоичные файлы открывают режимами `"rb"` и `"wb"`. Для картинок используют библиотеки вроде Pillow.

## Ключевые термины

| Термин | English | Значение |
|---|---|---|
| ввод-вывод файлов | `file I/O` | Чтение данных из файла и запись в файл |
| файловый объект | `file object` | Значение, которое возвращает `open`: через него читают и пишут |
| режим открытия | `mode` | `"r"` читать, `"w"` писать заново, `"a"` дописывать |
| менеджер контекста | `context manager` | `with`: сам закрывает файл при выходе из блока |
| перевод строки | `newline` | Символ `\n` в конце строки файла |
| `CSV` | `CSV` | Текст с колонками через запятую |
| разделитель | `delimiter` | Символ между значениями в строке CSV |
| распаковка | `unpacking` | `name, house = pair`: значения раскладываются по переменным |
| ключ сортировки | `sort key` | Функция, которая даёт значение для сравнения элементов |
| именованный аргумент | `keyword argument` | Аргумент вида `key=...`, `reverse=True` |
| анонимная функция | `anonymous function` | Функция без имени: `lambda x: ...` |
| заголовок | `header` | Первая строка CSV с именами колонок |
| защитное программирование | `defensive programming` | Код, который не ломается от безобидных изменений данных |
| двоичный файл | `binary file` | Файл из байтов: картинки, звук, видео |
| кодировка | `encoding` | Правило, как буквы становятся байтами: `utf-8` |

## Что это значит на практике

- Открывайте файлы через `with`. Эта привычка защищает от потери данных из-за незакрытого файла.
- Следите за режимом: `"w"` стирает файл. Для журналов и накопления данных нужен `"a"`.
- Не разбирайте CSV через `split(",")`. Реальные данные содержат запятые, кавычки и переводы строк внутри полей.
- Предпочитайте `DictReader`: код привязан к именам колонок, а не к их позиции. Поставщик данных может переставить колонки.
- Для больших файлов не читайте всё сразу. Цикл `for line in file` держит в памяти одну строку.
- Меняете запись в файле? Прочитайте, поправьте и запишите весь файл. Лучше сначала писать во временный файл, а потом заменять им старый.
- Задавайте `encoding="utf-8"` и `newline=""` для CSV, чтобы файл читался одинаково на любой системе.

## Практика

Файлы с решениями лежат в [scripts/cs50p-code](https://github.com/surfalytics/dataengineer_ru/tree/main/scripts/cs50p-code). Каждая программа сама создаёт входной файл во временной папке.

**Задача 1. Суммы по странам.** Дан файл `orders.csv` со столбцами `order_id,country,amount,note`. В колонке `note` бывают запятые, например `"Berlin, Mitte"`. Прочитайте файл через `DictReader`, посчитайте сумму `amount` для каждой страны и напечатайте страны от большей суммы к меньшей. Ожидаемый вывод: `PL 200.00`, `DE 165.75`, `FR 99.99`.

<details>
<summary>Решение</summary>

```python
# Задача 1: сумма заказов по странам из CSV с запятой внутри поля
import csv
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

Path("orders.csv").write_text(
    "order_id,country,amount,note\n"
    '1,DE,120.50,"Berlin, Mitte"\n'
    "2,FR,80.00,\n"
    "3,DE,45.25,\n"
    '4,PL,200.00,"Warsaw, Praga"\n'
    "5,FR,19.99,\n"
)

totals = {}
with open("orders.csv") as file:
    for row in csv.DictReader(file):
        country = row["country"]
        totals[country] = totals.get(country, 0) + float(row["amount"])

for country, total in sorted(totals.items(), key=lambda pair: pair[1], reverse=True):
    print(f"{country} {total:.2f}")
```

```text
PL 200.00
DE 165.75
FR 99.99
```

</details>

**Задача 2. Чистка и запись.** Дан файл `users.csv` с колонками `id,email`. Некоторые адреса записаны с пробелами и заглавными буквами, у некоторых адреса нет или в нём нет `@`. Оставьте только адреса с `@`, приведите их к нижнему регистру, уберите пробелы и запишите в `clean.csv`, отсортировав по адресу. Ожидаемый результат: три строки `5,ada@example.com`, `1,ann@example.com`, `3,bob@example.com` и заголовок.

<details>
<summary>Решение</summary>

```python
# Задача 2: чистим список пользователей и пишем новый CSV
import csv
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

Path("users.csv").write_text(
    "id,email\n"
    "1,  Ann@Example.com \n"
    "2,\n"
    "3,bob@example.com\n"
    "4,not-an-email\n"
    "5,ADA@example.com\n"
)

clean = []
with open("users.csv") as file:
    for row in csv.DictReader(file):
        email = row["email"].strip().lower()
        if "@" in email:
            clean.append({"id": row["id"], "email": email})

with open("clean.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["id", "email"])
    writer.writeheader()
    writer.writerows(sorted(clean, key=lambda row: row["email"]))

print(Path("clean.csv").read_text())
```

```text
id,email
5,ada@example.com
1,ann@example.com
3,bob@example.com
```

</details>

**Задача 3. Изменить одну запись.** В `students.csv` у Гарри в колонке `home` стоит `Privet Drive`. Замените её на `Hogwarts`, не трогая остальных строк. Помните: дописывать в конец просто, а править запись на месте сложно. Прочитайте всё, поправьте в памяти, запишите заново.

<details>
<summary>Решение</summary>

```python
# Задача 3: изменить одну запись: прочитать всё, поправить в памяти, записать всё
import csv
import os
import tempfile
from pathlib import Path

os.chdir(tempfile.mkdtemp())  # все файлы создаём во временной папке

Path("students.csv").write_text(
    "name,home\nHarry,Privet Drive\nRon,The Burrow\nDraco,Malfoy Manor\n"
)

with open("students.csv") as file:
    rows = list(csv.DictReader(file))

for row in rows:
    if row["name"] == "Harry":
        row["home"] = "Hogwarts"

with open("students.csv", "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["name", "home"])
    writer.writeheader()
    writer.writerows(rows)

print(Path("students.csv").read_text())
```

```text
name,home
Harry,Hogwarts
Ron,The Burrow
Draco,Malfoy Manor
```

</details>

## Вопросы для самопроверки

1. Почему программа с режимом `"w"` помнит только последнее введённое имя? Какой режим нужен, чтобы накапливать имена?

   <details><summary>Ответ</summary>
   Режим `"w"` при каждом открытии создаёт файл заново и стирает старое содержимое. Чтобы дописывать имена, нужен режим `"a"`.
   </details>

2. Зачем использовать `with`, если можно вызвать `file.close()`?

   <details><summary>Ответ</summary>
   Закрытие легко забыть, а при ошибке до `close()` код может не дойти. `with` закрывает файл при любом выходе из блока, в том числе при ошибке.
   </details>

3. Почему нельзя печатать строки файла и сортировать их в одном цикле?

   <details><summary>Ответ</summary>
   Когда мы обработали строку и напечатали её, вернуть её назад нельзя. Чтобы отсортировать, нужно сначала прочитать все строки в список, а потом сортировать и печатать.
   </details>

4. Чем `key=get_name` отличается от `key=get_name()`? Что произойдёт во втором случае?

   <details><summary>Ответ</summary>
   В первом случае мы передаём функцию, и `sorted` вызывает её для каждого элемента. Во втором мы вызываем её сразу, без аргумента: Python сообщит `TypeError`.
   </details>

5. Почему `line.split(",")` плохо подходит для CSV? Что делает `csv.reader` лучше?

   <details><summary>Ответ</summary>
   Значение может содержать запятую внутри кавычек, и `split` режет и по ней. `csv.reader` понимает кавычки и разбирает такие строки правильно.
   </details>

6. Когда `DictReader` лучше, чем `reader`?

   <details><summary>Ответ</summary>
   Когда в файле есть заголовок. Тогда мы берём значения по имени колонки, и код не ломается, если колонки переставили или добавили новую.
   </details>

Предыдущая: [Модульные тесты](/lecture-summaries/cs/harvard-cs50p/05-unit-tests/). Следующая: [Регулярные выражения](/lecture-summaries/cs/harvard-cs50p/07-regular-expressions/).
