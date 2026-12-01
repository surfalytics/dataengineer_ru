# Метод класса: работает без объекта. Два примера: Hat и Student.from_line
HOUSES = ["Gryffindor", "Hufflepuff", "Ravenclaw", "Slytherin"]


class Hat:
    houses = HOUSES                       # переменная класса: одна на всех

    @classmethod
    def sort(cls, name):
        # вместо random: сумма кодов букв, так результат всегда одинаковый
        index = sum(map(ord, name)) % len(cls.houses)
        print(name, "is in", cls.houses[index])


Hat.sort("Harry")                         # объект Hat() не нужен
Hat.sort("Hermione")


class Student:
    def __init__(self, name, house):
        self.name = name
        self.house = house

    def __str__(self):
        return f"{self.name} from {self.house}"

    @classmethod
    def from_line(cls, line):
        name, house = line.strip().split(",")
        return cls(name, house)           # cls — это класс Student


student = Student.from_line("Harry,Gryffindor\n")
print(student)
print(type(student).__name__)
