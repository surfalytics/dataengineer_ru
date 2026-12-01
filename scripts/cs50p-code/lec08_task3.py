# Задача 3: наследование и super() в загрузчиках данных
class Source:
    def __init__(self, path):
        if not path:
            raise ValueError("Missing path")
        self.path = path

    def describe(self):
        return f"{self.kind()} source: {self.path}"

    def kind(self):
        return "generic"


class CsvSource(Source):
    def __init__(self, path, delimiter=","):
        super().__init__(path)
        self.delimiter = delimiter

    def kind(self):                       # переопределяем метод родителя
        return f"csv (delimiter {self.delimiter!r})"


class JsonSource(Source):
    def kind(self):
        return "json"


for source in [CsvSource("orders.csv", ";"), JsonSource("events.json"), Source("raw.bin")]:
    print(source.describe())
try:
    CsvSource("")
except ValueError as err:
    print("ошибка:", err)
