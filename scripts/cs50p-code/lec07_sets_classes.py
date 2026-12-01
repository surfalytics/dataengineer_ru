# Наборы символов и классы символов: шаблон становится строже.
import re

patterns = {
    "точка": r"^.+@.+\.edu$",
    "[^@]": r"^[^@]+@[^@]+\.edu$",
    "набор": r"^[a-zA-Z0-9_]+@[a-zA-Z0-9_]+\.edu$",
    r"\w": r"^\w+@\w+\.edu$",
}
inputs = [
    "malan@harvard.edu",
    "malan@@@harvard.edu",
    "my email is malan@harvard.edu",
    "david_malan@harvard.edu",
    "a.b@harvard.edu",
]

print(f"{'вход':<32}" + "".join(f"{name:<8}" for name in patterns))
for text in inputs:
    marks = ["да" if re.search(p, text) else "-" for p in patterns.values()]
    print(f"{text:<32}" + "".join(f"{m:<8}" for m in marks))

# \w и набор [a-zA-Z0-9_] совпадают на ASCII, но не на кириллице
ascii_same = all(
    bool(re.fullmatch(r"\w", c)) == bool(re.fullmatch(r"[a-zA-Z0-9_]", c))
    for c in map(chr, range(128))
)
print()
print("одинаково на ASCII:", ascii_same)
print(r"\w видит 'ж':", bool(re.fullmatch(r"\w", "ж")))
print("набор видит 'ж':", bool(re.fullmatch(r"[a-zA-Z0-9_]", "ж")))
