import numpy as np

# Суммы платежей в копейках. Вместе они больше 2 147 483 647
payments = [1_500_000_000, 1_500_000_000, 100]

# Обычный int в Python не переполняется
print("python int: ", sum(payments))

# Столбец int32, как INT в базе данных: сумматор тоже int32
column = np.array(payments, dtype=np.int32)
print("numpy int32:", column.sum(dtype=np.int32))

# Тип пошире, как BIGINT
print("numpy int64:", column.sum(dtype=np.int64))

# Яркость пикселей в uint8: допустимы числа от 0 до 255
pixels = np.array([250, 10], dtype=np.uint8)
print("uint8 + 10: ", pixels + np.uint8(10))
