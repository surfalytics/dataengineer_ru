# Индекс: план запроса до и после CREATE INDEX
import random
import sqlite3
import time

random.seed(7)
con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT, birth INTEGER)")

# 300 000 придуманных людей и один Steve Carell
rows = [(i, f"Person {random.randrange(10**9)}", random.randrange(1900, 2010))
        for i in range(1, 300_001)]
rows[123_456] = (123_457, "Steve Carell", 1962)
con.executemany("INSERT INTO people VALUES (?, ?, ?)", rows)

QUERY = "SELECT * FROM people WHERE name = 'Steve Carell'"


def plan():
    return con.execute("EXPLAIN QUERY PLAN " + QUERY).fetchall()[0][3]


def best_time():
    best = 1.0
    for _ in range(5):
        start = time.perf_counter()
        con.execute(QUERY).fetchall()
        best = min(best, time.perf_counter() - start)
    return best


print("Без индекса:", plan())
slow = best_time()

con.execute("CREATE INDEX name_index ON people (name)")
print("С индексом :", plan())
fast = best_time()

print("Результат тот же:", con.execute(QUERY).fetchall())
print("Индекс быстрее в 10 раз и больше:", slow / fast > 10)
