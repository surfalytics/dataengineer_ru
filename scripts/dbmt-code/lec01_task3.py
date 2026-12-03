# Задача 3: естественное соединение равно проекции над выбором над декартовым произведением.
from lec01_data import con

natural = "SELECT * FROM student NATURAL JOIN apply"
# Так то же самое пишет определение: ×, затем σ по равенству sID, затем π без дубля столбца.
rewrite = """
SELECT student.sID, sName, GPA, sizeHS, cName, major, decision
FROM student, apply
WHERE student.sID = apply.sID
"""

only_left = con.sql(f"SELECT * FROM ({natural}) EXCEPT SELECT * FROM ({rewrite})").fetchall()
only_right = con.sql(f"SELECT * FROM ({rewrite}) EXCEPT SELECT * FROM ({natural})").fetchall()
print("строк в соединении:", con.sql(natural).shape[0])
print("есть только слева:", len(only_left))
print("есть только справа:", len(only_right))
