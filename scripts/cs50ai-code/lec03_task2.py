"""Задача 2: линейное программирование. Сколько часов арендовать два типа серверов."""
import scipy.optimize

# S: 0.20 $/ч, 2 CPU, 4 GB.  L: 0.50 $/ч, 8 CPU, 8 GB.
# Нужно не меньше 64 CPU и 100 GB. Часов S не больше 40, часов L не больше 20.
result = scipy.optimize.linprog(
    c=[0.20, 0.50],
    A_ub=[[-2, -8], [-4, -8]],            # «>= » превращаем в «<=» умножением на -1
    b_ub=[-64, -100],
    bounds=[(0, 40), (0, 20)],
)
if result.success:
    s, l = result.x
    print(f"S: {s:.2f} ч, L: {l:.2f} ч, цена за час: ${result.fun:.2f}")
    print("CPU:", 2 * s + 8 * l, " GB:", 4 * s + 8 * l)
else:
    print("нет решения")
