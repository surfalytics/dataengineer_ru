# __str__ для пользователя, __repr__ для разработчика
class Order:
    def __init__(self, order_id, amount):
        self.order_id = order_id
        self.amount = amount

    def __str__(self):
        return f"Заказ {self.order_id} на сумму {self.amount:.2f}"

    def __repr__(self):
        return f"Order(order_id={self.order_id!r}, amount={self.amount!r})"


class Plain:
    pass


order = Order(17, 19.9)
print(order)                  # print и f-строка берут __str__
print(f"{order}")
print(repr(order))            # repr берёт __repr__
print([order])                # внутри списка Python показывает __repr__
print(repr(Plain()).split(" at ")[0] + " at 0x...>")   # класс без этих методов
