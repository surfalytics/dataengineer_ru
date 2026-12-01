import math
from decimal import Decimal

# Десять платежей по 0,10, сложенные по одному
total = 0.0
for _ in range(10):
    total += 0.1
print("float сумма:", total)
print("total == 1.0:", total == 1.0)
print("isclose:", math.isclose(total, 1.0))

# Деньги: Decimal из строки, а не из float
money = Decimal("0")
for _ in range(10):
    money += Decimal("0.10")
print("Decimal сумма:", money)
print("money == 1:", money == Decimal("1"))

# Ловушка: Decimal(0.1) берёт уже неточный float
print("Decimal(0.1):", Decimal(0.1))

# Другой выход: целые копейки
cents = 0
for _ in range(10):
    cents += 10
print("копейки:", cents)
