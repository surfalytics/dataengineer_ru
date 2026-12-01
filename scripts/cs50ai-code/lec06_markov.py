# Цепь Маркова для текста: следующее слово зависит от последних order слов.
import random
from collections import defaultdict

CORPUS = """to be or not to be that is the question
whether it is nobler in the mind to suffer the slings and arrows
or to take arms against a sea of troubles and by opposing end them
to die to sleep no more and by a sleep to say we end the heartache
to sleep perchance to dream ay there is the rub"""


def train(tokens, order):
    """Для каждых order слов подряд запоминаем, какие слова шли после них."""
    model = defaultdict(list)
    for i in range(len(tokens) - order):
        model[tuple(tokens[i:i + order])].append(tokens[i + order])
    return model


def generate(model, start, steps, rng):
    words = list(start)
    for _ in range(steps):
        options = model.get(tuple(words[-len(start):]))
        if not options:          # из этого слова никуда не ходили: конец
            break
        words.append(rng.choice(options))
    return " ".join(words)


tokens = CORPUS.split()
for order in (1, 2):
    model = train(tokens, order)
    rng = random.Random(7)
    print(f"order={order}, вариантов после 'to': {len(model.get(('to',), []))}"
          if order == 1 else f"order={order}, контекстов: {len(model)}")
    for _ in range(3):
        print("  ", generate(model, tokens[:order], 12, rng))
