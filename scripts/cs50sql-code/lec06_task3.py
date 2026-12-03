# Задание 3: безопасная функция входа
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE users (id INTEGER, username VARCHAR, password VARCHAR)")
con.execute("INSERT INTO users VALUES (1, 'carter', 'password'), (2, 'alice', 'secret')")


def login(username, password):
    """Возвращает id пользователя или None."""
    row = con.execute(
        "SELECT id FROM users WHERE username = ? AND password = ?", [username, password]
    ).fetchone()
    return row[0] if row else None


print(login("carter", "password"))
print(login("carter", "' OR 1=1 --"))
print(login("carter' --", "anything"))
print(login("alice", "secret"))
