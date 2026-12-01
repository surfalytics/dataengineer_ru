# Достаём имя пользователя из ссылки: пять версий, от простой к точной.
import re


def v_replace(url):
    return url.replace("https://twitter.com/", "")


def v_prefix(url):
    return url.removeprefix("https://twitter.com/")


def v_sub(url):
    return re.sub(r"^(https?://)?(www\.)?twitter\.com/", "", url)


def v_search(url):
    if m := re.search(r"^https?://(?:www\.)?twitter\.com/(.+)$", url, re.IGNORECASE):
        return m.group(1)


def v_final(url):
    if m := re.search(r"^https?://(?:www\.)?twitter\.com/([a-z0-9_]+)", url, re.IGNORECASE):
        return m.group(1)


versions = [v_replace, v_prefix, v_sub, v_search, v_final]
inputs = [
    "https://twitter.com/davidjmalan",
    "http://www.twitter.com/davidjmalan",
    "twitter.com/davidjmalan",
    "my username is https://twitter.com/davidjmalan",
    "https://twitter.com/davidjmalan/?lang=en",
    "https://google.com/",
]

for url in inputs:
    print(url)
    for func in versions:
        print(f"  {func.__name__:<10}{func(url)!r}")

# Номер группы: обычная скобка считается, даже если она нужна только для ?
m = re.search(r"^https?://(www\.)?twitter\.com/(.+)$", "https://www.twitter.com/davidjmalan")
print()
print(m.groups())
