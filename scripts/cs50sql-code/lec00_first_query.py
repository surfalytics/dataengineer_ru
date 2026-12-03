# Первые запросы из Python: пакет duckdb вместо терминала SQLite
import duckdb

from lec00_books import connect

con = connect()

# 1. Результат запроса: список кортежей. Одна строка таблицы - один кортеж.
rows = con.execute(
    'SELECT "title", "rating" FROM "longlist" ORDER BY "rating" DESC LIMIT 3'
).fetchall()
for title, rating in rows:
    print(f"{rating:.2f}  {title}")

# 2. Значение для WHERE передаём отдельно: знак ? и список параметров.
min_rating = 4.1
count = con.execute(
    'SELECT COUNT(*) FROM "longlist" WHERE "rating" > ?', [min_rating]
).fetchone()[0]
print(f"Книг с рейтингом выше {min_rating}: {count}")

# 3. Опечатка в имени столбца: DuckDB сразу говорит об ошибке.
try:
    con.execute('SELECT "pubsliher" FROM "longlist"')
except duckdb.BinderException as error:
    print("Ошибка:", str(error).splitlines()[0])
