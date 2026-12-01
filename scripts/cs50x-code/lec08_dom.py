# Браузер читает HTML сверху вниз и строит дерево (DOM). Мы строим такое же дерево на Python.
from html.parser import HTMLParser

PAGE = """<!DOCTYPE html>
<html lang="en">
    <head>
        <title>hello, title</title>
    </head>
    <body>
        <h1>hello, body</h1>
        <ul>
            <li>foo</li>
            <li>bar</li>
        </ul>
        <img alt="photo of bridge" src="bridge.png">
    </body>
</html>
"""

EMPTY_TAGS = {"img", "br", "input", "meta", "link"}   # у них нет закрывающего тега


class TreePrinter(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.elements = 0

    def handle_starttag(self, tag, attrs):
        shown = "".join(f' {key}="{value}"' for key, value in attrs)
        print("  " * self.depth + f"<{tag}{shown}>")
        self.elements += 1
        if tag not in EMPTY_TAGS:
            self.depth += 1

    def handle_endtag(self, tag):
        self.depth -= 1

    def handle_data(self, data):
        if data.strip():
            print("  " * self.depth + repr(data.strip()))


parser = TreePrinter()
parser.feed(PAGE)
print("элементов:", parser.elements)
