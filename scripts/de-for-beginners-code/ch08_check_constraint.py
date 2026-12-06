import duckdb

con = duckdb.connect()
con.execute("""
    CREATE TABLE student (
        student_id INTEGER PRIMARY KEY,
        email      VARCHAR UNIQUE,
        age        INTEGER NOT NULL CHECK (age BETWEEN 1 AND 120)
    )
""")
con.execute("INSERT INTO student VALUES (1, 'a@mail.com', 18)")

for row in [(2, 'b@mail.com', -3), (3, 'a@mail.com', 20)]:
    try:
        con.execute("INSERT INTO student VALUES (?, ?, ?)", row)
    except duckdb.ConstraintException as e:
        print("Отклонено:", str(e).splitlines()[0])

print("Строк в таблице:", con.execute("SELECT count(*) FROM student").fetchone()[0])
