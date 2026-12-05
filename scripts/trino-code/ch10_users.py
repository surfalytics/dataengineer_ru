"""Глава 10: без настройки аутентификации Trino верит любому имени пользователя."""
import trino

for name in ("alice", "bob", "admin"):
    conn = trino.dbapi.connect(host="localhost", port=8086, user=name)
    cur = conn.cursor()
    cur.execute("SELECT current_user")
    print(name, "->", cur.fetchone()[0])
