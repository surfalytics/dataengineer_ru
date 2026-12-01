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
