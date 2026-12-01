import math

# Пары (a, b) со всеми сочетаниями знаков
pairs = [(7, 2), (-7, 2), (7, -2), (-7, -2)]

print("  a    b |    / |   // |    % | как в C: / и %")
for a, b in pairs:
    true_div = a / b              # всегда float
    floor_div = a // b            # округление вниз, к минус бесконечности
    mod = a % b                   # знак как у делителя
    c_div = int(a / b)            # отбрасывание дроби, как в C
    c_mod = int(math.fmod(a, b))  # остаток как в C: знак как у делимого

    # Закон Python: a == (a // b) * b + a % b
    assert a == floor_div * b + mod
    print(f"{a:3} {b:4} | {true_div:4} | {floor_div:4} | {mod:4} | {c_div:3} {c_mod:3}")
