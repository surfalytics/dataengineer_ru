# Задание 3: четыре отношения «один факт о колледже» собираем в одно
import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE college_state AS SELECT * FROM (VALUES ('Stanford', 'CA'), ('MIT', 'MA')) t(name, state)")
con.execute("CREATE TABLE college_size AS SELECT * FROM (VALUES ('Stanford', 7000), ('MIT', 4500)) t(name, students)")
con.execute("CREATE TABLE college_sat AS SELECT * FROM (VALUES ('Stanford', 1500), ('MIT', 1540)) t(name, avg_sat)")
con.execute("CREATE TABLE college_gpa AS SELECT * FROM (VALUES ('Stanford', 3.9), ('MIT', 3.95)) t(name, avg_gpa)")

# У всех четырёх отношений один ключ name: их можно слить, ключ не меняется
con.execute("""CREATE TABLE college AS
    SELECT name, state, students, avg_sat, avg_gpa
    FROM college_state JOIN college_size USING (name)
         JOIN college_sat USING (name) JOIN college_gpa USING (name)""")
print(con.execute("SELECT * FROM college ORDER BY name").fetchall())
print("name остаётся ключом:", con.execute("SELECT count(*) = count(DISTINCT name) FROM college").fetchone()[0])

def joins(query):
    plan = " ".join(row[1] for row in con.execute("EXPLAIN " + query).fetchall())
    return plan.count("HASH_JOIN")

before = """SELECT * FROM college_state JOIN college_size USING (name)
            JOIN college_sat USING (name) JOIN college_gpa USING (name)"""
print("соединений для полной карточки колледжа, до:", joins(before))
print("соединений для полной карточки колледжа, после:", joins("SELECT * FROM college"))
