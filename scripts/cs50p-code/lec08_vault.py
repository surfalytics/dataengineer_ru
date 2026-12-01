# Перегрузка оператора +: метод __add__
class Vault:
    def __init__(self, galleons=0, sickles=0, knuts=0):
        self.galleons = galleons
        self.sickles = sickles
        self.knuts = knuts

    def __str__(self):
        return f"{self.galleons} Galleons, {self.sickles} Sickles, {self.knuts} Knuts"

    def __add__(self, other):             # self слева от +, other справа
        return Vault(
            self.galleons + other.galleons,
            self.sickles + other.sickles,
            self.knuts + other.knuts,
        )


potter = Vault(100, 50, 25)
weasley = Vault(25, 50, 100)
print(potter)
print(weasley)
print(potter + weasley)                   # то же, что potter.__add__(weasley)
try:
    potter + "text"                       # справа не Vault: other.galleons нет
except AttributeError as err:
    print("ошибка:", err)
