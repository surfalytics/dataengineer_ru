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
