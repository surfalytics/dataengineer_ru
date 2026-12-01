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
