# Задание 4: реляционная алгебра через Python API DuckDB.
# Каждый метод отношения — это оператор алгебры.
import duckdb

con = duckdb.connect()
con.execute("""
    CREATE TABLE college (cname VARCHAR, state VARCHAR, enrollment INT);
    INSERT INTO college VALUES
        ('Stanford', 'CA', 15000), ('Berkeley', 'CA', 36000), ('MIT', 'MA', 10000),
        ('Cornell', 'NY', 21000), ('Washington', 'WA', 30000);
    CREATE TABLE student (sid INT, sname VARCHAR, gpa DOUBLE);
    INSERT INTO student VALUES
        (123, 'Amy', 3.9), (234, 'Bob', 3.6), (345, 'Craig', 3.5),
        (456, 'Doris', 3.7), (567, 'Washington', 3.7), (789, 'Gary', 3.4);
    CREATE TABLE apply (sid INT, cname VARCHAR, major VARCHAR, decision VARCHAR);
    INSERT INTO apply VALUES
        (123, 'Stanford', 'CS', 'Y'), (123, 'Berkeley', 'CS', 'Y'), (123, 'Cornell', 'EE', 'N'),
        (234, 'Berkeley', 'biology', 'N'), (345, 'Cornell', 'CS', 'Y'),
        (345, 'Cornell', 'bioengineering', 'Y'), (456, 'Stanford', 'CS', 'Y');
""")

student = con.table("student")
applied = con.table("apply")

# Имена студентов, которые никуда не подавали: разность, соединение назад, проекция
no_apply_ids = student.project("sid").except_(applied.project("sid"))
no_apply_names = no_apply_ids.set_alias("ids").join(student, "sid").project("sname").order("sname")
print("не подавали:", [row[0] for row in no_apply_names.fetchall()])

# Пары колледжей одного штата: переименование (set_alias), соединение, условие
c1 = con.table("college").set_alias("c1")
c2 = con.table("college").set_alias("c2")
pairs = c1.join(c2, "c1.state = c2.state AND c1.cname < c2.cname").project(
    "c1.cname AS name1, c2.cname AS name2, c1.state"
)
print("пары:", pairs.fetchall())
