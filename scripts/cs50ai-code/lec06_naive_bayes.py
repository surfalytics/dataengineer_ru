# Naive Bayes для тональности отзывов, со сглаживанием и без него.
DATA = [
    ("my grandson loved it so much fun", "pos"),
    ("one of the best games i have played", "pos"),
    ("loved it great fun", "pos"),
    ("so much fun best toy", "pos"),
    ("product broke after a few days", "neg"),
    ("kind of cheap and flimsy not worth it", "neg"),
    ("broke fast cheap", "neg"),
    ("not worth it so bad", "neg"),
]
CLASSES = ["pos", "neg"]


def train(data):
    docs = {c: [set(t.split()) for t, label in data if label == c] for c in CLASSES}
    return {c: len(d) for c, d in docs.items()}, docs


def scores(text, prior, docs, alpha):
    """Для каждого класса: P(класс) * произведение P(слово | класс)."""
    total = sum(prior.values())
    result = {}
    for c in CLASSES:
        p = prior[c] / total
        for w in text.split():
            with_word = sum(w in d for d in docs[c])
            p *= (with_word + alpha) / (prior[c] + 2 * alpha)
        result[c] = p
    return result


def normalize(s):
    z = sum(s.values())
    return {c: (round(v / z, 3) if z else None) for c, v in s.items()}


prior, docs = train(DATA)
for text in ["my grandson loved it", "cheap but fun"]:
    for alpha in (0, 1):
        s = scores(text, prior, docs, alpha)
        raw = {c: float(f"{v:.2e}") for c, v in s.items()}
        print(f"{text!r} alpha={alpha}: сырые {raw} -> {normalize(s)}")
