# Один студент тремя способами: кортеж, список, словарь


def student_tuple():
    return "Harry", "Gryffindor"          # кортеж: скобки необязательны


student = student_tuple()
print(student[0], "from", student[1])
try:
    student[1] = "Ravenclaw"              # кортеж менять нельзя
except TypeError as err:
    print("кортеж:", err)

student = ["Harry", "Gryffindor"]
student[1] = "Ravenclaw"                  # список менять можно
print("список:", student)

student = {"name": "Harry", "house": "Gryffindor"}
student["house"] = "Ravenclaw"            # словарь: обращаемся по ключу
print(f"словарь: {student['name']} from {student['house']}")

# Словарь не проверяет значения: сюда попадёт что угодно
bad = {"name": "", "house": "Number Four, Privet Drive"}
print("словарь принял:", bad)
