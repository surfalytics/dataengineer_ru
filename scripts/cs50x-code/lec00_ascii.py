# Лекция 0: буквы как числа. ASCII и Unicode.

# Буква <-> число
print("A =", ord("A"), " B =", ord("B"), " a =", ord("a"))
print("A в двоичной записи:", format(ord("A"), "08b"))
print("Цифра '5' — это код", ord("5"), ", а не число 5")

# Сообщение из трёх байтов: 72, 73, 33
codes = [72, 73, 33]
print("72 73 33 ->", "".join(chr(code) for code in codes))

# Три раунда с добровольцами: каждая строка — один байт
for byte in ["01000010", "01001111", "01010111"]:
    number = int(byte, 2)
    print(byte, "=", number, "->", chr(number))

# Строчная буква отстоит от заглавной на 32
print("a - A =", ord("a") - ord("A"))

# Unicode: эмодзи занимает несколько байтов
emoji = "\U0001F602"  # лицо со слезами радости
data = emoji.encode("utf-8")
print("Номер символа в Unicode:", hex(ord(emoji)))
print("Байты в UTF-8:", list(data))
print("Те же 4 байта как одно число:", int.from_bytes(data, "big"))
print("Байтов на символ: A =", len("A".encode("utf-8")),
      ", Я =", len("Я".encode("utf-8")),
      ", эмодзи =", len(data))
