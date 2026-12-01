# Задача 3: JSON-поиск по таблице. Заполнитель ? защищает от кавычки в запросе
import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)
db = sqlite3.connect(":memory:", check_same_thread=False)
db.row_factory = sqlite3.Row
db.execute("CREATE TABLE tools (name TEXT, kind TEXT)")
db.executemany("INSERT INTO tools VALUES (?, ?)", [
    ("dbt", "transform"), ("Airflow", "orchestrator"), ("DuckDB", "database"), ("Dagster", "orchestrator")])


@app.route("/api/tools")
def tools():
    q = request.args.get("q", "")
    rows = db.execute("SELECT name FROM tools WHERE name LIKE ? ORDER BY name", ("%" + q + "%",))
    return jsonify([row["name"] for row in rows])


client = app.test_client()
for url in ["/api/tools?q=d", "/api/tools?q=air", "/api/tools?q=zzz", "/api/tools?q=a'b"]:
    r = client.get(url)
    print(url, "->", r.status_code, r.get_data(as_text=True).strip())
