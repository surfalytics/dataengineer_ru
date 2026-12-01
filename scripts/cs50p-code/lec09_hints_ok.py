def meow(n: int) -> str:
    return "meow\n" * n


def clean_amount(raw: str) -> float:
    return float(raw.replace(",", ".").strip())


number: int = int("3")
meows: str = meow(number)
print(meows, end="")
print(clean_amount(" 12,5 "))
