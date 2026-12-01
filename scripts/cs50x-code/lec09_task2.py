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
