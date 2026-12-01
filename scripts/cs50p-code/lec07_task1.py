# Практика 1: проверка почты в загрузке данных.
import re

# Правила: имя из букв, цифр, _ и точки; домен с любым числом поддоменов;
# окончание com, org, edu или net; регистр не важен.
PATTERN = r"^[\w.]+@(\w+\.)*\w+\.(com|org|edu|net)$"


def is_valid_email(text):
    return re.fullmatch(PATTERN, text, re.IGNORECASE) is not None


cases = [
    ("malan@harvard.edu", True),
    ("Ana.Lopez@Mail.Example.COM", True),
    ("etl_bot@data.example.org", True),
    ("@harvard.edu", False),
    ("malan@harvard", False),
    ("malan@@harvard.edu", False),
    ("my email is malan@harvard.edu", False),
]

passed = 0
for text, expected in cases:
    ok = is_valid_email(text) == expected
    passed += ok
    print("PASS" if ok else "FAIL", text)
print(f"{passed} из {len(cases)} проверок прошли")
