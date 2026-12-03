# Задание 4: печатаем схему базы из служебных таблиц DuckDB
import duckdb

def show_schema(con):
    tables = con.execute("SELECT table_name FROM duckdb_tables() ORDER BY table_name").fetchall()
    for (table,) in tables:
        print(table)
        cols = con.execute("""
            SELECT column_name, data_type, is_nullable, column_default
            FROM information_schema.columns
            WHERE table_name = ? ORDER BY ordinal_position""", [table]).fetchall()
        for name, dtype, nullable, default in cols:
            flags = "" if nullable == "YES" else " NOT NULL"
            extra = f" DEFAULT {default}" if default else ""
            print(f"  {name} {dtype}{flags}{extra}")

con = duckdb.connect()
con.execute("""
CREATE TABLE books (id INTEGER, title VARCHAR NOT NULL UNIQUE, PRIMARY KEY (id));
CREATE TABLE loans (
    id INTEGER, book_id INTEGER,
    loaned_on DATE NOT NULL DEFAULT current_date,
    PRIMARY KEY (id),
    FOREIGN KEY (book_id) REFERENCES books(id)
);
""")
show_schema(con)
