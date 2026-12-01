# Лекция 0: двоичная система. Вес разряда — степень двойки.

def decimal_by_weights(digits, base):
    """Читаем число по разрядам справа налево: цифра * вес разряда."""
    total = 0
    weight = 1
    for digit in reversed(digits):
        total += int(digit) * weight
        weight *= base
    return total


# Десятичная система: 123 = 1*100 + 2*10 + 3*1
print("123 =", decimal_by_weights("123", 10))

# Три бита дают 8 комбинаций: от 0 до 7
for n in range(8):
    bits = format(n, "03b")
    print(bits, "=", decimal_by_weights(bits, 2))

# Один байт: 8 бит
print("00000101 =", decimal_by_weights("00000101", 2))
print("11111111 =", decimal_by_weights("11111111", 2))
print("Комбинаций в байте:", 2 ** 8)
print("Максимум в байте:", 2 ** 8 - 1)

# Пальцы одной руки: 5 бит (палец поднят или опущен)
print("Максимум на одной руке:", 2 ** 5 - 1)
