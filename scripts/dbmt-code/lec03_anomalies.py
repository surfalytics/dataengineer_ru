# Одно большое отношение apply: три аномалии, потом схема из пяти отношений
import duckdb

con = duckdb.connect()

# Анна (ssn 123): 3 колледжа x 2 школы x 2 хобби = 12 кортежей
con.sql("""
    CREATE TABLE apply AS
    SELECT 123 AS ssn, 'Anne' AS name, college, school, 'Palo Alto' AS city, hobby
    FROM (VALUES ('Stanford'), ('Berkeley'), ('MIT')) c(college),
         (VALUES ('Palo Alto High'), ('Gunn High')) s(school),
         (VALUES ('tennis'), ('trumpet')) h(hobby)
""")
print("кортежей про Анну:", con.sql("SELECT count(*) FROM apply").fetchone()[0])

# 1. Избыточность: сколько раз хранится каждый факт
facts = {
    "ssn 123 = Anne": "name = 'Anne'",
    "Анна училась в Palo Alto High": "school = 'Palo Alto High'",
    "Анна играет в теннис": "hobby = 'tennis'",
    "Анна подала в MIT": "college = 'MIT'",
}
for text, cond in facts.items():
    n = con.sql(f"SELECT count(*) FROM apply WHERE {cond}").fetchone()[0]
    print(f"{text}: в {n} кортежах")

# 2. Аномалия обновления: меняем trumpet на cornet только в части кортежей
con.sql("CREATE TABLE upd AS SELECT * FROM apply")
con.sql("""
    UPDATE upd SET hobby = 'cornet'
    WHERE hobby = 'trumpet' AND school = 'Palo Alto High'
""")
print("хобби Анны после правки:", sorted(r[0] for r in con.sql("SELECT DISTINCT hobby FROM upd").fetchall()))

# 3. Аномалия удаления: у Боба единственное хобби surfing
con.sql("INSERT INTO apply VALUES (456, 'Bob', 'Stanford', 'Gunn High', 'Palo Alto', 'surfing')")
print("студентов до удаления:", con.sql("SELECT count(DISTINCT ssn) FROM apply").fetchone()[0])
con.sql("DELETE FROM apply WHERE hobby = 'surfing'")
print("студентов после удаления surfing:", con.sql("SELECT count(DISTINCT ssn) FROM apply").fetchone()[0])

# Схема из пяти отношений: ни избыточности, ни аномалий
con.sql("INSERT INTO apply VALUES (456, 'Bob', 'Stanford', 'Gunn High', 'Palo Alto', 'surfing')")
con.sql("CREATE TABLE student AS SELECT DISTINCT ssn, name FROM apply")
con.sql("CREATE TABLE applied AS SELECT DISTINCT ssn, college FROM apply")
con.sql("CREATE TABLE attended AS SELECT DISTINCT ssn, school FROM apply")
con.sql("CREATE TABLE located AS SELECT DISTINCT school, city FROM apply")
con.sql("CREATE TABLE hobbies AS SELECT DISTINCT ssn, hobby FROM apply")
for t in ["student", "applied", "attended", "located", "hobbies"]:
    print(f"{t}: {con.sql(f'SELECT count(*) FROM {t}').fetchone()[0]} кортежей")

# Соединяем части: получаем исходные данные без потерь и без лишнего
back = """
    SELECT ssn, name, college, school, city, hobby
    FROM student JOIN applied USING (ssn) JOIN attended USING (ssn)
         JOIN located USING (school) JOIN hobbies USING (ssn)
"""
lost = con.sql(f"SELECT * FROM apply EXCEPT ({back})").fetchall()
extra = con.sql(f"({back}) EXCEPT SELECT * FROM apply").fetchall()
print("потеряно:", len(lost), "лишнего:", len(extra))
