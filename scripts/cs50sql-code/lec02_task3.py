# Задание 3: схема сама защищает данные
import duckdb

con = duckdb.connect()
con.execute("""
CREATE TABLE readers (id INTEGER, name VARCHAR NOT NULL, PRIMARY KEY (id));
CREATE TABLE books (id INTEGER, title VARCHAR NOT NULL UNIQUE, PRIMARY KEY (id));
CREATE TABLE loans (
    id INTEGER, reader_id INTEGER, book_id INTEGER,
    loaned_on DATE NOT NULL DEFAULT current_date,
    PRIMARY KEY (id),
    FOREIGN KEY (reader_id) REFERENCES readers(id),
    FOREIGN KEY (book_id) REFERENCES books(id)
);
INSERT INTO readers VALUES (1, 'Anna');
INSERT INTO books VALUES (1, 'Dune');
""")

bad = [
    "INSERT INTO readers VALUES (1, 'Boris')",
    "INSERT INTO readers VALUES (2, NULL)",
    "INSERT INTO books VALUES (2, 'Dune')",
    "INSERT INTO loans (id, reader_id, book_id) VALUES (1, 99, 1)",
]
for sql in bad:
    try:
        con.execute(sql)
        print("прошло:", sql)
    except duckdb.ConstraintException as e:
        print(str(e).splitlines()[0])
