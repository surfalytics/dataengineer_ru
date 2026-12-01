# Проверка почты без модуля re: четыре версии и входы, которые их обманывают.

def v1(email):
    return "@" in email


def v2(email):
    return "@" in email and "." in email


def v3(email):
    username, domain = email.split("@")
    return bool(username) and "." in domain


def v4(email):
    username, domain = email.split("@")
    return bool(username) and domain.endswith(".edu")


tests = ["malan@harvard.edu", "@", "@.", "malan@.edu", "a@b@c.edu"]

print(f"{'вход':<20}{'v1':<8}{'v2':<8}{'v3':<8}{'v4':<8}")
for text in tests:
    cells = []
    for check in (v1, v2, v3, v4):
        try:
            cells.append(str(check(text)))
        except ValueError:
            cells.append("ошибка")
    print(f"{text:<20}" + "".join(f"{c:<8}" for c in cells))
