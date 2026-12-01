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
