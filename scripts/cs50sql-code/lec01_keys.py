import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE books (id INTEGER PRIMARY KEY, title VARCHAR)")
con.execute("""
    CREATE TABLE ratings (
        book_id INTEGER REFERENCES books (id),
        rating INTEGER
    )
""")
con.execute("INSERT INTO books VALUES (1, 'Stone Garden'), (2, 'Winter Atlas')")
con.execute("INSERT INTO ratings VALUES (1, 5), (1, 4), (2, 3)")


def try_sql(label, sql):
    # Выполняем команду и показываем, что ответила база
    try:
        con.execute(sql)
        print(label, "-> ok")
    except duckdb.ConstraintException as e:
        print(label, "->", type(e).__name__)
        print("   ", str(e).splitlines()[0])


try_sql("оценка для книги 1", "INSERT INTO ratings VALUES (1, 3)")
try_sql("оценка для книги 99", "INSERT INTO ratings VALUES (99, 3)")
try_sql("вторая книга с id 1", "INSERT INTO books VALUES (1, 'Another')")

rows = con.execute(
    "SELECT rating FROM ratings WHERE book_id = ? ORDER BY rating", [1]
).fetchall()
print("оценки книги 1:", [r[0] for r in rows])
