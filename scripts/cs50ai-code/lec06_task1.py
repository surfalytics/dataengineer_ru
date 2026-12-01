# Задача 1: какое слово чаще всего идёт после "the" и с какой вероятностью.
from collections import Counter

text = "the cat sat on the mat the cat ate the fish"
tokens = text.split()
after_the = Counter(b for a, b in zip(tokens, tokens[1:]) if a == "the")
total = sum(after_the.values())
word, count = after_the.most_common(1)[0]
print(dict(after_the))
print(f"после 'the' чаще всего '{word}': {count} из {total} = {count / total}")
