# Задание 5: отчёт о пропусках. Для каждого столбца: сколько в нём NULL.
from lec00_books import connect

con = connect()
total = con.execute('SELECT COUNT(*) FROM "longlist"').fetchone()[0]
columns = [row[0] for row in con.execute('DESCRIBE "longlist"').fetchall()]

print(f"Всего строк: {total}")
for column in columns:
    # COUNT(*) считает все строки, COUNT("столбец") - только те, где не NULL
    query = f'SELECT COUNT(*) - COUNT("{column}") FROM "longlist"'
    nulls = con.execute(query).fetchone()[0]
    print(f"{column:<10} NULL: {nulls}")
