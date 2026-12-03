import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE authors (id INTEGER, name VARCHAR)")
con.execute("CREATE TABLE books (id INTEGER, title VARCHAR)")
con.execute("CREATE TABLE authored (author_id INTEGER, book_id INTEGER)")
con.execute("INSERT INTO authors VALUES (14, 'Laurent Vidal'), (15, 'Ngozi Ade')")
# Две разные книги с одним названием
con.execute("INSERT INTO books VALUES (5, 'Quiet Party'), (6, 'Quiet Party')")
con.execute("INSERT INTO authored VALUES (14, 5), (15, 6)")

inner = """
    SELECT author_id FROM authored
    WHERE book_id IN (SELECT id FROM books WHERE title = 'Quiet Party')
"""
with_equals = f"SELECT name FROM authors WHERE id = ({inner})"
with_in = f"SELECT name FROM authors WHERE id IN ({inner}) ORDER BY name"

try:
    con.execute(with_equals).fetchall()
except duckdb.Error as e:
    print("со знаком =:", type(e).__name__)
    print("   ", str(e).splitlines()[0])

print("с IN:", [r[0] for r in con.execute(with_in).fetchall()])
