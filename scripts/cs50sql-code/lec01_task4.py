import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE authors (id INTEGER, name VARCHAR)")
con.execute("CREATE TABLE books (id INTEGER, title VARCHAR)")
con.execute("CREATE TABLE authored (author_id INTEGER, book_id INTEGER)")
con.executemany(
    "INSERT INTO authors VALUES (?, ?)",
    [(10, "Eva Marsh"), (13, "Olga Reiter"), (16, "Fernanda Roa")],
)
con.executemany(
    "INSERT INTO books VALUES (?, ?)",
    [(1, "Stone Garden"), (2, "Winter Atlas"), (3, "Heavy Water"),
     (4, "Salt Roads"), (7, "Sand Letters")],
)
con.executemany(
    "INSERT INTO authored VALUES (?, ?)",
    [(10, 1), (13, 2), (16, 3), (13, 4), (16, 7)],
)


def titles_by_author(name):
    # Имя автора передаём параметром ?, а не склеиваем в строку
    rows = con.execute(
        """
        SELECT title
        FROM books
        WHERE id IN (
            SELECT book_id
            FROM authored
            WHERE author_id IN (SELECT id FROM authors WHERE name = ?)
        )
        ORDER BY title
        """,
        [name],
    ).fetchall()
    return [row[0] for row in rows]


for name in ["Olga Reiter", "Fernanda Roa", "Nobody"]:
    print(name, "->", titles_by_author(name))
