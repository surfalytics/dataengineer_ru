# Переменная класса общая для всех объектов. Изменяемое значение в ней опасно
class Student:
    school = "Hogwarts"           # переменная класса: одна на всех
    marks = []                    # ловушка: один список на всех студентов

    def __init__(self, name):
        self.name = name


class FixedStudent:
    school = "Hogwarts"

    def __init__(self, name):
        self.name = name
        self.marks = []           # у каждого объекта свой список


harry, ron = Student("Harry"), Student("Ron")
harry.marks.append(5)
print(ron.marks)                  # у Рона тоже появилась оценка Гарри
print(harry.school, Student.school)

harry, ron = FixedStudent("Harry"), FixedStudent("Ron")
harry.marks.append(5)
print(ron.marks, harry.marks)
