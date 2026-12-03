# Данные примера: три отношения «приём в колледжи». Сохраните как lec01_data.py.
import duckdb

SETUP = """
CREATE TABLE college(cName VARCHAR, state VARCHAR, enr INTEGER);
INSERT INTO college VALUES
  ('Stanford', 'CA', 15000), ('Berkeley', 'CA', 36000),
  ('MIT', 'MA', 10000), ('Cornell', 'NY', 21000);
CREATE TABLE student(sID INTEGER, sName VARCHAR, GPA DOUBLE, sizeHS INTEGER);
INSERT INTO student VALUES
  (123, 'Amy', 3.9, 1000), (234, 'Bob', 3.6, 1500), (345, 'Craig', 3.5, 500),
  (567, 'Edward', 2.9, 2000), (678, 'Fay', 3.8, 200), (765, 'Jay', 2.9, 1500),
  (876, 'Irene', 3.9, 400);
CREATE TABLE apply(sID INTEGER, cName VARCHAR, major VARCHAR, decision VARCHAR);
INSERT INTO apply VALUES
  (123, 'Stanford', 'CS', 'Y'), (123, 'Stanford', 'EE', 'R'), (123, 'Berkeley', 'CS', 'Y'),
  (234, 'Berkeley', 'CS', 'R'), (345, 'MIT', 'bioengineering', 'Y'), (345, 'Cornell', 'CS', 'Y'),
  (567, 'Stanford', 'CS', 'R'), (678, 'Stanford', 'history', 'Y'), (765, 'Cornell', 'CS', 'R'),
  (765, 'Cornell', 'history', 'Y'), (876, 'MIT', 'biology', 'Y');
"""

con = duckdb.connect()  # база в памяти
con.execute(SETUP)

if __name__ == "__main__":
    for t in ("college", "student", "apply"):
        print(t, con.sql(f"SELECT count(*) FROM {t}").fetchone()[0])
