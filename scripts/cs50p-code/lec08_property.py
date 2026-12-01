# Свойства: setter проверяет значение при каждой записи
HOUSES = ["Gryffindor", "Hufflepuff", "Ravenclaw", "Slytherin"]


class Student:
    def __init__(self, name, house):
        self.name = name        # без подчёркивания: запись идёт через setter
        self.house = house

    def __str__(self):
        return f"{self.name} from {self.house}"

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, name):
        if not name:
            raise ValueError("Missing name")
        self._name = name

    @property
    def house(self):
        return self._house

    @house.setter
    def house(self, house):
        if house not in HOUSES:
            raise ValueError("Invalid house")
        self._house = house


student = Student("Harry", "Gryffindor")
student.house = "Hufflepuff"         # setter: значение прошло проверку
print(student)

for bad in ["Number Four, Privet Drive", ""]:
    try:
        student.house = bad
    except ValueError as err:
        print("отказ:", err)

try:
    Student("", "Gryffindor")        # __init__ тоже идёт через setter
except ValueError as err:
    print("отказ в __init__:", err)

student._house = "Number Four, Privet Drive"   # подчёркивание: только договорённость
print("в обход setter:", student)
