# Все SQL-запросы страницы в одном прогоне: настоящий вывод для страницы.
from lec01_data import con

Q = {
 "sigma": "SELECT * FROM student WHERE GPA > 3.7",
 "sigma_and": "SELECT * FROM student WHERE GPA > 3.7 AND sizeHS < 1000",
 "sigma_pi": "SELECT sID, sName FROM student WHERE GPA > 3.7",
 "pi_bag": "SELECT major, decision FROM apply",
 "pi_set": "SELECT DISTINCT major, decision FROM apply ORDER BY major, decision",
 "cross": "SELECT count(*) AS n FROM student, apply",
 "cross_query": """SELECT DISTINCT sName, GPA
FROM student, apply
WHERE student.sID = apply.sID AND sizeHS > 1000 AND major = 'CS' AND decision = 'R'
ORDER BY sName""",
 "natural": """SELECT DISTINCT sName, GPA
FROM student NATURAL JOIN apply
WHERE sizeHS > 1000 AND major = 'CS' AND decision = 'R'
ORDER BY sName""",
 "natural3": """SELECT DISTINCT sName, GPA
FROM student NATURAL JOIN apply NATURAL JOIN college
WHERE sizeHS > 1000 AND major = 'CS' AND decision = 'R' AND enr > 20000
ORDER BY sName""",
 "theta": """SELECT count(*) AS n
FROM student JOIN apply ON student.sID = apply.sID""",
 "task1": """SELECT DISTINCT sID, sName
FROM student NATURAL JOIN apply
WHERE cName = 'Cornell' AND decision = 'Y'
ORDER BY sID""",
 "task2": """SELECT DISTINCT sName, cName, state
FROM student NATURAL JOIN apply NATURAL JOIN college
WHERE decision = 'R' AND enr > 20000
ORDER BY sName""",
}
for name, sql in Q.items():
    print(f"-- {name}")
    print(con.sql(sql))
