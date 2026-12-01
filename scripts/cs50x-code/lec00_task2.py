# Задача 2: сделайте строчные буквы заглавными без upper().
# Подсказка: заглавная буква на 32 меньше строчной. Остальные символы не трогаем.

def to_upper(text):
    result = ""
    for ch in text:
        if "a" <= ch <= "z":
            result += chr(ord(ch) - 32)
        else:
            result += ch
    return result


text = "cs50x"
print(text, "->", to_upper(text))
print("Коды:", [ord(ch) for ch in to_upper(text)])
