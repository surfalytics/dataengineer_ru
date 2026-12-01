# Наследование: Wizard -> Student и Professor. И иерархия исключений
class Wizard:
    def __init__(self, name):
        if not name:
            raise ValueError("Missing name")
        self.name = name


class Student(Wizard):
    def __init__(self, name, house):
        super().__init__(name)            # проверку имени делает родитель
        self.house = house


class Professor(Wizard):
    def __init__(self, name, subject):
        super().__init__(name)
        self.subject = subject


harry = Student("Harry", "Gryffindor")
snape = Professor("Severus", "Defense Against the Dark Arts")
print(harry.name, harry.house)
print(snape.name, snape.subject)
print(isinstance(harry, Student), isinstance(harry, Wizard), isinstance(harry, Professor))

try:
    Professor("", "Potions")
except ValueError as err:
    print("ошибка от родителя:", err)

# Исключения тоже наследуют друг от друга
print([c.__name__ for c in ValueError.__mro__])
print([c.__name__ for c in KeyError.__mro__])
try:
    {"a": 1}["b"]
except LookupError as err:                # ловим родителя KeyError
    print("поймали LookupError:", repr(err))


class InvalidHouse(ValueError):           # своё исключение: потомок ValueError
    pass


try:
    raise InvalidHouse("Mordor")
except ValueError as err:
    print("InvalidHouse поймано как ValueError:", err)
