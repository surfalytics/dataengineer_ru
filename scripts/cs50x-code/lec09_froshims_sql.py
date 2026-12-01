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
