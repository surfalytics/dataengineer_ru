# Задача 4: шифр Цезаря на Python. Буква — это код, сдвигаем код по кругу.

def rotate(c, key):
    # сдвигает букву на key мест по кругу, остальные символы не трогает
    if c.isupper():
        return chr(ord("A") + (ord(c) - ord("A") + key) % 26)
    if c.islower():
        return chr(ord("a") + (ord(c) - ord("a") + key) % 26)
    return c


def encrypt(text, key):
    return "".join(rotate(c, key) for c in text)


plain = "Attack at Dawn, CS50!"
secret = encrypt(plain, 3)
print("открытый текст:", plain)
print("шифртекст:     ", secret)
print("расшифровка:   ", encrypt(secret, -3))
print("код 'A' и 'D': ", ord("A"), ord("D"))
