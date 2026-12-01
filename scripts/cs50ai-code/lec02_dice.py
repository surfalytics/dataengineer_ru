"""Два кубика: возможные миры, условная вероятность, независимость."""
from fractions import Fraction
from itertools import product

worlds = list(product(range(1, 7), repeat=2))  # пары (красный, синий): 36 миров


def p(event):
    """Вероятность события = доля миров, где оно верно (миры равновероятны)."""
    return Fraction(sum(1 for w in worlds if event(w)), len(worlds))


print("миров:", len(worlds))
print("P(сумма = 12) =", p(lambda w: sum(w) == 12))
print("P(сумма = 7)  =", p(lambda w: sum(w) == 7))

# условная вероятность: P(a | b) = P(a и b) / P(b)
def a(w): return sum(w) == 12
def b(w): return w[0] == 6
print("P(сумма = 12 | красный = 6) =", p(lambda w: a(w) and b(w)) / p(b))

# независимость: P(x и y) == P(x) * P(y)
def red6(w): return w[0] == 6
def blue6(w): return w[1] == 6
def red4(w): return w[0] == 4
both = p(lambda w: red6(w) and blue6(w))
print("красный 6 и синий 6: P(и) =", both, "P(x)*P(y) =", p(red6) * p(blue6), "-> независимы")
both = p(lambda w: red6(w) and red4(w))
print("красный 6 и красный 4: P(и) =", both, "P(x)*P(y) =", p(red6) * p(red4), "-> зависимы")
