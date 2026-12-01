# Задача 5: индекс Колман-Лиау для короткого текста.
# index = 0.0588 * L - 0.296 * S - 15.8
# L — букв на 100 слов, S — предложений на 100 слов.

text = (
    "Congratulations! Today is your day. "
    "You're off to Great Places! You're off and away!"
)

letters = sum(1 for c in text if c.isalpha())
words = len(text.split())
sentences = sum(1 for c in text if c in ".!?")

L = letters / words * 100
S = sentences / words * 100
index = 0.0588 * L - 0.296 * S - 15.8

print("букв:", letters)
print("слов:", words)
print("предложений:", sentences)
print("индекс:", round(index, 2))
if index < 1:
    print("Before Grade 1")
elif index >= 16:
    print("Grade 16+")
else:
    print("Grade", round(index))
