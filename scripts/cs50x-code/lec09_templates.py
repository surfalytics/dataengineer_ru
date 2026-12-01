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
