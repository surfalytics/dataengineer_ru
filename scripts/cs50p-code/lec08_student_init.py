# Класс Student: __init__ задаёт атрибуты, raise останавливает плохие данные
HOUSES = ["Gryffindor", "Hufflepuff", "Ravenclaw", "Slytherin"]


class Student:
    def __init__(self, name, house):
        if not name:
            raise ValueError("Missing name")
        if house not in HOUSES:
            raise ValueError("Invalid house")
        self.name = name              # self — тот самый новый объект
        self.house = house


student = Student("Harry", "Gryffindor")    # Python вызывает __init__ сам
print(f"{student.name} from {student.house}")
print(type(student).__name__)

for name, house in [("", "Gryffindor"), ("Draco", "Mordor")]:
    try:
        Student(name, house)
    except ValueError as err:
        print("ошибка:", err)
