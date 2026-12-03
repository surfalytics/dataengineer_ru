# Состояние гонки: Charlie с двух устройств переводит Alice по 30, а у него всего 30.
import duckdb

SETUP = """
    CREATE TABLE accounts (
        id INTEGER PRIMARY KEY,
        name VARCHAR NOT NULL,
        balance INTEGER NOT NULL CHECK (balance >= 0)
    );
    INSERT INTO accounts VALUES (1, 'Alice', 0), (2, 'Bob', 30), (3, 'Charlie', 30);
"""


def balances(c):
    return dict(c.sql("SELECT name, balance FROM accounts ORDER BY id").fetchall())


print("1. Без транзакций: проверка и перевод идут отдельными шагами")
con = duckdb.connect()
con.sql(SETUP)
one, two = con.cursor(), con.cursor()  # два устройства Charlie
seen = [d.sql("SELECT balance FROM accounts WHERE id = 3").fetchone()[0] for d in (one, two)]
for device, seen_balance in zip((one, two), seen):
    if seen_balance >= 30:  # проверка прошла: баланс 30
        device.sql("UPDATE accounts SET balance = balance + 30 WHERE id = 1")
        try:
            device.sql("UPDATE accounts SET balance = balance - 30 WHERE id = 3")
        except duckdb.ConstraintException:
            print("   второе списание отклонено, но 30 уже добавлены Alice")
print("  ", balances(con), "сумма:", sum(balances(con).values()))

print("2. В транзакциях: оба устройства начали до коммита друг друга")
con = duckdb.connect()
con.sql(SETUP)
one, two = con.cursor(), con.cursor()
for d in (one, two):
    d.sql("BEGIN TRANSACTION")
seen = [d.sql("SELECT balance FROM accounts WHERE id = 3").fetchone()[0] for d in (one, two)]
for name, device, seen_balance in (("первое", one, seen[0]), ("второе", two, seen[1])):
    if seen_balance < 30:
        continue
    try:
        device.sql("UPDATE accounts SET balance = balance + 30 WHERE id = 1")
        device.sql("UPDATE accounts SET balance = balance - 30 WHERE id = 3")
        device.sql("COMMIT")
        print(f"   {name} устройство: COMMIT")
    except duckdb.TransactionException as e:
        device.sql("ROLLBACK")
        print(f"   {name} устройство: ROLLBACK ({str(e).split(': ')[-1]})")
print("  ", balances(con), "сумма:", sum(balances(con).values()))
