# Разбираем URL на части: протокол, хост, домен, TLD, путь, параметры.
from urllib.parse import urlsplit, parse_qs


def describe(url):
    parts = urlsplit(url)
    host = parts.hostname
    labels = host.split(".")
    print(url)
    print("  протокол:", parts.scheme)
    print("  хост    :", host)
    if len(labels) > 1:
        print("  домен   :", ".".join(labels[-2:]))
        print("  TLD     :", labels[-1])
    default = {"http": 80, "https": 443}[parts.scheme]
    print("  порт    :", parts.port or f"{default} (по умолчанию)")
    print("  путь    :", parts.path or "/")
    print("  параметры:", parse_qs(parts.query))


describe("https://www.example.com/folder/file.html")
describe("http://example.com")
describe("https://www.google.com/search?q=cats&hl=ru")
describe("http://localhost:8080/index.html")
