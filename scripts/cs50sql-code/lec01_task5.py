import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE books (id INTEGER, title VARCHAR)")
con.execute("CREATE TABLE ratings (book_id INTEGER, rating INTEGER)")
con.executemany(
    "INSERT INTO books VALUES (?, ?)",
    [(1, "Stone Garden"), (2, "Winter Atlas"), (3, "Heavy Water"), (4, "Salt Roads")],
)
con.executemany(
    "INSERT INTO ratings VALUES (?, ?)",
    [(1, 4), (1, 5), (1, 4), (2, 3), (2, 4), (3, 5), (3, 4), (3, 5), (3, 4),
     (4, 3), (4, 3), (4, 2)],
)


def good_books(min_avg):
    # Название, средняя оценка и число оценок. Только книги со средней >= min_avg
    return con.execute(
        """
        SELECT books.title, ROUND(AVG(ratings.rating), 2) AS average_rating,
               COUNT(*) AS ratings_count
        FROM books
        JOIN ratings ON ratings.book_id = books.id
        GROUP BY books.title
        HAVING AVG(ratings.rating) >= ?
        ORDER BY average_rating DESC, books.title
        """,
        [min_avg],
    ).fetchall()


print(good_books(4.0))
print(good_books(3.0))
