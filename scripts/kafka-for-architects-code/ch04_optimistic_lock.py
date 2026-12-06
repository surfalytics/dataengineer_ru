"""Глава 4: два consumer обновляют один агрегат. Потерянное обновление и optimistic locking.
Kafka не нужна: показана только логика записи в базу (SQLite в памяти).
Запуск: python3 -I scripts/kafka-for-architects-code/ch04_optimistic_lock.py"""
import sqlite3


def fresh_db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE agg (customer_id INT PRIMARY KEY, city TEXT, tx_total INT, version INT)")
    db.execute("INSERT INTO agg VALUES (123, 'unknown', 0, 1)")
    return db


def read(db):
    return db.execute("SELECT city, tx_total, version FROM agg WHERE customer_id = 123").fetchone()


print("== Без блокировки: Y затирает обновление X ==")
db = fresh_db()
x = read(db)  # X (profiles) прочитал агрегат
y = read(db)  # Y (transactions) прочитал тот же агрегат
db.execute("UPDATE agg SET city = ?, tx_total = ? WHERE customer_id = 123", ("Berlin", x[1]))
db.execute("UPDATE agg SET city = ?, tx_total = ? WHERE customer_id = 123", (y[0], y[1] + 150))
print("итог:", read(db)[:2], "- город Berlin потерян")

print("\n== С optimistic locking: обновление только если version не изменилась ==")
db = fresh_db()


def update(field, value, seen_version):
    sql = f"UPDATE agg SET {field} = ?, version = version + 1 WHERE customer_id = 123 AND version = ?"
    return db.execute(sql, (value, seen_version)).rowcount == 1


x = read(db)
y = read(db)
print("X пишет город:", "ok" if update("city", "Berlin", x[2]) else "конфликт")
ok = update("tx_total", y[1] + 150, y[2])
print("Y пишет сумму:", "ok" if ok else "конфликт, version уже другая, читаем заново")
if not ok:
    y = read(db)
    print("Y повторяет:", "ok" if update("tx_total", y[1] + 150, y[2]) else "конфликт")
print("итог:", read(db))
