# Проверка кратности: сколько связей у каждого объекта класса
import duckdb


def violations(con, parent, pk, link, lk, lo, hi):
    """Объекты класса `parent`, у которых число связей вне диапазона lo..hi."""
    sql = f"""
        SELECT p.{pk}, count(l.{lk}) AS n
        FROM {parent} p LEFT JOIN {link} l ON l.{lk} = p.{pk}
        GROUP BY p.{pk}
        HAVING count(l.{lk}) NOT BETWEEN {lo} AND {hi}
        ORDER BY 1"""
    return con.sql(sql).fetchall()


if __name__ == "__main__":
    con = duckdb.connect()  # база в памяти
    con.sql("CREATE TABLE student (student_id INTEGER, name VARCHAR)")
    con.sql("CREATE TABLE college (college_name VARCHAR)")
    con.sql("CREATE TABLE applied (student_id INTEGER, college_name VARCHAR)")
    con.sql("INSERT INTO student VALUES (1,'Аня'),(2,'Борис'),(3,'Вера'),(4,'Глеб'),(5,'Дана'),(6,'Егор')")
    con.sql("INSERT INTO college VALUES ('MIT'),('Stanford'),('Yale'),('Rice'),('Brown')")
    con.sql("""INSERT INTO applied VALUES
        (1,'MIT'),(1,'Stanford'),(1,'Yale'),(1,'Rice'),
        (2,'MIT'),(2,'Stanford'),(3,'MIT'),(4,'Stanford'),(4,'Yale'),(5,'MIT')""")

    print("Студенты вне 1..3:", violations(con, "student", "student_id", "applied", "student_id", 1, 3))
    print("Колледжи вне 0..3:", violations(con, "college", "college_name", "applied", "college_name", 0, 3))
