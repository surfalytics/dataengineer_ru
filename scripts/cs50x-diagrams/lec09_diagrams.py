#!/usr/bin/env python3
"""CS50x lecture 9 (Flask) diagrams. Usage: lec09_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}

# own: main diagram, the trip of one request through a Flask app
D["lec09-flask-request"] = dict(items=[
    T("Путь одного запроса через приложение Flask", 0, -60, 22, "#1971c2"),
    N("br", "Браузер\nGET /greet?name=David", 0, 0, "n", 300, 120),
    N("fl", "Flask\nнаходит маршрут /greet\nи читает ключи и значения", 450, 0, "p", 320, 120),
    N("fn", "greet() в app.py\nrequest.args.get(\"name\")", 920, 0, "y", 320, 120),
    N("tp", "Jinja и шаблон\ngreet.html:\nhello, {{ name }}", 920, 290, "g", 320, 120),
    N("rs", "Ответ 200\nHTML: hello, David", 450, 290, "p", 320, 120),
    N("b2", "Браузер\nпоказывает страницу", 0, 290, "n", 300, 120),
], edges=[E("br", "fl", "запрос"), E("fl", "fn", "вызов"), E("fn", "tp", "данные"),
          E("tp", "rs", "HTML"), E("rs", "b2", "ответ")])

# own: GET and POST side by side
D["lec09-get-post"] = dict(items=[
    T("GET и POST: где лежат данные формы", 0, -60, 22, "#1971c2"),
    N("g1", "Форма\nmethod=\"get\"", 0, 0, "n", 280, 110),
    N("g2", "GET /greet?name=David\nданные в адресе", 480, 0, "y", 340, 110),
    N("g3", "request.args\nвидно в истории\nбраузера", 1020, 0, "g", 300, 110),
    N("p1", "Форма\nmethod=\"post\"", 0, 260, "n", 280, 110),
    N("p2", "POST /greet\nname=David в теле запроса", 480, 260, "y", 340, 110),
    N("p3", "request.form\nв адресе данных нет", 1020, 260, "g", 300, 110),
], edges=[E("g1", "g2", "отправка"), E("g2", "g3", "чтение"),
          E("p1", "p2", "отправка"), E("p2", "p3", "чтение")])

# own: session through a cookie
D["lec09-session"] = dict(items=[
    T("Сессия: cookie как штамп на руке", 0, -60, 22, "#1971c2"),
    N("b1", "Браузер\nPOST /login name=David", 0, 0, "n", 340, 120),
    N("s1", "Сервер\nsession[\"name\"] = \"David\"", 640, 0, "p", 340, 120),
    N("s2", "Ответ 302\nSet-Cookie: session=...", 640, 290, "y", 340, 120),
    N("b2", "Браузер\nзапоминает cookie", 0, 290, "g", 340, 120),
    N("b3", "Браузер\nGET /\nCookie: session=...", 0, 580, "n", 340, 130),
    N("s3", "Сервер читает session\n«вы вошли как David»", 640, 580, "p", 340, 130),
], edges=[E("b1", "s1", "запрос"), E("s1", "s2", "ответ"), E("s2", "b2", "cookie"),
          E("b2", "b3", "дальше"), E("b3", "s3", "cookie")])

# own: AJAX with JSON
D["lec09-ajax"] = dict(items=[
    T("Поиск при вводе: JavaScript и JSON", 0, -60, 22, "#1971c2"),
    N("in", "Пользователь\nнабирает «off»", 0, 0, "n", 300, 120),
    N("js", "JavaScript\nfetch(\"/search?q=off\")", 450, 0, "y", 320, 120),
    N("fl", "Flask\nSELECT ... LIKE '%off%'", 920, 0, "p", 320, 120),
    N("dom", "Список ul\nобновился без\nперезагрузки", 0, 290, "g", 300, 120),
    N("js2", "JavaScript\nсобирает li из JSON", 450, 290, "y", 320, 120),
    N("fj", "Flask\njsonify(строки)", 920, 290, "p", 320, 120),
], edges=[E("in", "js", "событие"), E("js", "fl", "GET"), E("fl", "fj", "строки"),
          E("fj", "js2", "JSON"), E("js2", "dom", "DOM")])

if __name__ == "__main__":
    run_all(D)
