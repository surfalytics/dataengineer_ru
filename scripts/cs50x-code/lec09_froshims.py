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
