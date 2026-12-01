# Наш пример: вход по имени. Сессия хранится в cookie, которую ставит сервер
import base64

from flask import Flask, redirect, render_template_string, request, session

app = Flask(__name__)
app.secret_key = "only-for-demo"  # ключ подписи cookie. В жизни он секретный и длинный

PAGE = """{% if name %}You are logged in as {{ name }}.{% else %}You are not logged in.{% endif %}"""


@app.route("/")
def index():
    return render_template_string(PAGE, name=session.get("name"))


@app.route("/login", methods=["POST"])
def login():
    session["name"] = request.form.get("name")
    return redirect("/")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


david = app.test_client()  # у каждого клиента своя «банка с cookie»
yulia = app.test_client()

print("David, до входа:   ", david.get("/").get_data(as_text=True))
r = david.post("/login", data={"name": "David"})
print("ответ на вход:     ", r.status_code, "->", r.headers["Location"])
cookie = r.headers["Set-Cookie"]
name, value = cookie.split(";")[0].split("=", 1)
print("заголовок Set-Cookie:", name, "+ флаги", cookie.split("; ")[1:])
payload = value.split(".")[0]
print("первая часть значения:", base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)).decode())
print("David, после входа:", david.get("/").get_data(as_text=True))
print("Yulia, без cookie: ", yulia.get("/").get_data(as_text=True))
david.get("/logout")
print("David, после выхода:", david.get("/").get_data(as_text=True))
