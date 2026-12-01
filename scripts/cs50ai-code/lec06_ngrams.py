# Токенизация и n-граммы на маленьком тексте.
import re
from collections import Counter

TEXT = ("Mr. Holmes took the pipe. Watson took the notebook. "
        "It was nine o'clock, and Holmes took the notebook again. "
        "Holmes saw the man in the room, and Watson saw the man in the street.")

# Плохая токенизация: режем только по пробелам.
print("split():", TEXT.split()[:8])

# Лучше: слово — это буквы, а апостроф внутри слова остаётся (o'clock).
tokens = re.findall(r"[a-z]+(?:'[a-z]+)?", TEXT.lower())
print("regex:  ", tokens[:8])


def ngrams(items, n):
    """Все n подряд идущих элементов."""
    return list(zip(*[items[i:] for i in range(n)]))


for n in (2, 3):
    counts = Counter(ngrams(tokens, n))
    print(f"n={n}, самые частые:", counts.most_common(3))
