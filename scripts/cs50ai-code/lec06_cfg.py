# Мини-разборщик контекстно-свободной грамматики: находит ВСЕ деревья разбора.
from itertools import product

# Правила: слева нетерминал, справа варианты, чем его можно заменить.
RULES = {
    "S": [["NP", "VP"]],
    "NP": [["N"], ["D", "N"], ["D", "N", "PP"]],
    "VP": [["V"], ["V", "NP"], ["V", "NP", "PP"]],
    "PP": [["P", "NP"]],
}
# Словарь: какие слова может породить терминальный символ.
LEX = {
    "D": {"the", "a"},
    "N": {"she", "dog", "city", "binoculars"},
    "V": {"saw", "walked"},
    "P": {"with"},
}


def splits(parts, words):
    """Все способы разрезать список слов на len(parts) непустых кусков."""
    if len(parts) == 1:
        return [[words]]
    return [[words[:i]] + rest
            for i in range(1, len(words))
            for rest in splits(parts[1:], words[i:])]


def trees(symbol, words):
    """Все деревья, в которых symbol порождает ровно эти слова."""
    if symbol in LEX:
        ok = len(words) == 1 and words[0] in LEX[symbol]
        return [(symbol, words[0])] if ok else []
    found = []
    for rhs in RULES[symbol]:
        for chunks in splits(rhs, words):
            variants = [trees(s, w) for s, w in zip(rhs, chunks)]
            found += [(symbol, *combo) for combo in product(*variants)]
    return found


def show(tree):
    """Дерево в виде скобок: (S (NP ...) (VP ...))."""
    if isinstance(tree[1], str):
        return f"({tree[0]} {tree[1]})"
    return "(" + tree[0] + " " + " ".join(show(t) for t in tree[1:]) + ")"


for text in ["she walked", "she saw the dog with the binoculars", "city the saw"]:
    found = trees("S", text.split())
    print(f"{text!r}: разборов {len(found)}")
    for t in found:
        print("  ", show(t))
