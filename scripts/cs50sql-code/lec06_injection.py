# SQL injection на DuckDB: плохой запрос из строки и безопасный запрос с параметром
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, name VARCHAR, balance DECIMAL(10, 2))")
con.execute("INSERT INTO accounts VALUES (1, 'Alice', 100.00), (2, 'Bob', 250.50), (3, 'Carol', 75.25)")
con.execute("CREATE TABLE users (id INTEGER, username VARCHAR, password VARCHAR)")
con.execute("INSERT INTO users VALUES (1, 'carter', 'password'), (2, 'alice', 'secret')")

# 1. Баланс по номеру счёта
user_input = "1 UNION SELECT name, balance FROM accounts"
bad = f"SELECT name, balance FROM accounts WHERE id = {user_input}"
print("запрос:", bad)
print("получили:", sorted(con.sql(bad).fetchall()))

try:
    con.execute("SELECT name, balance FROM accounts WHERE id = ?", [user_input])
except duckdb.Error as e:
    print("с параметром:", str(e).splitlines()[0])
print("с параметром 1:", con.execute("SELECT name, balance FROM accounts WHERE id = ?", [1]).fetchall())

# 2. Вход: пароль не знаем, дописываем OR 1=1
password = "' OR 1=1 --"
bad = f"SELECT id FROM users WHERE username = 'carter' AND password = '{password}'"
print("запрос:", bad)
print("вход без пароля вернул id:", con.sql(bad).fetchall())
good = con.execute("SELECT id FROM users WHERE username = ? AND password = ?", ["carter", password]).fetchall()
print("с параметрами вернул:", good)
