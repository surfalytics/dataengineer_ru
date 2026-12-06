"""Глава 9: то, что делает Flask-endpoint /recommend/<user_id>, без Flask. Запускать после ch09_als.py.

Запуск: scripts/practical-de-apache-code/practical-python -I scripts/practical-de-apache-code/ch09_serve.py
"""
import json

import psycopg


def get_recommendations(conn, user_id, top_n=10):
    """Тот же запрос, что в app.py книги, только user_id переводится из настоящего id в индекс."""
    rows = conn.execute(
        """SELECT ii.item_id, round(r.score::numeric, 4)
           FROM user_recommendations r
           JOIN user_index ui ON ui.user_idx = r.user_id
           JOIN item_index ii ON ii.item_idx = r.item_id
           WHERE ui.user_id = %s ORDER BY r.score DESC, ii.item_id LIMIT %s""",
        (user_id, top_n)).fetchall()
    return [{"item_id": i, "score": float(s)} for i, s in rows]


with psycopg.connect("host=localhost port=5442 dbname=ch09 user=postgres password=postgres") as conn:
    print(json.dumps({"user_id": 1001, "recommendations": get_recommendations(conn, 1001)}))
    print(json.dumps({"user_id": 9999, "recommendations": get_recommendations(conn, 9999)}))
