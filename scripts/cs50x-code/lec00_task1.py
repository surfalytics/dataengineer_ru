# Задача 1: переведите число в двоичную запись из восьми бит.
# Не используйте bin() и format(): идите по весам 128, 64, ..., 1.

def to_binary(number):
    bits = ""
    weight = 128
    while weight >= 1:
        if number >= weight:
            bits += "1"
            number -= weight
        else:
            bits += "0"
        weight //= 2
    return bits


for n in (5, 65, 255):
    print(n, "->", to_binary(n))
