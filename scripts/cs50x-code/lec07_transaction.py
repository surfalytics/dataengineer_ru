# Транзакция: либо все шаги, либо ни одного
import sqlite3


def make_db(**options):
    con = sqlite3.connect(":memory:", **options)
    con.execute("CREATE TABLE accounts (name TEXT, balance INTEGER CHECK (balance >= 0))")
    con.execute("INSERT INTO accounts VALUES ('alice', 100), ('bob', 50)")
    con.commit()  # начальные данные сохранены
    return con


def balances(con):
    return dict(con.execute("SELECT name, balance FROM accounts ORDER BY name"))


def transfer(con, amount):
    # сначала зачисляем bob, потом списываем у alice
    con.execute("UPDATE accounts SET balance = balance + ? WHERE name = 'bob'", (amount,))
    con.execute("UPDATE accounts SET balance = balance - ? WHERE name = 'alice'", (amount,))


# 1. Без транзакции: каждая команда сохраняется сразу
con = make_db(isolation_level=None)
try:
    transfer(con, 150)  # у alice только 100: второй шаг упадёт
except sqlite3.IntegrityError as error:
    print("Ошибка:", error)
print("Без транзакции:", balances(con), "(деньги появились из ничего)")

# 2. В транзакции: при ошибке откатываем всё
con = make_db()
try:
    with con:  # BEGIN ... COMMIT, а при исключении ROLLBACK
        transfer(con, 150)
except sqlite3.IntegrityError:
    pass
print("С транзакцией :", balances(con), "(как было)")
