# Замыкание атрибутов, поиск ключей и проверка «следует ли зависимость».
# Зависимость — это пара (левая часть, правая часть).
from itertools import combinations


def closure(attrs, fds, trace=False):
    """Все атрибуты, которые определяет набор attrs при зависимостях fds."""
    result = set(attrs)
    changed = True
    while changed:                        # повторяем, пока есть изменения
        changed = False
        for left, right in fds:
            new = set(right) - result
            if set(left) <= result and new:
                result |= new
                changed = True
                if trace:
                    print(f"  {', '.join(left)} -> добавили {', '.join(sorted(new))}")
    return result


def find_keys(all_attrs, fds):
    """Минимальные наборы атрибутов, замыкание которых — все атрибуты."""
    keys = []
    for size in range(1, len(all_attrs) + 1):          # от малых наборов к большим
        for combo in combinations(sorted(all_attrs), size):
            if any(set(k) <= set(combo) for k in keys):
                continue                               # надмножество ключа: пропускаем
            if closure(combo, fds) == set(all_attrs):
                keys.append(combo)
    return keys


def follows(fds, left, right):
    """Следует ли зависимость left -> right из набора fds."""
    return set(right) <= closure(left, fds)


if __name__ == "__main__":
    student = ["ssn", "s_name", "address", "hs_code", "hs_name", "hs_city", "gpa", "priority"]
    fds = [
        (["ssn"], ["s_name", "address", "gpa"]),
        (["gpa"], ["priority"]),
        (["hs_code"], ["hs_name", "hs_city"]),
    ]
    print("Замыкание {ssn, hs_code}:")
    result = closure(["ssn", "hs_code"], fds, trace=True)
    print("Все атрибуты отношения:", result == set(student))
    print("Ключи:", find_keys(student, fds))
    print("ssn -> priority следует:", follows(fds, ["ssn"], ["priority"]))
    print("priority -> gpa следует:", follows(fds, ["priority"], ["gpa"]))
