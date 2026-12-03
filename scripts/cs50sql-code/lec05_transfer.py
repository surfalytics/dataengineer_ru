# Перевод денег одной транзакцией: другое соединение не видит промежуточных шагов.
import duckdb

con = duckdb.connect()
con.sql("""
    CREATE TABLE accounts (
        id INTEGER PRIMARY KEY,
        name VARCHAR NOT NULL,
        balance INTEGER NOT NULL CHECK (balance >= 0)
    )
""")
con.sql("INSERT INTO accounts VALUES (1, 'Alice', 10), (2, 'Bob', 20), (3, 'Charlie', 30)")
observer = con.cursor()  # второе соединение с той же базой


def balances(c):
    return c.sql("SELECT name, balance FROM accounts ORDER BY id").fetchall()


con.sql("BEGIN TRANSACTION")
con.sql("UPDATE accounts SET balance = balance + 10 WHERE id = 2")
print("внутри транзакции :", balances(con))
print("наблюдатель видит :", balances(observer))
con.sql("UPDATE accounts SET balance = balance - 10 WHERE id = 1")
con.sql("COMMIT")
print("после COMMIT      :", balances(observer))

print()
print("Теперь Alice хочет заплатить ещё 10, а у неё 0")
con.sql("BEGIN TRANSACTION")
con.sql("UPDATE accounts SET balance = balance + 10 WHERE id = 2")
try:
    con.sql("UPDATE accounts SET balance = balance - 10 WHERE id = 1")
except duckdb.ConstraintException as e:
    print("ошибка:", str(e).split(" on table")[0])
try:
    con.sql("SELECT 1")
except duckdb.TransactionException as e:
    print("до ROLLBACK:", str(e).split(": ")[-1])
con.sql("ROLLBACK")
print("после ROLLBACK    :", balances(observer))
