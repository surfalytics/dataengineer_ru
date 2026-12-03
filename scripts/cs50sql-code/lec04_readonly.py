# Представление нельзя менять: UPDATE, DELETE и INSERT дают ошибку.
# Менять нужно таблицу под ним, и представление сразу покажет новые данные.
import duckdb

con = duckdb.connect()
con.sql("CREATE TABLE books (id INTEGER, title VARCHAR, year INTEGER)")
con.sql("INSERT INTO books VALUES (34, 'Minor Detial', 2021), (39, 'The Perfect Nine', 2021)")
con.sql("CREATE VIEW books_2021 AS SELECT id, title FROM books WHERE year = 2021")

for sql in [
    "UPDATE books_2021 SET title = 'Minor Detail' WHERE id = 34",
    "DELETE FROM books_2021 WHERE id = 34",
    "INSERT INTO books_2021 VALUES (40, 'New Book')",
]:
    try:
        con.sql(sql)
    except duckdb.Error as e:
        print(sql.split()[0], "->", str(e).splitlines()[0])

con.sql("UPDATE books SET title = 'Minor Detail' WHERE id = 34")  # правим таблицу
print("После правки таблицы:", con.sql("SELECT title FROM books_2021 ORDER BY id").fetchall())
