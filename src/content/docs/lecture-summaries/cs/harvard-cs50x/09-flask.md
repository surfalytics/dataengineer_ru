---
title: "CS50x, лекция 9: Веб-приложения на Flask"
head:
  - tag: title
    content: "Веб-приложение на Flask: лекция CS50x | Инжиниринг Данных"
description: "Конспект лекции 9 курса CS50x (Harvard) на русском: Flask, маршруты, формы, шаблоны Jinja, GET и POST, SQLite, cookie и сессии, JSON и AJAX."
sidebar:
  order: 9
  label: "9. Веб-приложения на Flask"
tags:
  - lectures
  - python
  - web
---

**Главная мысль:** до сих пор веб-страницы были готовыми файлами. Во Flask страницу собирает программа на Python в тот момент, когда пришёл запрос: она читает данные из адреса или формы, обращается к базе и подставляет результат в шаблон (`template`). Сервер не помнит пользователя между запросами, поэтому его узнают по `cookie` (файл, который сайт хранит в браузере). А всё, что пришло из браузера, сервер должен проверять сам, потому что браузером управляет пользователь.

🎬 [Видео лекции](https://www.youtube.com/watch?v=1r-dFbPQ7Z8) (3 ч 4 мин) · [Заметки к лекции](https://cs50.harvard.edu/x/notes/9/) · Лектор: David J. Malan

## О чём лекция

В прошлой лекции мы написали `HTML` (язык разметки веб-страниц) и `CSS` (язык стилей веб-страниц) и увидели, как браузер и сервер говорят по `HTTP` (протокол передачи веб-страниц) ([лекция 8](/lecture-summaries/cs/harvard-cs50x/08-html-css-javascript/)). Страницы тогда были статичными. Теперь мы пишем программу, которая отвечает на запросы. Для этого лекция соединяет всё, что было в курсе раньше: Python ([лекция 6](/lecture-summaries/cs/harvard-cs50x/06-python/)), SQL ([лекция 7](/lecture-summaries/cs/harvard-cs50x/07-sql/)), HTML, CSS и немного JavaScript. Лектор предлагает использовать эти навыки и в итоговом проекте.

Основные темы:

- маршруты (`route`) и первое приложение на Flask;
- формы, шаблоны Jinja и общий макет страниц;
- методы запроса (`HTTP method`) `GET` и `POST`;
- приложение для регистрации на спорт: проверка данных на сервере;
- база SQLite и разделение приложения на модель, представление и контроллер;
- `cookie` и сессии (`session`): как сайт узнаёт пользователя, вход и корзина покупок;
- поиск по базе, `AJAX` (запросы из JavaScript без перезагрузки страницы) и `JSON` (текстовый формат данных).

![Путь одного запроса через приложение Flask: браузер, Flask, функция, шаблон Jinja и ответ с HTML](/assets/harvard-cs50x/lec09-flask-request.png)

На схеме показан весь путь запроса. Flask принимает запрос и находит нужную функцию (`function`). Функция берёт данные и передаёт их шаблону. Шаблон превращается в HTML, и этот HTML уходит браузеру как ответ. Остальная лекция разбирает каждый шаг этой цепочки.

> **Как повторить примеры.** Лектор запускает сайт командой `flask run` и открывает его в браузере. У нас каждое приложение лежит в одном файле и проверяется через `app.test_client()`. Это «браузер» внутри программы: он шлёт запросы приложению и возвращает ответы, так что статусы и HTML на странице настоящие. Нужен только Flask: `pip install flask`. Все файлы лежат в папке [scripts/cs50x-code](https://github.com/surfalytics/dataengineer_ru/tree/main/scripts/cs50x-code) на GitHub. Запуск: `python3 lec09_hello.py`.

## Flask: маршруты и первое приложение

▶ [01:15](https://youtu.be/1r-dFbPQ7Z8?t=75)

### Статичные и динамические страницы

До сих пор `http-server` просто отдавал файлы из папки: что написано в `.html`, то и увидит браузер. Это статичная страница (`static page`). Даже JavaScript из прошлой лекции скачивался готовым и работал только в браузере. Данных из базы он сам увидеть не мог.

Сегодня HTML создаёт программа на сервере в момент запроса. Такая страница называется динамической (`dynamic page`). Это нужно, когда страниц тысячи: человек не напишет каждую вручную, а код сгенерирует их по общему образцу.

### Маршрут и строка запроса

Адрес вида `https://www.example.com/folder/file.html` указывает на файл в папке. Если адрес кончается на `/`, сервер по соглашению отдаёт файл по умолчанию, чаще всего `index.html`. На других платформах он называется иначе: `index.htm` или `default.aspx`.

Теперь адрес становится маршрутом: это путь, который мы выбираем на сервере. К нему можно добавить данные после знака вопроса: `/search?q=cats`. Такая часть называется строкой запроса (`query string`) и состоит из пар «ключ=значение», которые соединяет `&`: `?q=cats&page=2`. Так устроен поиск Google: в прошлой лекции мы написали для него форму, то есть `frontend` (часть сайта в браузере). Сегодня мы пишем `backend` (часть сайта на сервере), то есть то, что принимает эти пары и отвечает на них.

Внутри запроса это выглядит так: браузер отправляет сообщение с первой строкой `GET /search?q=cats HTTP/2` и несколькими заголовками.

```http
GET /search?q=cats HTTP/2
Host: www.example.com
```

Первое слово — метод, затем путь со строкой запроса, затем версия протокола (`protocol`). Ниже идёт `Host`: на каком сайте искать. Прочитать путь, ключи и значения из такого текста можно и вручную, циклом (`loop`) по символам. Но это долго и легко ошибиться: например, пробел в значении браузер превращает в `+` или `%20`. Поэтому в CS50 давно действует правило: если задача типовая, берём библиотеку (`library`), а не изобретаем её заново.

### Что такое Flask

Flask — это микрофреймворк для Python, то есть небольшой веб-фреймворк (`web framework`, каркас для сайта). «Микро» значит, что он небольшой и решает только типовые задачи: разбирает запрос, находит маршрут, передаёт в код ключи и значения. Сам Flask при этом ещё и команда: `flask run` запускает веб-сервер (`web server`), который умнее `http-server`. Он не просто отдаёт файлы, а выполняет наш код на Python и отправляет браузеру то, что код вернул.

По соглашению приложению нужны два файла:

| Файл | Зачем |
|---|---|
| `app.py` | Код приложения. Команда `flask run` сама ищет этот файл и запускает |
| `requirements.txt` | Список библиотек, без которых приложение не заработает. Пока в нём одна строка: `Flask` |

Приложение на несколько строк разобрано ниже. Каждая часть нужна:

- `from flask import Flask` подключает класс (`class`) `Flask`. Его пишут с заглавной буквы: так в Python принято называть классы (о классах лектор обещает рассказать позже).
- `app = Flask(__name__)` превращает файл в веб-приложение. Про `__name__` мы говорили в лекции 6.
- `@app.route("/")` — декоратор (`decorator`). Строка над функцией говорит Flask: когда браузер запросит `/`, вызови эту функцию.
- Имя функции выбираем сами. `index` подходит для главной страницы сайта.
- То, что функция возвращает, становится телом ответа.

```python
# Наш пример: самое маленькое приложение Flask и запросы к нему без браузера
from flask import Flask, request

app = Flask(__name__)


@app.route("/")
def index():
    return "hello, world"


@app.route("/hello")
def hello():
    name = request.args.get("name", "world")
    return f"hello, {name}"


@app.route("/args")
def show_args():
    # request.args — словарь из ключей и значений после знака вопроса
    return str(request.args.to_dict())


client = app.test_client()  # «браузер» внутри программы
for url in ["/", "/hello", "/hello?name=David", "/args?q=cats&page=2", "/nope"]:
    r = client.get(url)
    body = r.get_data(as_text=True) if r.status_code == 200 else "(страница ошибки)"
    print(f"{url:<22} {r.status_code}  {r.content_type}  {body}")
```

```text
/                      200  text/html; charset=utf-8  hello, world
/hello                 200  text/html; charset=utf-8  hello, world
/hello?name=David      200  text/html; charset=utf-8  hello, David
/args?q=cats&page=2    200  text/html; charset=utf-8  {'q': 'cats', 'page': '2'}
/nope                  404  text/html; charset=utf-8  (страница ошибки)
```

Разберём вывод. Главная страница вернула текст `hello, world`. Для браузера это тоже HTML: Flask присвоил ответу `Content-Type: text/html` и код состояния (`status code`) 200. Адрес `/hello?name=David` показывает чтение ключа: `request.args.get("name", "world")` берёт значение из строки запроса, а если ключа нет, подставляет второй аргумент (`argument`), то есть `world`. Адрес `/args?q=cats&page=2` показывает, как Flask разобрал строку запроса: `request.args` — это словарь (`dictionary`) из пар. Для маршрута, которого нет, Flask сам вернул `404`: «такой страницы не знаю».

Коды состояния, которые встретятся в лекции, собраны в таблице:

| Код | Значение | Когда бывает |
|---|---|---|
| `200` | Всё хорошо | Маршрут нашёлся, функция вернула ответ |
| `302` | Иди на другой адрес | Ответ `redirect(...)` после входа или формы |
| `400` | Плохой запрос | Наша проверка данных на сервере отвергла значения |
| `404` | Страница не найдена | Нет маршрута с таким адресом |
| `405` | Метод не разрешён | Маршрут не принимает, например, `POST` |
| `500` | Ошибка сервера | В нашем коде ошибка или нет шаблона |

Две частые ошибки. Значения приходят как строки: `page` равен `'2'`, а не числу 2. И не стоит раздавать папку с приложением через `http-server`: лектор показал, что тогда браузер получает файл `app.py` как есть, то есть любой посетитель видит исходный код (`source code`). Приложение запускают именно через `flask run`.

Как запустить настоящий сервер: сохраните код в `app.py`, поставьте `pip install flask` и выполните в той же папке `flask run`. Flask напечатает адрес, обычно `http://127.0.0.1:5000`: порт (`port`) 5000 он выбирает по умолчанию, тогда как `http-server` в прошлой лекции брал 8080. Откройте адрес в браузере и допишите `?name=David`. Чтобы сервер сам перезапускался после правок кода, добавьте флаг `--debug`.

Сначала лектор возвращает из функции просто строку. Потом возвращает строку с полной HTML-страницей: `<!DOCTYPE html>...`. В браузере через «Просмотр кода» видно, что в первом случае никакого HTML нет, а во втором есть. Работает, но писать HTML внутри кавычек Python неудобно. Поэтому дальше HTML уходит в отдельные файлы.

## Формы

▶ [36:36](https://youtu.be/1r-dFbPQ7Z8?t=2196)

В первом приложении имя приходит из адреса: пользователь должен вручную дописать `?name=David`. Так никто не работает. Представьте, что в Google можно было бы искать, только приписывая в адресной строке `/search?q=cats`. А пароль или номер карты тем более нельзя набирать в адресе. Нормальный путь — форма: человек заполняет поля, нажимает Enter, а браузер сам превращает форму в запрос.

Страница с формой устроена так:

```html
<form action="/greet" method="get">
  <input autocomplete="off" autofocus name="name" placeholder="Name" type="text">
  <button type="submit">Greet</button>
</form>
```

- `<form action="/greet" method="get">` говорит браузеру, куда и каким методом отправить данные. Без `action` форма уходит на тот же адрес, с которого загружена.
- `<input name="name">` — поле ввода. Его атрибут (`attribute`) `name` задаёт ключ в запросе: из него получится `?name=...`. Лектор отдельно предупреждает: слово `name` здесь означает имя параметра, а не «имя человека». Это два разных `name` в разных местах.
- `autocomplete="off"`, `autofocus`, `placeholder="Name"` отключают подсказки браузера, ставят курсор в поле и показывают серую подпись.
- `<button type="submit">` отправляет форму.

Нажав кнопку, браузер сам собирает адрес `/greet?name=David`. Для сервера это тот же запрос, который мы раньше писали вручную.

Для формы нужен второй маршрут. Главная страница `/` показывает форму, а `/greet` принимает данные и отвечает. Имена `index` и `greet` мы выбираем сами, но `/greet` должен совпасть с `action` в форме.

## Шаблоны и Jinja

▶ [43:43](https://youtu.be/1r-dFbPQ7Z8?t=2623)

### Шаблон вместо строки

Шаблон (`template`) — это HTML-файл с местами для данных. Во Flask шаблоны лежат в папке `templates/` рядом с `app.py`. Функция `render_template("greet.html", name=...)` читает такой файл, подставляет значение и возвращает готовый HTML. Место для значения записывается в двойных фигурных скобках: `{{ name }}`. В вызове `render_template("greet.html", name=...)` слева от `=` стоит имя метки в шаблоне, а справа — значение из Python. Flask заменяет метку на значение.

Файлы проекта лежат так: рядом лежат `app.py` и `requirements.txt`, а папка `templates/` содержит `layout.html`, `index.html` и `greet.html`. Flask ищет шаблоны именно в папке `templates/`. Если назвать её иначе или положить не туда, шаблон не найдётся.

Если шаблона нет, Flask отвечает `500 Internal Server Error`. Лектор повторяет одно правило: ошибка 500 значит, что ошиблись мы. Причину надо искать в терминале, где запущен `flask run`. Там пишется, например: `TemplateNotFound: greet.html`. В журнале при этом видно исключение (`exception`) `jinja2.exceptions.TemplateNotFound`.

Jinja — это отдельная библиотека для шаблонов. Создатели Flask не стали писать её сами и подключили готовую. С такими цепочками мы будем встречаться всё чаще: в настоящих проектах библиотеки используют другие библиотеки, и это нормально.

В наших примерах шаблоны лежат в словаре Python, чтобы пример помещался в один файл. В настоящем приложении это отдельные файлы в `templates/`. В коде ниже видно: в шаблоне работают и значения `{{ ... }}`, и команды `{% ... %}` вроде `if`, `for` и `extends`. Команда `if` закрывается `endif`: в Jinja у каждой команды свой конец, а двоеточий нет.

Вот весь «язык» Jinja, который нам понадобится:

| Запись | Что делает | Пример |
|---|---|---|
| `{{ x }}` | Подставляет значение и экранирует его | `hello, {{ name }}` |
| `{% if x %}...{% else %}...{% endif %}` | Показывает кусок по условию | запасное слово `world` |
| `{% for x in xs %}...{% endfor %}` | Повторяет кусок для каждого элемента | строки таблицы, пункты меню |
| `{% extends "layout.html" %}` | Берёт каркас из другого шаблона | страница внутри макета |
| `{% block body %}...{% endblock %}` | Задаёт место, куда страница вставляет свой код | тело страницы |

### Общий макет

У страниц `index.html` и `greet.html` почти одинаковый HTML. Всё, кроме тела, повторяется. Лишнее копирование убирает наследование шаблонов:

1. В `layout.html` лежит общий каркас. Место для уникальной части отмечено `{% block body %}{% endblock %}`.
2. Каждая страница начинается с `{% extends "layout.html" %}` и кладёт своё содержимое между `{% block body %}` и `{% endblock %}`.

Если правка нужна во всех страницах сразу, например новый заголовок, её делают один раз в макете.

Ещё одна подсказка из лекции: тег (`tag`) `<meta name="viewport" content="initial-scale=1, width=device-width">` в макете заставляет мобильный браузер показывать страницу в нормальном размере, а не уменьшенной. Один этот тег сильно улучшает вид сайта на телефоне.

```python
# Наш пример: форма, второй маршрут и общий макет через extends
from flask import Flask, render_template, request
from jinja2 import DictLoader

app = Flask(__name__)
# В настоящем приложении шаблоны лежат в папке templates/.
# Здесь они в словаре, чтобы весь пример был в одном файле.
app.jinja_loader = DictLoader({
    "layout.html": """<!DOCTYPE html>
<html lang="en">
<head><title>hello</title></head>
<body>
{% block body %}{% endblock %}
</body>
</html>
""",
    "index.html": """{% extends "layout.html" %}
{% block body %}
<form action="/greet" method="get">
  <input name="name" placeholder="Name" type="text">
  <button type="submit">Greet</button>
</form>
{% endblock %}
""",
    "greet.html": """{% extends "layout.html" %}
{% block body %}
hello, {% if name %}{{ name }}{% else %}world{% endif %}
{% endblock %}
""",
})


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/greet")
def greet():
    return render_template("greet.html", name=request.args.get("name"))


def lines(html):
    return "\n".join(line for line in html.splitlines() if line.strip())


client = app.test_client()
for url in ["/", "/greet?name=David", "/greet?name=", "/greet?name=<b>Hi</b>"]:
    print("GET", url)
    print(lines(client.get(url).get_data(as_text=True)))
    print()
```

```text
GET /
<!DOCTYPE html>
<html lang="en">
<head><title>hello</title></head>
<body>
<form action="/greet" method="get">
  <input name="name" placeholder="Name" type="text">
  <button type="submit">Greet</button>
</form>
</body>
</html>

GET /greet?name=David
<!DOCTYPE html>
<html lang="en">
<head><title>hello</title></head>
<body>
hello, David
</body>
</html>

GET /greet?name=
<!DOCTYPE html>
<html lang="en">
<head><title>hello</title></head>
<body>
hello, world
</body>
</html>

GET /greet?name=<b>Hi</b>
<!DOCTYPE html>
<html lang="en">
<head><title>hello</title></head>
<body>
hello, &lt;b&gt;Hi&lt;/b&gt;
</body>
</html>
```

Каждая проверка показывает что-то своё. Главная страница отдала форму внутри макета. `/greet?name=David` подставил имя в шаблон. Пустое имя дало `hello, world`: условие (`conditional`) `{% if name %}` ложно, значит, показывается запасное слово. Так исправлена ошибка из лекции: если имя в форме не ввести, приложение раньше отвечало `hello, ` без имени. Лектор убирает запасное значение из Python и переносит его в шаблон. Решение «что показать» остаётся в шаблоне, а Python просто передаёт данные.

Последний запрос показывает полезную защиту. В имени стоит HTML-тег, а Jinja заменила `<` и `>` на `&lt;` и `&gt;`. Браузер покажет тег как текст и не выполнит его. Это экранирование (`autoescape`), и в шаблонах `.html` оно работает само. Лектор в этом месте об экранировании не говорит. Мы добавили пример, потому что без экранирования чужой текст мог бы вставить на страницу свой код.

> **Пояснение:** лишние пробелы и переводы строк в шаблоне браузер схлопывает в один пробел, так что красивый отступ в HTML не меняет вид страницы. Для проверки смотрите на сам HTML, а не только на экран.

## Методы запроса GET и POST

▶ [1:00:59](https://youtu.be/1r-dFbPQ7Z8?t=3659)

### Зачем нужен POST

Метод `GET` кладёт данные в адрес. Для приветствия это удобно: видно, что уходит на сервер. Для пароля или номера карты это плохо: данные попадают в историю браузера и в подсказки адресной строки. Зато такой адрес можно сохранить в закладки и отправить другу, поэтому поиск обычно делают через `GET`. Метод `POST` отправляет те же пары «ключ — значение» внутри тела запроса. В адресе их нет.

![GET и POST: данные формы в адресе или в теле запроса](/assets/harvard-cs50x/lec09-get-post.png)

Схема читается по строкам. Верхняя строка — GET: форма уходит в адрес, а Flask читает данные из `request.args`. Нижняя строка — POST: в адресе данных нет, они лежат в теле, а Flask читает их из `request.form`.

Чтобы перейти на POST, нужно сделать два шага:

1. Поменять форму: `method="post"`.
2. Сказать Flask, что маршрут принимает POST, и читать данные из `request.form`.

### Ошибки: 405 и «не тот словарь»

Если забыть второй шаг, браузер получит `405 Method Not Allowed`. По умолчанию маршрут Flask принимает только `GET`. Нужные методы перечисляют в `methods=["POST"]`. Вторая ошибка тоньше: маршрут уже принимает нужный метод и страницы с ошибкой нет, но приложение отвечает `hello, world`. Дело в том, что данные POST лежат не в `request.args`. Лектор признаёт, что названия `args` и `form` выбраны не очень понятно, и советует просто запомнить: `request.args` для GET, `request.form` для POST.

### Один маршрут на два метода

Страницу с формой и страницу с результатом можно обслужить одним маршрутом `/`. Для этого `methods=["GET", "POST"]`, а внутри функции проверяем `request.method`. Если метод `POST`, отвечаем приветствием. Иначе показываем форму. Лектор оговаривается: так можно сократить код, но это не единственный правильный способ. Такой приём встретится и в домашнем задании.

```python
# Наш пример: GET и POST, один маршрут на оба метода, ошибка 405
from flask import Flask, render_template_string, request

app = Flask(__name__)

FORM = '<form action="/" method="post"><input name="name"><button>Greet</button></form>'
HELLO = "hello, {{ name or 'world' }}"


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        return render_template_string(HELLO, name=request.form.get("name"))
    return FORM


@app.route("/only-get")
def only_get():
    return "ok"


@app.route("/bug", methods=["POST"])
def bug():
    # Ошибка: данные POST лежат не в request.args, а в request.form
    return "hello, " + request.args.get("name", "world")


client = app.test_client()


def show(title, r):
    print(f"{title:<28} {r.status_code}  {r.get_data(as_text=True)[:44]!r}")


show("GET /", client.get("/"))
r = client.post("/", data={"name": "David"})
show("POST / name=David", r)
print("  адрес запроса:", r.request.url)
r = client.get("/?name=David")
print("  а у GET данные в адресе:", r.request.url)
show("POST / name= (пусто)", client.post("/", data={"name": ""}))
r = client.post("/only-get")
show("POST /only-get", r)
print("  Allow:", ", ".join(sorted(r.allow)))
show("POST /bug name=David", client.post("/bug", data={"name": "David"}))
```

```text
GET /                        200  '<form action="/" method="post"><input name="'
POST / name=David            200  'hello, David'
  адрес запроса: http://localhost/
  а у GET данные в адресе: http://localhost/?name=David
POST / name= (пусто)         200  'hello, world'
POST /only-get               405  '<!doctype html>\n<html lang=en>\n<title>405 Me'
  Allow: GET, HEAD, OPTIONS
POST /bug name=David         200  'hello, world'
```

Здесь видно всё сразу. У `POST` адрес остался `http://localhost/`: имени в нём нет. У `GET` оно в адресе. Пустое имя дало `hello, world`. `POST` на маршрут, который принимает только `GET`, вернул `405` и заголовок `Allow` со списком допустимых методов. Последняя строка — ошибка, когда данные `POST` читают из `request.args`: Flask не находит имя и подставляет `world`.

> **Пояснение:** `POST` прячет данные от адресной строки и истории, но не шифрует их. Тело запроса при обычном `HTTP` всё равно можно перехватить по пути. Его защищает шифрование (`encryption`) в `HTTPS` (`HTTP` с шифрованием), о котором мы говорили в лекции 8.

## Регистрация на спорт: проверка данных на сервере

▶ [1:13:27](https://youtu.be/1r-dFbPQ7Z8?t=4407)

### Приложение froshims

Дальше лектор пишет приложение froshims: студенты первого курса записываются на внутренние спортивные соревнования. В нём три маршрута и несколько шаблонов:

- `/` показывает форму с полем «имя» и меню видов спорта;
- `/register` принимает `POST` и проверяет данные;
- `success.html` и `failure.html`, позже `error.html`, показывают результат.

Виды спорта лежат в одном списке `SPORTS`: название списка пишут заглавными буквами, потому что в Python нет констант, но так принято отмечать значение, которое нельзя менять. Шаблон строит меню из этого списка циклом `{% for sport in sports %}`: код выглядит почти как в Python, только без двоеточия и с `endfor`. Если добавить спорт в список, форма обновится сама.

### Почему проверять нужно на сервере

Первая версия принимала пустую форму. Лектор добавляет атрибут `required` у полей: браузер теперь не даёт отправить форму без имени и спорта. Но это проверка на стороне клиента (`client-side validation`), и она нужна только для удобства честных пользователей. Дальше лектор открывает инструменты разработчика (`developer tools`) и правит HTML у себя в браузере:

1. Удаляет атрибут `required`: форму можно отправить пустой.
2. Меняет значение пункта меню с `Soccer` на `Football`: сервер получает вид спорта, которого в приложении нет. Так можно записаться на любой вид спорта, который вы впишете в HTML.

Поэтому нужна проверка данных (`validation`) на сервере. Правило лектора такое: браузер находится под контролем пользователя, и даже человек после одного вводного курса отключит клиентские проверки. Кто дорожит безопасностью сервера и чистотой данных, тот всегда проверяет значения на сервере. Проверку в браузере оставляют ради удобства.

Проверка на сервере состоит из трёх вопросов:

1. Есть ли имя? Иначе сообщение «Missing name».
2. Есть ли вид спорта? Иначе «Missing sport».
3. Входит ли вид спорта в `SPORTS`? Иначе «Invalid sport».

Для этого лектор заводит шаблон `error.html` с сообщением и картинкой. Картинки и другие файлы, которые не создаёт код, лежат в папке `static/`. Теперь пользователь видит, что именно не так.

### Выпадающее меню, радиокнопки и словарь

Тот же выбор можно показать иначе. В выпадающем меню (`<select>`) выбирают один из вариантов. Радиокнопки (`type="radio"`) взаимно исключают друг друга: выбрать можно только одну. Флажки (`type="checkbox"`) допускают несколько. Серверный код при этом почти не меняется: имя поля `sport` то же. Вот как выглядит меню в шаблоне. Цикл Jinja создаёт по одному пункту на каждый вид спорта из списка:

```html
<select name="sport">
  <option selected value="">Sport</option>
  {% for sport in sports %}
    <option value="{{ sport }}">{{ sport }}</option>
  {% endfor %}
</select>
```

Первый пункт с пустым значением — подсказка «Sport». Если пользователь его не сменил, сервер получит пустую строку и ответит «Missing sport».

Регистрации лектор сначала хранит в словаре Python: `REGISTRANTS[name] = sport`. После успешной регистрации сервер отвечает перенаправлением на `/registrants`. Там шаблон циклом выводит таблицу. Перенаправление (`redirect`) — это ответ сервера «иди на другой адрес»: браузер сам делает новый запрос.

> **Пояснение:** после `POST` принято отвечать перенаправлением, а не страницей. Тогда обновление страницы повторит безопасный `GET`, а не отправит форму второй раз.

Лектор называет этот вариант наивным, и у него два недостатка. Ключ словаря — имя, поэтому два человека с одним именем перезапишут друг друга. И словарь живёт в памяти: после перезапуска сервера всё пропадёт.

```python
# Наш пример: регистрация на спорт с проверкой на сервере. Данные лежат в словаре
from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)

SPORTS = ["Basketball", "Soccer", "Ultimate Frisbee"]
REGISTRANTS = {}

INDEX = """<form action="/register" method="post">
<input name="name" required>
<select name="sport" required>
<option value="">Sport</option>
{% for sport in sports %}<option value="{{ sport }}">{{ sport }}</option>
{% endfor %}</select>
</form>"""
TABLE = "{% for name in registrants %}{{ name }}: {{ registrants[name] }}\n{% endfor %}"


@app.route("/")
def index():
    return render_template_string(INDEX, sports=SPORTS)


@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name")
    if not name:
        return "Missing name", 400
    sport = request.form.get("sport")
    if not sport:
        return "Missing sport", 400
    if sport not in SPORTS:
        return "Invalid sport", 400
    REGISTRANTS[name] = sport
    return redirect("/registrants")


@app.route("/registrants")
def registrants():
    return render_template_string(TABLE, registrants=REGISTRANTS)


client = app.test_client()
print(client.get("/").get_data(as_text=True))
print("--- запросы в обход формы (так их шлёт злоумышленник) ---")
for data in [{"name": "David"}, {"sport": "Soccer"}, {"name": "David", "sport": "Football"},
             {"name": "David", "sport": "Soccer"}, {"name": "David", "sport": "Basketball"}]:
    r = client.post("/register", data=data)
    print(data, "->", r.status_code, r.headers.get("Location") or r.get_data(as_text=True))
print("--- таблица ---")
print(client.get("/registrants").get_data(as_text=True))
```

```text
<form action="/register" method="post">
<input name="name" required>
<select name="sport" required>
<option value="">Sport</option>
<option value="Basketball">Basketball</option>
<option value="Soccer">Soccer</option>
<option value="Ultimate Frisbee">Ultimate Frisbee</option>
</select>
</form>
--- запросы в обход формы (так их шлёт злоумышленник) ---
{'name': 'David'} -> 400 Missing sport
{'sport': 'Soccer'} -> 400 Missing name
{'name': 'David', 'sport': 'Football'} -> 400 Invalid sport
{'name': 'David', 'sport': 'Soccer'} -> 302 /registrants
{'name': 'David', 'sport': 'Basketball'} -> 302 /registrants
--- таблица ---
David: Basketball
```

Это наша версия. Мы нарочно шлём запросы без формы, как это делал бы злоумышленник: без спорта, без имени, с видом спорта `Football`. Сервер отвечает ошибкой на каждый такой запрос. У нас ошибка идёт с кодом `400`, а в лекции страница ошибки приходит с кодом 200. Для браузера это не важно, но по коду `400` другая программа сразу поймёт, что запрос отклонён. В конце виден недостаток наивного словаря: из двух регистраций Дэвида в таблице осталась одна, вторая затёрла первую.

## SQLite и Python

▶ [1:55:17](https://youtu.be/1r-dFbPQ7Z8?t=6917)

### Данные в базе

Словарь не переживает перезапуск, поэтому лектор переходит к настоящей базе. Данные теперь хранит файл `froshims.db` — база SQLite с таблицей `registrants`: `id`, `name`, `sport`. Колонка `id` отличает одну регистрацию от другой, даже если имена совпадают. Мы знаем SQL из лекции 7. Теперь его вызывает Python.

В курсе для этого используют библиотеку `cs50`: `db = SQL("sqlite:///froshims.db")` и `db.execute(...)`. Метод `execute` для `SELECT` возвращает список словарей: по одному на строку. Мы пишем то же самое со стандартным модулем (`module`) `sqlite3`: он есть в любой установке Python. Строки получаем как `sqlite3.Row`, к ним можно обращаться по имени колонки, а Jinja читает `r.name`.

Обратите внимание на запрос: `INSERT INTO registrants (name, sport) VALUES (?, ?)`. Вместо значений стоят заполнители (`placeholder`) `?`, а сами значения передаём отдельно. Это защита от `SQL injection` (внедрение SQL-кода), которую мы разбирали в лекции 7.

### Что нового в приложении

- Если нужно несколько видов спорта, поле называют одинаково, а на сервере читают `request.form.getlist("sport")`: он возвращает список всех выбранных значений. В шаблоне вместо радиокнопок стоят флажки.
- Строка таблицы получила кнопку «Deregister». Это маленькая форма с методом `POST`. В ней есть скрытое поле (`hidden field`): `<input type="hidden" value="{{ registrant.id }}">`. На экране его нет, но значение уходит вместе с формой. Сервер получает `id` и удаляет эту строку: `DELETE FROM registrants WHERE id = ?`.
- Ответ на `/register` и `/deregister` снова перенаправление на `/registrants`: список читается из базы, поэтому показывает актуальные данные.

```python
# Наш пример: те же регистрации, но в базе SQLite. Данные живут в базе, а не в словаре
import sqlite3

from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)
SPORTS = ["Basketball", "Soccer", "Ultimate Frisbee"]

# ":memory:" — база в памяти, чтобы пример не создавал файлов.
# В настоящем приложении здесь имя файла: sqlite3.connect("froshims.db")
db = sqlite3.connect(":memory:", check_same_thread=False)
db.row_factory = sqlite3.Row
db.execute("CREATE TABLE registrants (id INTEGER PRIMARY KEY, name TEXT NOT NULL, sport TEXT NOT NULL)")

TABLE = "{% for r in registrants %}{{ r.id }} {{ r.name }} {{ r.sport }}\n{% endfor %}"


@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name")
    sports = request.form.getlist("sport")  # несколько флажков с одним именем
    if not name or not sports or any(s not in SPORTS for s in sports):
        return "Bad request", 400
    for sport in sports:
        db.execute("INSERT INTO registrants (name, sport) VALUES (?, ?)", (name, sport))
    db.commit()
    return redirect("/registrants")


@app.route("/deregister", methods=["POST"])
def deregister():
    id = request.form.get("id")
    if id:
        db.execute("DELETE FROM registrants WHERE id = ?", (id,))
        db.commit()
    return redirect("/registrants")


@app.route("/registrants")
def registrants():
    rows = db.execute("SELECT * FROM registrants").fetchall()
    return render_template_string(TABLE, registrants=rows)


client = app.test_client()
client.post("/register", data={"name": "David", "sport": ["Soccer", "Basketball"]})
client.post("/register", data={"name": "Yulia", "sport": "Ultimate Frisbee"})
print(client.get("/registrants").get_data(as_text=True))
print("после deregister id=1:")
client.post("/deregister", data={"id": "1"})
print(client.get("/registrants").get_data(as_text=True))


# SQL injection: склейка строк и заполнитель
def find_bad(name):
    return db.execute(f"SELECT name FROM registrants WHERE name = '{name}'").fetchall()


def find_good(name):
    return db.execute("SELECT name FROM registrants WHERE name = ?", (name,)).fetchall()


evil = "x' OR '1'='1"
print("склейка:     ", [r["name"] for r in find_bad(evil)])
print("заполнитель: ", [r["name"] for r in find_good(evil)])
```

```text
1 David Soccer
2 David Basketball
3 Yulia Ultimate Frisbee

после deregister id=1:
2 David Basketball
3 Yulia Ultimate Frisbee

склейка:      ['David', 'Yulia']
заполнитель:  []
```

Дэвид записался на два вида спорта и получил две строки с разными `id`. После `deregister` с `id=1` осталась только одна. В конце показан наш пример с внедрением. Запрос из склеенных строк с именем `x' OR '1'='1` вернул всех зарегистрированных: условие `'1'='1'` всегда верно. С заполнителем та же строка воспринята как обычное имя, и совпадений нет. Правило простое: значения от пользователя в запрос подставляет библиотека, а не склейка.

В нашей версии база в памяти (`:memory:`), чтобы пример не создавал файлов. После перезапуска данные из неё пропадут, как и словарь. В настоящем приложении вместо этого стоит имя файла: `sqlite3.connect("froshims.db")`.

Три маршрута из нашего примера соответствуют трём из четырёх операций `CRUD` (создать, прочитать, обновить, удалить):

| Маршрут | Метод | SQL | Операция |
|---|---|---|---|
| `/register` | `POST` | `INSERT INTO registrants ...` | создать |
| `/registrants` | `GET` | `SELECT * FROM registrants` | прочитать |
| `/deregister` | `POST` | `DELETE FROM registrants WHERE id = ?` | удалить |

### MVC: три части приложения

Теперь в приложении видны три роли. Всё, что лежит в `templates/`, — представление (`view`): то, что видит пользователь. База — модель (`model`): способ хранить и менять данные. Файл `app.py` — контроллер (`controller`): он принимает запрос, берёт данные у модели и передаёт их представлению. Вместе эти три роли называются `MVC` (модель — представление — контроллер).

Лектор говорит, что это один из типов архитектуры веб-приложений и что он ничего не меняет в написанном коде: просто даёт стандартные названия. Суть в том, чтобы не писать всё в одном огромном файле, а разделять обязанности. В CS50 большую часть программ мы до сих пор писали именно одним файлом.

## Cookie и сессии

▶ [2:02:50](https://youtu.be/1r-dFbPQ7Z8?t=7370)

### Зачем сайту помнить пользователя

У наших приложений нет понятия «пользователь». Любой, кто сел за клавиатуру, видит форму, список регистраций и все страницы. Но на практике, например, список регистраций должен видеть только администратор. Нужен вход: Gmail, Office 365 и любой сайт с логином делают так.

Вот в чём трудность. По замыслу `HTTP` не хранит состояние: каждый запрос приходит отдельно, и сервер не знает, что человек уже входил минуту назад. Но просить логин и пароль на каждой странице нельзя. Нужно, чтобы сервер запомнил: этот человек уже прошёл проверку.

Лектор объясняет это на примере парка аттракционов. Вы показываете билет у входа, и на руку ставят штамп. Потом достаточно показать штамп, а паспорт никто не проверяет.

### Как работает cookie

В HTTP роль штампа играет `cookie` (файл, который сайт хранит в браузере). Устроено так:

1. Вы входите на сайт. В ответе сервера есть заголовок `Set-Cookie: session=<значение>`. Заголовок (`header`) — это пара «ключ — значение» в запросе или ответе.
2. Браузер запоминает значение.
3. В каждом следующем запросе к этому сайту браузер сам добавляет заголовок `Cookie: session=<значение>`.
4. Сервер видит знакомое значение и понимает, кто пришёл.

![Сессия через cookie: сервер ставит cookie в ответе, браузер возвращает её в каждом запросе](/assets/harvard-cs50x/lec09-session.png)

Схема идёт сверху вниз. Сначала браузер отправляет форму входа. Сервер записывает имя в сессию и отвечает перенаправлением с `Set-Cookie`. Браузер запоминает cookie и присылает её со следующим запросом. Сервер читает cookie и узнаёт пользователя.

Значение cookie обычно длинное случайное. Сервер помнит, что одному человеку выдал одно число, другому — другое, и штампы у всех разные. Положить в cookie адрес почты или даже пароль технически можно. Лектор называет это плохой идеей: данные слишком легко перехватить. Логин и пароль без нужды лучше вообще не пересылать.

Сессия (`session`) — это память сервера о пользователе между запросами. Она нужна потому, что HTTP сам ничего не помнит. Корзина покупок — пример сессии: вы закрыли вкладку, вернулись через час, и товары ещё там.

Лектор показывает несколько практических вещей. Режим инкогнито даёт чистую «банку с cookie»: браузер не присылает ни одной, поэтому сайт видит новичка. Обычная вкладка накапливает cookie, и их список виден в инструментах разработчика на вкладке Storage. Во Flask это скрыто за готовым механизмом `session`.

## Вход по имени

▶ [2:11:58](https://youtu.be/1r-dFbPQ7Z8?t=7918)

Лектор пишет приложение `login`, где вход происходит одним именем, без пароля: пароли появятся в домашнем задании. В нём три маршрута:

| Маршрут | Что делает |
|---|---|
| `/` | Если в сессии есть имя, пишет «You are logged in as ...», иначе предлагает войти |
| `/login` | `GET` показывает форму, `POST` записывает имя в `session["name"]` и перенаправляет на `/` |
| `/logout` | Очищает сессию и перенаправляет на `/` |

`session` во Flask ведёт себя как глобальный словарь: что записали в `session["name"]`, то Flask запомнит для этого браузера. Сессия у каждого пользователя своя, и это защищает: один человек не сможет действовать от имени другого. Настройки лектора — `SESSION_PERMANENT = False` и `SESSION_TYPE = "filesystem"`. Первая означает, что cookie исчезнет, когда пользователь закроет браузер. Вторая — что данные сессии лежат в файлах на сервере (папка `flask_session`). Для этого нужна ещё одна библиотека, `Flask-Session`.

Вот чем отличаются два способа хранить сессию:

| | `Flask-Session` в лекции | Встроенная сессия Flask (наш пример) |
|---|---|---|
| Что в cookie | Только случайный номер | Сами данные, подписанные ключом |
| Где данные | В файлах на сервере | В браузере пользователя |
| Что нужно | Библиотека `Flask-Session` и настройки | Только `app.secret_key` |
| Подделка | Номер нельзя угадать | Подпись не даст изменить данные |
| Чтение | Данные скрыты от пользователя | Пользователь может прочитать данные |

Мы обходимся одним Flask. Его встроенная `session` кладёт данные в саму cookie, подписав её секретным ключом `app.secret_key`. Для обучающего примера это проще, а смысл тот же. Перенаправление `redirect("/")` отправляет браузеру код 302, и тот сам открывает главную.

```python
# Наш пример: вход по имени. Сессия хранится в cookie, которую ставит сервер
import base64

from flask import Flask, redirect, render_template_string, request, session

app = Flask(__name__)
app.secret_key = "only-for-demo"  # ключ подписи cookie. В жизни он секретный и длинный

PAGE = """{% if name %}You are logged in as {{ name }}.{% else %}You are not logged in.{% endif %}"""


@app.route("/")
def index():
    return render_template_string(PAGE, name=session.get("name"))


@app.route("/login", methods=["POST"])
def login():
    session["name"] = request.form.get("name")
    return redirect("/")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


david = app.test_client()  # у каждого клиента своя «банка с cookie»
yulia = app.test_client()

print("David, до входа:   ", david.get("/").get_data(as_text=True))
r = david.post("/login", data={"name": "David"})
print("ответ на вход:     ", r.status_code, "->", r.headers["Location"])
cookie = r.headers["Set-Cookie"]
name, value = cookie.split(";")[0].split("=", 1)
print("заголовок Set-Cookie:", name, "+ флаги", cookie.split("; ")[1:])
payload = value.split(".")[0]
print("первая часть значения:", base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)).decode())
print("David, после входа:", david.get("/").get_data(as_text=True))
print("Yulia, без cookie: ", yulia.get("/").get_data(as_text=True))
david.get("/logout")
print("David, после выхода:", david.get("/").get_data(as_text=True))
```

```text
David, до входа:    You are not logged in.
ответ на вход:      302 -> /
заголовок Set-Cookie: session + флаги ['HttpOnly', 'Path=/']
первая часть значения: {"name":"David"}
David, после входа: You are logged in as David.
Yulia, без cookie:  You are not logged in.
David, после выхода: You are not logged in.
```

Здесь видна вся цепочка. Вход вернул `302` и заголовок `Set-Cookie` с именем `session` и флагами `HttpOnly` (JavaScript не может прочитать cookie) и `Path=/`. После этого тот же клиент видит себя вошедшим. Другой клиент, у которого нет cookie, остаётся гостем. Выход очищает сессию.

Одно важное отличие нашей версии от версии лектора. У лектора в cookie лежит только случайный номер, а данные хранятся в файле на сервере. У встроенной сессии Flask данные лежат прямо в cookie. Строка `{"name":"David"}` в выводе — это первая часть значения cookie, которую можно прочитать. Её подписывают, поэтому подделать нельзя, но она не зашифрована. Секретные данные в такую сессию не кладут.

## Корзина покупок

▶ [2:26:46](https://youtu.be/1r-dFbPQ7Z8?t=8806)

Последний пример с сессией — магазин книг. Приложение соединяет две вещи: каталог книг лежит в базе (`store.db`, таблица `books`), а корзина лежит в сессии.

- На главной странице цикл `{% for book in books %}` выводит название и кнопку «Add to Cart» для каждой книги. Кнопка — это форма `POST` на `/cart` со скрытым полем `id`.
- Идентификатор нужен вместо названия: названия у двух книг могут совпасть, а `id` у каждой свой.
- Маршрут `/cart` принимает `GET` и `POST`. `POST` добавляет `id` в список `session["cart"]` и перенаправляет на ту же страницу. `GET` ищет в базе книги из корзины и показывает их.
- Если корзины ещё нет, её создают пустым списком. Лектор показывает, что в папке приложения при этом появляется `flask_session` с файлами: там лежат данные сессий.

Что происходит при нажатии «Add to Cart»:

1. Браузер отправляет `POST /cart` с `id=1`.
2. Сервер добавляет `1` в `session["cart"]` и отвечает перенаправлением на `/cart`.
3. Браузер делает `GET /cart` и присылает ту же cookie.
4. Сервер достаёт из сессии список `id`, выбирает эти книги из базы и показывает их.

Корзина лежит в сессии, а не в базе: заказ ещё не оформлен, и данные временные.

```python
# Наш пример: корзина в сессии и каталог книг в SQLite
import sqlite3

from flask import Flask, redirect, render_template_string, request, session

app = Flask(__name__)
app.secret_key = "only-for-demo"

db = sqlite3.connect(":memory:", check_same_thread=False)
db.row_factory = sqlite3.Row
db.execute("CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT)")
db.executemany("INSERT INTO books (title) VALUES (?)",
               [("Dune",), ("Neuromancer",), ("The Hobbit",)])

CART = "{% for b in books %}{{ b.id }} {{ b.title }}\n{% endfor %}"


@app.route("/cart", methods=["GET", "POST"])
def cart():
    if request.method == "POST":
        book_id = request.form.get("id")
        if book_id:
            # Присваиваем новый список: так Flask видит, что сессия изменилась
            session["cart"] = session.get("cart", []) + [book_id]
        return redirect("/cart")
    ids = session.get("cart", [])
    marks = ", ".join("?" * len(ids))  # по одному ? на каждый id
    books = db.execute(f"SELECT * FROM books WHERE id IN ({marks})", ids).fetchall()
    return render_template_string(CART, books=books)


@app.route("/add-bad", methods=["POST"])
def add_bad():
    # Ошибка: append меняет список «внутри», и Flask не замечает изменения
    session.setdefault("cart", [])
    session["cart"].append(request.form.get("id"))
    return "added"


client = app.test_client()
client.post("/cart", data={"id": "1"})
client.post("/cart", data={"id": "3"})
print("корзина:")
print(client.get("/cart").get_data(as_text=True))

other = app.test_client()
other.post("/cart", data={"id": "2"})
print("корзина другого покупателя:", other.get("/cart").get_data(as_text=True).split())

bad = app.test_client()
bad.post("/add-bad", data={"id": "1"})  # первый раз список создаётся заново: сохранится
bad.post("/add-bad", data={"id": "2"})  # второй раз только append: потеряется
print("после двух add-bad в корзине:", bad.get("/cart").get_data(as_text=True).split())
```

```text
корзина:
1 Dune
3 The Hobbit

корзина другого покупателя: ['2', 'Neuromancer']
после двух add-bad в корзине: ['1', 'Dune']
```

Корзина первого покупателя содержит две книги. У другого покупателя своя корзина и своя cookie, поэтому чужие книги он не видит. В одном месте наш код отличается от кода лектора. Запрос `WHERE id IN (?)` из лекции работает с библиотекой `cs50`: она сама раскрывает список в несколько значений. В `sqlite3` нужен свой `?` на каждый элемент, поэтому мы строим строку с вопросительными знаками по длине списка.

Последний пример показывает частую ловушку встроенной сессии. Метод `append` меняет список «изнутри», и Flask не замечает, что сессия изменилась. Поэтому второй `append` потерялся: в корзине осталась одна книга. Безопасный способ — присвоить новый список, как делает основной маршрут: `session["cart"] = session.get("cart", []) + [book_id]`. Эта ловушка возникает во встроенной сессии, а не в `Flask-Session`.

## Поиск: LIKE и ответ в виде HTML

▶ [2:41:15](https://youtu.be/1r-dFbPQ7Z8?t=9675)

Следующее приложение — shows: поиск телепередач по названию. База с таблицей `shows` уже есть. Форма с `method="get"` отправляет запрос `q`, а маршрут `/search` ищет в базе. Для поиска лектор берёт поле `type="search"`: оно похоже на текстовое, но в нём есть крестик для очистки.

У первой версии есть проблема. Запрос `WHERE title = ?` ищет точное совпадение. Поиск `office` ничего не нашёл. В базе лектора поиск `The Office` нашёл сразу несколько сериалов с таким названием: американский, британский и другие. Нужно искать подстроку. Для этого оператор (`operator`) `LIKE` с символами `%` слева и справа: `title LIKE '%office%'`. Знак процента означает «любые символы». Теперь находятся все названия, где встречается `office`. Регистр `LIKE` в SQLite игнорирует, поэтому `Office` и `office` совпадут.

Значение с процентами мы собираем в Python и передаём заполнителю: `"%" + q + "%"`. Склеивать запрос с введённой строкой нельзя, а склеивать само значение для `LIKE` можно.

## API, AJAX и JSON

▶ [2:49:04](https://youtu.be/1r-dFbPQ7Z8?t=10144)

### Поиск при вводе

В shows пользователь нажимает «Search», и вся страница перезагружается. Лектор предлагает убрать кнопку и обновлять список на ходу, пока человек печатает. Для этого к странице добавляется JavaScript.

`API` (программный интерфейс) — это набор правил, по которым одна программа просит данные у другой. Например, сайт может обращаться к API другого сервиса за его данными. Наш маршрут `/search` и есть простейший API для нашей страницы.

Код в браузере работает так (смотрите схему). Это наш пересказ кода лектора, он запускается только в браузере:

```js
// не запускается: нужен браузер
let input = document.querySelector('input');
input.addEventListener('input', async function () {
    let response = await fetch('/search?q=' + input.value);
    let shows = await response.json();
    let html = '';
    for (let show of shows) {
        let title = show.title.replace('&', '&amp;').replace('<', '&lt;');
        html += '<li>' + title + '</li>';
    }
    document.querySelector('ul').innerHTML = html;
});
```

Здесь уже вариант с `JSON` (о нём ниже). В первой версии лектора вместо `response.json()` стоит `response.text()`, а сервер присылает готовые `<li>`. Разбор по строкам:

1. `document.querySelector('input')` находит поле ввода в `DOM` (дерево элементов страницы).
2. `addEventListener('input', ...)` подписывается на событие (`event`) «в поле что-то введено». Лектор берёт именно `input`: так мы не думаем о нажатии и отпускании клавиш.
3. Внутри обработчика `fetch('/search?q=' + input.value)` отправляет HTTP-запрос из JavaScript на маршрут `/search`.
4. Полученные данные превращают в список `<li>` и кладут в `<ul>`: страница обновляется без перезагрузки.

Слова `async` и `await` нужны потому, что запрос идёт по сети и ответ приходит не сразу.

Такой приём называется `AJAX` (запросы из JavaScript без перезагрузки страницы). На вкладке Network инструментов разработчика видно эти запросы: теперь надо включить показ «all», а не только «doc», иначе вызовы из JavaScript скрыты.

![Поиск при вводе: JavaScript отправляет запрос в Flask и получает JSON](/assets/harvard-cs50x/lec09-ajax.png)

На схеме показан цикл. Пользователь вводит букву, JavaScript спрашивает Flask, Flask ищет в базе и отвечает, а JavaScript обновляет список на месте.

Итак, у сервера два способа ответить странице: прислать готовый HTML или прислать данные.

| | Готовый HTML | JSON |
|---|---|---|
| Кто строит `<li>` | Сервер, шаблон Jinja | Браузер, JavaScript |
| Что видно в Network | Куски HTML | Списки и словари |
| Кто ещё может прочитать ответ | Почти только браузер | Любая программа: скрипт, ноутбук, другой сервис |

### Частые ошибки новичка

В таблице собраны ошибки из лекции и из наших примеров. Каждая показывает, куда смотреть.

| Что видим | Вероятная причина | Что проверить |
|---|---|---|
| `404 Not Found` | Нет такого маршрута | Совпадает ли адрес с `@app.route(...)` |
| `405 Method Not Allowed` | Маршрут не принимает этот метод | `methods=["GET", "POST"]` |
| `500 Internal Server Error` | Ошибка в нашем коде или нет шаблона | Журнал в терминале, где запущен `flask run` |
| Вместо имени `world` | Данные POST читают из `request.args` | `request.form` для `POST`, `request.args` для `GET` |
| Пустое имя в приветствии | Нет запасного значения | `{% if name %}` в шаблоне |
| В корзине пропал товар | Список в сессии изменили через `append` | Присвоить новый список в `session[...]` |
| Поиск не находит подстроку | В запросе стоит `=` | `LIKE` и `%` вокруг значения |

### JSON

В первой версии сервер возвращал готовый кусок HTML: шаблон `search.html` просто выводил список `<li>`. Лектор улучшает это: сервер возвращает только данные, а HTML строит браузер. Формат для данных — `JSON` (текстовый формат данных): текст со списками и словарями, очень похожий на Python. Функция Flask `jsonify` превращает список словарей из базы в JSON. На стороне браузера `response.json()` разбирает этот текст обратно в список объектов.

Почему лектор не вставляет ответ в `innerHTML` как есть? Он собирает `<li>` сам и заменяет `<` и `&` в названиях. Иначе название с HTML-кодом попало бы на страницу как код.

```python
# Наш пример: поиск по названию. LIKE, ответ в HTML и ответ в JSON
import sqlite3

from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

db = sqlite3.connect(":memory:", check_same_thread=False)
db.row_factory = sqlite3.Row
db.execute("CREATE TABLE shows (id INTEGER PRIMARY KEY, title TEXT)")
db.executemany("INSERT INTO shows (title) VALUES (?)",
               [("The Office",), ("The Office UK",), ("Back Office",), ("Office Hours",),
                ("Tom & <Jerry>",), ("Breaking Bad",)])

ITEMS = "{% for s in shows %}<li>{{ s.title }}</li>\n{% endfor %}"


def find(q, like=True):
    if not q:
        return []
    if like:
        return db.execute("SELECT title FROM shows WHERE title LIKE ?", ("%" + q + "%",)).fetchall()
    return db.execute("SELECT title FROM shows WHERE title = ?", (q,)).fetchall()


@app.route("/search")
def search():  # возвращает кусочек HTML
    return render_template_string(ITEMS, shows=find(request.args.get("q")))


@app.route("/api/search")
def api_search():  # возвращает JSON
    return jsonify([dict(row) for row in find(request.args.get("q"))])


print("= и «office»:  ", len(find("office", like=False)), "строк")
print("= и «The Office»:", len(find("The Office", like=False)), "строка")
print("LIKE и «office»:", len(find("office")), "строки")

client = app.test_client()
r = client.get("/search?q=tom")
print(r.content_type)
print(r.get_data(as_text=True))
r = client.get("/api/search?q=hours")
print(r.content_type)
print(r.get_data(as_text=True))
print(client.get("/api/search").get_data(as_text=True))
```

```text
= и «office»:   0 строк
= и «The Office»: 1 строка
LIKE и «office»: 4 строки
text/html; charset=utf-8
<li>Tom &amp; &lt;Jerry&gt;</li>

application/json
[{"title":"Office Hours"}]

[]
```

Сначала три строки про `=` и `LIKE`: на наших данных `=` с `office` не находит ничего, а `LIKE` находит четыре названия. Затем маршрут с HTML. Название `Tom & <Jerry>` Jinja экранировала сама, и страница покажет его как текст. Маршрут `/api/search` отдаёт JSON с заголовком `Content-Type: application/json`. Без `q` получается пустой список.

Лектор подводит итог: с Python, SQL, HTML и CSS, JavaScript и Flask можно построить и серверную часть, и интерфейс, например для итогового проекта.

## Итоги лекции

- Статичная страница лежит готовым файлом, а динамическую собирает программа на сервере в момент запроса.
- Flask сопоставляет адрес с функцией через декоратор `@app.route`, а значения из строки запроса отдаёт в `request.args`.
- Шаблоны Jinja хранят HTML отдельно от кода: `{{ ... }}` подставляет значение, `{% ... %}` задаёт условия, циклы и наследование макета.
- `GET` кладёт данные в адрес и читается из `request.args`, `POST` кладёт их в тело и читается из `request.form`. Маршрут принимает `POST`, только если это указано в `methods`.
- Проверка в браузере (`required`) нужна для удобства, а настоящую проверку всегда делает сервер, потому что клиентом управляет пользователь.
- Данные в словаре пропадают при перезапуске, поэтому постоянные данные хранят в базе. Значения в запрос передаём через заполнители `?`, а не склейкой строк (`concatenation`).
- MVC делит приложение на модель (данные), представление (шаблоны) и контроллер (`app.py`).
- HTTP не помнит пользователя. Сервер ставит cookie в ответе, браузер возвращает её в каждом запросе, и так работает сессия: вход, корзина, права доступа.
- Встроенная сессия Flask хранит данные в подписанной cookie. Подпись защищает от подделки, но не от чтения, и изменение списка «изнутри» нужно оформлять присваиванием.
- JavaScript может запрашивать данные у сервера без перезагрузки страницы (`AJAX`), а формат обмена обычно `JSON`.

## Ключевые термины

| Термин | English | Значение |
|---|---|---|
| статичная страница | `static page` | Готовый файл, который сервер отдаёт как есть |
| динамическая страница | `dynamic page` | HTML, который код собирает на сервере по запросу |
| маршрут | `route` | Путь на сервере и функция, которая его обслуживает |
| строка запроса | `query string` | Пары `ключ=значение` после `?` в адресе |
| веб-фреймворк | `web framework` | Каркас для сайта: разбирает запросы и вызывает ваш код. Здесь Flask |
| декоратор | `decorator` | Строка `@app.route(...)`, которая привязывает функцию к адресу |
| шаблон | `template` | HTML с местами для данных. Здесь Jinja |
| метод запроса | `HTTP method` | `GET` читает данные, `POST` отправляет их в теле запроса |
| проверка данных | `validation` | Сервер проверяет, что присланные значения допустимы |
| перенаправление | `redirect` | Ответ «иди на другой адрес»: код 302 и заголовок `Location` |
| скрытое поле | `hidden field` | Поле формы, которого не видно, но чьё значение уходит на сервер |
| заполнитель | `placeholder` | `?` в SQL-запросе: значение подставляет библиотека |
| `MVC` | `MVC` | Деление приложения на модель, представление и контроллер |
| `cookie` | `cookie` | Данные, которые сайт хранит в браузере и браузер возвращает с каждым запросом |
| заголовок | `header` | Пара «ключ — значение» в запросе или ответе HTTP: `Set-Cookie`, `Cookie` |
| сессия | `session` | Память сервера о пользователе между запросами |
| `API` | `API` | Правила, по которым одна программа просит данные у другой |
| `JSON` | `JSON` | Текстовый формат для списков и словарей |
| `AJAX` | `AJAX` | JavaScript запрашивает данные у сервера и меняет страницу на месте |

## Что это значит на практике

- Прототип сервиса с `API` для данных на Flask занимает один файл. Через `app.test_client()` его можно проверять в тестах, без запуска сервера и браузера.
- Любое значение, которое пришло в `request.args` или `request.form`, считайте недоверенным. Проверяйте тип, диапазон и список допустимых значений. Дашборд или внутренний инструмент с формой не исключение.
- SQL с пользовательским вводом пишите только с заполнителями. Это относится и к `LIKE`: сам шаблон `%...%` собирают в Python, а запрос остаётся с `?`.
- Для постоянных данных нужна база. Словарь в памяти подходит для прототипа, но не переживёт перезапуск и не работает при нескольких процессах сервера.
- Данные в сессии Flask по умолчанию читаются пользователем. Храните там идентификатор и мелкие настройки, а секреты и большие объекты держите на сервере.
- Ошибка 500 значит, что упал серверный код. Читайте трассировку в терминале, где запущено приложение.
- JSON из маршрута `/api/...` читают не только страницы, но и скрипты, ноутбуки и другие сервисы. Так же устроены внешние API, из которых инженер данных загружает данные.

## Практика

Задачи проверяются через `app.test_client()`, как примеры выше. Сверьте свой вывод с ожидаемым.

**Задача 1. Квадрат числа.** Напишите приложение с маршрутом `/square?n=7`, который возвращает квадрат числа. Если `n` нет или оно не целое, ответ должен быть `400` с текстом `n must be an integer`. Ожидаемый результат: `/square?n=7` даёт `200 49`, `/square?n=-3` даёт `200 9`, `/square?n=abc` и `/square` дают `400`.

<details>
<summary>Решение</summary>

```python
# Задача 1: маршрут /square?n=7 возвращает квадрат числа. Если n нет или это не целое число, ответ 400
from flask import Flask, request

app = Flask(__name__)


@app.route("/square")
def square():
    n = request.args.get("n", "")
    try:
        number = int(n)
    except ValueError:
        return "n must be an integer", 400
    return str(number * number)


client = app.test_client()
for url in ["/square?n=7", "/square?n=-3", "/square?n=abc", "/square"]:
    r = client.get(url)
    print(url, "->", r.status_code, r.get_data(as_text=True))
```

```text
/square?n=7 -> 200 49
/square?n=-3 -> 200 9
/square?n=abc -> 400 n must be an integer
/square -> 400 n must be an integer
```

</details>

**Задача 2. Счётчик визитов.** Сделайте страницу `/`, которая пишет `visits: N`, где `N` — число её открытий в этом браузере. Счётчик храните в `session`. Два разных клиента считают независимо. Ожидаемый результат: первый клиент видит 1, 2, затем 3, а второй клиент в середине видит 1.

<details>
<summary>Решение</summary>

```python
# Задача 2: счётчик визитов в сессии. У каждого браузера свой счётчик
from flask import Flask, session

app = Flask(__name__)
app.secret_key = "only-for-demo"


@app.route("/")
def index():
    session["visits"] = session.get("visits", 0) + 1
    return f"visits: {session['visits']}"


first = app.test_client()
second = app.test_client()
for client, who in [(first, "first"), (first, "first"), (second, "second"), (first, "first")]:
    print(who, client.get("/").get_data(as_text=True))
```

```text
first visits: 1
first visits: 2
second visits: 1
first visits: 3
```

</details>

**Задача 3. JSON-поиск.** Заведите таблицу `tools` в SQLite и маршрут `/api/tools?q=...`, который возвращает JSON-список названий, содержащих `q` (без учёта регистра), и отсортированных запросом `ORDER BY name`. Запрос должен переживать апостроф в `q`. Ожидаемый результат: `q=d` даёт три названия, `q=air` даёт `["Airflow"]`, `q=zzz` и `q=a'b` дают `[]`.

<details>
<summary>Решение</summary>

```python
# Задача 3: JSON-поиск по таблице. Заполнитель ? защищает от кавычки в запросе
import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)
db = sqlite3.connect(":memory:", check_same_thread=False)
db.row_factory = sqlite3.Row
db.execute("CREATE TABLE tools (name TEXT, kind TEXT)")
db.executemany("INSERT INTO tools VALUES (?, ?)", [
    ("dbt", "transform"), ("Airflow", "orchestrator"), ("DuckDB", "database"), ("Dagster", "orchestrator")])


@app.route("/api/tools")
def tools():
    q = request.args.get("q", "")
    rows = db.execute("SELECT name FROM tools WHERE name LIKE ? ORDER BY name", ("%" + q + "%",))
    return jsonify([row["name"] for row in rows])


client = app.test_client()
for url in ["/api/tools?q=d", "/api/tools?q=air", "/api/tools?q=zzz", "/api/tools?q=a'b"]:
    r = client.get(url)
    print(url, "->", r.status_code, r.get_data(as_text=True).strip())
```

```text
/api/tools?q=d -> 200 ["Dagster","DuckDB","dbt"]
/api/tools?q=air -> 200 ["Airflow"]
/api/tools?q=zzz -> 200 []
/api/tools?q=a'b -> 200 []
```

</details>

## Вопросы для самопроверки

1. Чем динамическая страница отличается от статичной и когда нужна именно динамическая?

<details>
<summary>Ответ</summary>

Статичную страницу сервер отдаёт готовым файлом, а динамическую собирает код в момент запроса из данных запроса, базы или сессии. Динамическая нужна, когда содержимое зависит от пользователя или данных, а страниц так много, что вручную их не написать.

</details>

2. Почему приложение не должно полагаться на атрибут `required` в форме?

<details>
<summary>Ответ</summary>

Браузером управляет пользователь. Через инструменты разработчика он удалит `required` или изменит значения, а кто-то вообще пошлёт запрос без формы. Сервер должен сам проверить имя, непустоту и допустимость значения.

</details>

3. Форма с `method="post"` отправлена, а приложение отвечает `hello, world`. Какие две причины вы проверите первыми?

<details>
<summary>Ответ</summary>

Первая: код читает данные из `request.args`, а для `POST` нужен `request.form`. Вторая: имя поля в форме (`name`) не совпадает с ключом, который ищет код. Если бы маршрут не принимал `POST`, мы бы увидели ошибку `405`, а не приветствие.

</details>

4. Почему `POST` не защищает пароль полностью и что защищает?

<details>
<summary>Ответ</summary>

`POST` только убирает данные из адреса, истории и подсказок браузера. Тело запроса при обычном `HTTP` всё равно можно перехватить по пути. Защищает передачу шифрование `HTTPS`.

</details>

5. Как сервер узнаёт, что запрос пришёл от того же человека, если `HTTP` не хранит состояние?

<details>
<summary>Ответ</summary>

В ответе сервер ставит заголовок `Set-Cookie`. Браузер запоминает значение и присылает его в заголовке `Cookie` в каждом следующем запросе. По этому значению сервер находит сессию пользователя.

</details>

6. Почему лучше передавать значение в SQL через `?`, а не склеивать строку?

<details>
<summary>Ответ</summary>

При склейке пользователь может ввести кусок SQL, например `x' OR '1'='1`, и условие станет всегда верным: запрос вернёт чужие строки. Заполнитель передаёт значение отдельно, и база считает его данными, а не кодом.

</details>

Предыдущая: [Интернет, HTML, CSS и JavaScript](/lecture-summaries/cs/harvard-cs50x/08-html-css-javascript/). Следующая: [Итоги курса](/lecture-summaries/cs/harvard-cs50x/10-the-end/).
