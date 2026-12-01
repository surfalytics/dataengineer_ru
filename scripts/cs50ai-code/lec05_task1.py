# Задача 1: нейрон для «x1 И НЕ x2».
def step(z):
    return 1 if z >= 0 else 0


w0, w1, w2 = -1, 1, -1
print("x1 x2  выход")
for x1 in (0, 1):
    for x2 in (0, 1):
        print(f" {x1}  {x2}    {step(w0 + w1 * x1 + w2 * x2)}")
