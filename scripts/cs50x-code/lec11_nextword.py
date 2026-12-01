# Игрушечная языковая модель: считаем, какое слово чаще идёт после контекста.
import random
from collections import Counter, defaultdict

corpus = """
the capital of France is Paris
the capital of Italy is Rome
the capital of Massachusetts is Boston
the capital of Texas is Austin
the capital of Texas is Houston
""".strip().split("\n")


def train(n):
    """Для каждого контекста из n слов считаем, какие слова идут следом."""
    table = defaultdict(Counter)
    for line in corpus:
        words = line.split()
        for i in range(n, len(words)):
            table[tuple(words[i - n:i])][words[i]] += 1
    return table


def next_word_probs(table, context):
    counts = table[tuple(context)]
    total = sum(counts.values())
    return {w: round(c / total, 2) for w, c in counts.items()}


print("контекст из 1 слова:", next_word_probs(train(1), ["is"]))
print("контекст из 3 слов:", next_word_probs(train(3), ["of", "Texas", "is"]))

rng = random.Random(0)
for n in (1, 3):
    table = train(n)
    answers = []
    for _ in range(6):
        context = ["of", "France", "is"][-n:]
        probs = next_word_probs(table, context)
        answers.append(rng.choices(list(probs), weights=probs.values())[0])
    print(f"контекст {n}: the capital of France is ... {answers}")
