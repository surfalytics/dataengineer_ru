# Задание 4: сливаем отношения с одним ключом. Когда BCNF ломается?
from lec07_checker import first_violation

# N=name, S=state, Z=students, A=avg_sat, G=avg_gpa, R=region
college = [("N", "SZAG")]
print("college(N, S, Z, A, G):", first_violation("NSZAG", college) or "BCNF")

# Добавили регион: он определяется штатом
college_region = [("N", "SZAGR"), ("S", "R")]
print("college с регионом:", first_violation("NSZAGR", college_region) or "BCNF")
