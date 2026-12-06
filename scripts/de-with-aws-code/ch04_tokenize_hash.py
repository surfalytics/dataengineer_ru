import hashlib
import random

# Игрушечная tokenization: токены случайные, настоящие значения лежат только в vault
rng = random.Random(42)
vault = {}  # token -> настоящее значение (в жизни это отдельная защищённая система)


def tokenize(value):
    token = "tok_" + "".join(rng.choice("0123456789abcdef") for _ in range(8))
    vault[token] = value
    return token


def detokenize(token):
    return vault[token]


rows = [("John Smith", 120), ("Anna Lee", 75)]
safe_rows = [(tokenize(name), amount) for name, amount in rows]
print("в озере:", safe_rows)
print("detokenize:", detokenize(safe_rows[0][0]))

# Hash без соли: атакующий хеширует все известные имена и ищет совпадение
def sha(value):
    return hashlib.sha256(value.encode()).hexdigest()


leaked_hash = sha("John Smith")
known_names = ["Anna Lee", "John Smith", "Maria Ivanova"]
lookup = {sha(name): name for name in known_names}
print("sha256:", leaked_hash[:16] + "...")
print("атака по словарю:", lookup.get(leaked_hash))
print("атака на токен:", lookup.get(safe_rows[0][0]))
