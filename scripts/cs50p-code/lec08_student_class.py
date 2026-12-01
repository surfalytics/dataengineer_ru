# Класс Student: __init__, проверка через raise, __str__ и свой метод charm
HOUSES = ["Gryffindor", "Hufflepuff", "Ravenclaw", "Slytherin"]


class Student:
    def __init__(self, name, house, patronus=None):
        if not name:
            raise ValueError("Missing name")
        if house not in HOUSES:
            raise ValueError("Invalid house")
        self.name = name
        self.house = house
        self.patronus = patronus

    def __str__(self):
        return f"{self.name} from {self.house}"

    def charm(self):
        match self.patronus:
            case "Stag":
                return "олень"
            case "Otter":
                return "выдра"
            case _:
                return "просто искры"


harry = Student("Harry", "Gryffindor", "Stag")
ron = Student("Ron", "Gryffindor")
print(harry)                      # print вызывает __str__
print(harry.name, "|", harry.house)
print(harry.charm(), "|", ron.charm())

try:
    Student("", "Gryffindor")
except ValueError as err:
    print("ошибка:", err)
try:
    Student("Draco", "Mordor")
except ValueError as err:
    print("ошибка:", err)
