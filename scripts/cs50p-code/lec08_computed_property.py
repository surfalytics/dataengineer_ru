# Свойство без setter: значение считается и доступно только для чтения
class Order:
    def __init__(self, prices):
        self.prices = prices

    @property
    def total(self):
        return round(sum(self.prices), 2)


order = Order([19.9, 5.5, 20])
print(order.total)
order.prices.append(10)       # изменили данные: свойство посчитает заново
print(order.total)
try:
    order.total = 100         # setter не задан
except AttributeError as err:
    print("ошибка:", err)
