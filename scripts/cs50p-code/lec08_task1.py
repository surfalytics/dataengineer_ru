# Задача 1: товар с проверкой цены через property
class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price                # идёт через setter

    def __str__(self):
        return f"{self.name}: {self.price:.2f}"

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, price):
        if price < 0:
            raise ValueError("Price must not be negative")
        self._price = price


item = Product("Notebook", 3.5)
print(item)
item.price = 4
print(item)
try:
    item.price = -1
except ValueError as err:
    print("отказ:", err)
try:
    Product("Pen", -0.5)
except ValueError as err:
    print("отказ в __init__:", err)
