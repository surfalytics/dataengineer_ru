# Задача 2: Money с методом класса и оператором +
class Money:
    def __init__(self, cents=0):
        self.cents = cents                # храним целые центы, без float

    @classmethod
    def from_text(cls, text):
        whole, _, frac = text.partition(".")
        return cls(int(whole) * 100 + int((frac + "00")[:2]))

    def __add__(self, other):
        return Money(self.cents + other.cents)

    def __str__(self):
        return f"{self.cents // 100}.{self.cents % 100:02d}"


lines = ["17,alice,19.90", "18,bob,5.5", "19,alice,20"]
total = Money()
for line in lines:
    order_id, customer, amount = line.split(",")
    total = total + Money.from_text(amount)
print("сумма:", total)
print(Money.from_text("0.05"))
