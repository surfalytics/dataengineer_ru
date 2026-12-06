# Порог решения: precision (точность) и recall (полнота) тянут в разные стороны
scores = [0.95, 0.90, 0.80, 0.70, 0.65, 0.60, 0.40, 0.35, 0.30, 0.20]  # ответы модели
labels = [1, 1, 1, 0, 1, 0, 1, 0, 0, 0]                               # правда

def metrics(threshold):
    pred = [int(s >= threshold) for s in scores]
    tp = sum(1 for p, y in zip(pred, labels) if p and y)
    fp = sum(1 for p, y in zip(pred, labels) if p and not y)
    fn = sum(1 for p, y in zip(pred, labels) if not p and y)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1

print("порог  precision  recall    F1")
for t in (0.3, 0.5, 0.75, 0.9):
    p, r, f = metrics(t)
    print(f"{t:<6} {p:<10.2f} {r:<9.2f} {f:.2f}")
