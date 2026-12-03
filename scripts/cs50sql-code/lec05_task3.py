# Задание 3: функция transfer. Проверка и перевод идут в одной транзакции.
import duckdb

con = duckdb.connect()
con.sql("""
    CREATE TABLE accounts (
        id INTEGER PRIMARY KEY,
        name VARCHAR NOT NULL,
        balance INTEGER NOT NULL CHECK (balance >= 0)
    )
""")
con.sql("INSERT INTO accounts VALUES (1, 'Alice', 0), (2, 'Bob', 30), (3, 'Charlie', 30)")


def transfer(c, src, dst, amount):
    """Переводит деньги. Возвращает 'ok', 'мало денег' или 'конфликт'."""
    c.sql("BEGIN TRANSACTION")
    try:
        balance = c.sql("SELECT balance FROM accounts WHERE id = ?", params=[src]).fetchone()[0]
        if balance < amount:
            c.sql("ROLLBACK")
            return "мало денег"
        c.sql("UPDATE accounts SET balance = balance + ? WHERE id = ?", params=[amount, dst])
        c.sql("UPDATE accounts SET balance = balance - ? WHERE id = ?", params=[amount, src])
        c.sql("COMMIT")
        return "ok"
    except duckdb.TransactionException:
        c.sql("ROLLBACK")
        return "конфликт"


# Два устройства Charlie. Второе начинает транзакцию, пока первое ещё не закончило.
first, second = con.cursor(), con.cursor()
second.sql("BEGIN TRANSACTION")
second.sql("SELECT balance FROM accounts WHERE id = 3").fetchone()
print("первое устройство :", transfer(first, 3, 1, 30))
try:
    second.sql("UPDATE accounts SET balance = balance + 30 WHERE id = 1")
    print("второе устройство : ok")
except duckdb.TransactionException:
    second.sql("ROLLBACK")
    print("второе устройство : конфликт")
print("повтор второго    :", transfer(second, 3, 1, 30))
print(con.sql("SELECT name, balance FROM accounts ORDER BY id").fetchall())
