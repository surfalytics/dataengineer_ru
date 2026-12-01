# Задача 2: Naive Bayes для spam и ham со сглаживанием Лапласа (alpha=1).
DATA = [
    ("win free prize now", "spam"),
    ("free money now", "spam"),
    ("claim your free prize", "spam"),
    ("meeting at noon", "ham"),
    ("lunch at noon", "ham"),
    ("project notes attached", "ham"),
]
review = "free noon"
alpha = 1

n = {c: sum(label == c for _, label in DATA) for c in ("spam", "ham")}
score = {}
for c in n:
    p = n[c] / len(DATA)
    for w in review.split():
        with_word = sum(w in t.split() for t, label in DATA if label == c)
        p *= (with_word + alpha) / (n[c] + 2 * alpha)
    score[c] = p
total = sum(score.values())
for c, p in score.items():
    print(f"{c}: сырое {p:.4f}, вероятность {p / total:.3f}")
