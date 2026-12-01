# Вызывающий код ловит ValueError из класса и просит ввод ещё раз
HOUSES = ["Gryffindor", "Hufflepuff", "Ravenclaw", "Slytherin"]


class Student:
    def __init__(self, name, house):
        if not name:
            raise ValueError("Missing name")
        if house not in HOUSES:
            raise ValueError("Invalid house")
        self.name = name
        self.house = house


def get_student(answers):
    while True:
        name, house = next(answers)       # вместо input(): ответы взяты из списка
        try:
            return Student(name, house)
        except ValueError as err:
            print("ещё раз:", err)


answers = iter([("", "Gryffindor"), ("Harry", "Mordor"), ("Harry", "Gryffindor")])
student = get_student(answers)
print("принят:", student.name, student.house)
