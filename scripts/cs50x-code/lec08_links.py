# Текст ссылки и её адрес — разные вещи. Находим ссылки, где они не совпадают.
from html.parser import HTMLParser
from urllib.parse import urlsplit

PAGE = """
Visit <a href="https://www.harvard.edu/">Harvard</a>.
Or <a href="https://www.yale.edu/">Harvard</a>.
Docs: <a href="https://docs.python.org/3/">Python docs</a>.
"""


class LinkFinder(HTMLParser):
    def __init__(self):
        super().__init__()
        self.href = None
        self.links = []   # пары (текст, адрес)

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")

    def handle_data(self, data):
        if self.href is not None:
            self.links.append((data, self.href))
            self.href = None


finder = LinkFinder()
finder.feed(PAGE)
for text, href in finder.links:
    host = urlsplit(href).hostname
    first_word = text.split()[0].lower()
    verdict = "ok" if first_word in host else "ПРОВЕРЬТЕ: текст и адрес не похожи"
    print(f"{text!r:<14} -> {host:<17} {verdict}")
