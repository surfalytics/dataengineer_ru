# Три функции потерь на маленьких примерах
# 1) потери 0-1 для классификации: 1 за каждую ошибку
actual = [1, 1, 0, 1, 0, 0, 1, 0, 0, 1]
predicted = [1, 1, 0, 0, 0, 1, 1, 0, 0, 1]
loss01 = sum(1 for a, p in zip(actual, predicted) if a != p)
print("потери 0-1:", loss01, "из", len(actual))

# 2) L1 и L2 для чисел: продажи в долларах
sales = [2800, 3100, 2500, 3000]
model_a = [2900, 3200, 2400, 3100]   # четыре ошибки по 100
model_b = [2800, 3100, 2500, 3400]   # три точных ответа и одна ошибка в 400


def l1(a, p):
    return sum(abs(x - y) for x, y in zip(a, p))


def l2(a, p):
    return sum((x - y) ** 2 for x, y in zip(a, p))


for name, pred in [("модель A", model_a), ("модель B", model_b)]:
    print(f"{name}: L1 = {l1(sales, pred)}, L2 = {l2(sales, pred)}")
