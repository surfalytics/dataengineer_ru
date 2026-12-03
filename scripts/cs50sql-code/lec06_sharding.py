# Деление таблицы между тремя серверами: по диапазону ключа и по первой букве имени
import random
import duckdb

shards = [duckdb.connect() for _ in range(3)]
for con in shards:
    con.execute("CREATE TABLE users (id INTEGER, name VARCHAR)")

# 3000 строк: ключи 1..3000 идут на сервер 0, 1 или 2 по диапазону
for user_id in range(1, 3001):
    shard = (user_id - 1) // 1000
    shards[shard].execute("INSERT INTO users VALUES (?, ?)", [user_id, f"user{user_id}"])
print("строк на серверах:", [c.sql("SELECT count(*) FROM users").fetchone()[0] for c in shards])

# Нагрузка: 70% запросов попадает в ключи 1001..2000
rng = random.Random(7)
requests = [rng.randint(1001, 2000) if rng.random() < 0.7 else rng.randint(1, 3000) for _ in range(3000)]
load = [0, 0, 0]
for user_id in requests:
    load[(user_id - 1) // 1000] += 1
print("запросов на серверах:", load, "<- hotspot: сервер 1")

# Тот же набор запросов, но ключ делится по остатку: id % 3
load_mod = [0, 0, 0]
for user_id in requests:
    load_mod[user_id % 3] += 1
print("запросов при id % 3: ", load_mod)

# Шардинг по первой букве имени
def letter_shard(name):
    first = name[0].upper()
    return 0 if first <= "I" else 1 if first <= "R" else 2

names = ["Alice", "Bob", "Carol", "Heidi", "Ivan", "John", "Mallory", "Oscar", "Peggy", "Rita", "Sam", "Trent", "Zoe"]
print("по буквам:", {n: letter_shard(n) for n in names})

# Один сервер упал, а копий нет: строки 1001..2000 недоступны
alive = [0, 2]
available = sum(shards[i].sql("SELECT count(*) FROM users").fetchone()[0] for i in alive)
print(f"сервер 1 упал: доступно {available} из 3000 строк")
