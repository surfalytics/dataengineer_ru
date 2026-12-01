# SQL injection: склейка строк против заполнителя ?
import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE users (username TEXT, password TEXT)")
# В учебном примере пароль лежит открытым текстом. В жизни храните только хеш.
con.execute("INSERT INTO users VALUES ('malan@harvard.edu', 's3cret')")


def login_bad(username, password):
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    print("  запрос:", query)
    return len(con.execute(query).fetchall()) > 0


def login_good(username, password):
    query = "SELECT * FROM users WHERE username = ? AND password = ?"
    return len(con.execute(query, (username, password)).fetchall()) > 0


attack = "malan@harvard.edu'--"

print("Склейка строк, верный пароль:")
print("  вошли:", login_bad("malan@harvard.edu", "s3cret"))
print("Склейка строк, атака без пароля:")
print("  вошли:", login_bad(attack, "не знаю пароль"))
print("Заполнитель ?, та же атака:")
print("  вошли:", login_good(attack, "не знаю пароль"))
