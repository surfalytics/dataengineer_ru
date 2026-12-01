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
