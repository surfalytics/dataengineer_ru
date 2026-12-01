# Задача 1: собрать адрес поиска из параметров и разобрать его обратно.
from urllib.parse import urlencode, urlsplit, parse_qs


def build_url(base, **params):
    return f"{base}?{urlencode(params)}"


url = build_url("https://www.example.com/search", q="cats", lang="ru")
print(url)
print(parse_qs(urlsplit(url).query))

# пробелы и русские буквы браузер кодирует сам
url2 = build_url("https://www.example.com/search", q="кошки и собаки")
print(url2)
print(parse_qs(urlsplit(url2).query)["q"][0])
