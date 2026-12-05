#!/usr/bin/env python3
"""Chapter 3 (TD learning, Q-learning, n-step) diagrams. Usage: ch03_diagrams.py [name ...]  (no args = all)"""
from excb import N, E, Z, T, run_all

D = {}
GRAY = "#495057"

# ---------- MC vs DP vs TD: what each method uses as the target of the update ----------
D["ch03-td-update"] = dict(items=[
    N("mc", "Monte Carlo\nждём конца эпизода,\nцель = G (весь return)", 0, 0, "p", 300, 120),
    N("dp", "Динамическое\nпрограммирование\nцель = r + γ·V(s')\nнужна модель среды", 380, 0, "y", 300, 120),
    N("td", "TD-обучение\nцель = r + γ·V(s')\nодин реальный шаг,\nмодель не нужна", 760, 0, "g", 300, 120),
    N("mcp", "+ учимся на опыте\n− ждём конец эпизода", 0, 220, "n", 300, 90),
    N("dpp", "+ обновляем на каждом шаге\n− нужны вероятности переходов", 380, 220, "n", 300, 90),
    N("tdp", "+ опыт и каждый шаг\n(выбираем лучшее от двух)", 760, 220, "n", 300, 90),
], edges=[E("mc", "mcp"), E("dp", "dpp"), E("td", "tdp")])

# ---------- Cliff: two paths (cells coloured by path) ----------
def cell(i, r, c, text, k):
    return N(f"c{r}{c}", text, 20 + c * 110, 20 + r * 90, k, 100, 80)

_cliff_items = [Z("Сетка 4 × 6 (в коде 4 × 12): утёс — нижний ряд между S и G", 0, -20, 680, 410)]
for r in range(4):
    for c in range(6):
        if r == 3 and c == 0:
            _cliff_items.append(cell(0, r, c, "S\nстарт", "pu"))
        elif r == 3 and c == 5:
            _cliff_items.append(cell(0, r, c, "G\nцель", "pu"))
        elif r == 3:
            _cliff_items.append(cell(0, r, c, "утёс\n−100", "n"))
        elif r == 2:
            _cliff_items.append(cell(0, r, c, "→" if c < 5 else "↓", "r"))
        elif r == 0:
            _cliff_items.append(cell(0, r, c, "→" if c < 5 else "↓", "g"))
        elif c == 0:
            _cliff_items.append(cell(0, r, c, "↑", "g"))
        elif c == 5:
            _cliff_items.append(cell(0, r, c, "↓", "g"))
        else:
            _cliff_items.append(cell(0, r, c, "", "n"))
_cliff_items += [
    T("Красный путь (Q-learning): вдоль края утёса, короче, но рискованно.", 20, 400, 20, "#e03131"),
    T("Зелёный путь (SARSA): через верхний ряд, дальше от края, безопаснее.", 20, 435, 20, "#2f9e44"),
]
D["ch03-cliff-paths"] = dict(items=_cliff_items, edges=[])

# ---------- n-step: where the bootstrap happens ----------
D["ch03-nstep"] = dict(items=[
    N("s0", "Состояние st\nобновляем его", 0, 0, "p", 210, 90),
    N("s1", "st+1", 300, 0, "p", 210, 90),
    N("s2", "st+2", 600, 0, "p", 210, 90),
    N("end", "конец эпизода", 940, 0, "p", 210, 90),
    N("t1", "1 шаг (TD):\nr + γ·Q(st+1)", 300, 230, "g", 210, 100),
    N("t2", "2 шага:\nr + γr' + γ²·Q(st+2)", 600, 230, "y", 210, 100),
    N("tmc", "до конца (Monte Carlo):\nтолько реальные r", 940, 230, "r", 210, 100),
], edges=[E("s0", "s1", "r"), E("s1", "s2", "r'"), E("s2", "end", "r''"),
          E("s1", "t1", "оценка Q"), E("s2", "t2", "оценка Q"), E("end", "tmc", "оценки нет")])

# ---------- eligibility trace: the TD error goes back along the trace ----------
D["ch03-eligibility"] = dict(items=[
    N("a", "Состояние A", 0, 0, "p", 200, 90),
    N("b", "Состояние B", 330, 0, "p", 200, 90),
    N("c", "Состояние C", 660, 0, "p", 200, 90),
    N("g", "Цель:\nвознаграждение 1\nошибка δ = 1", 990, 0, "y", 220, 100),
    N("za", "след 0,25\nобновление 0,25·δ·α", 0, 220, "q", 200, 100),
    N("zb", "след 0,5\nобновление 0,5·δ·α", 330, 220, "q", 200, 100),
    N("zc", "след 1\nобновление 1·δ·α", 660, 220, "q", 200, 100),
    T("След затухает в γ·λ раз на каждом шаге (здесь γ = 1, λ = 0,5). Чем давнее состояние, тем меньше ему достаётся.", 0, 360, 18, GRAY),
], edges=[E("a", "b"), E("b", "c"), E("c", "g"), E("a", "za"), E("b", "zb"), E("c", "zc")])

if __name__ == "__main__":
    run_all(D)
