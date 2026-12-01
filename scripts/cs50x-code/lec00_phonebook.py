# Лекция 0: псевдокод поиска в телефонной книге, записанный на Python.
# Строки комментариев — шаги псевдокода из лекции.

book = sorted([
    "Alice", "Bob", "Carol", "David", "Eve", "Frank", "Grace",
    "Heidi", "Ivan", "John Harvard", "Kate", "Liam", "Mary",
    "Nina", "Oscar", "Peter", "Quinn", "Rose", "Sam", "Tina",
])


def find(book, person):
    left, right = 0, len(book) - 1
    while left <= right:                         # цикл: «вернуться к шагу 3»
        middle = (left + right) // 2             # открыть книгу посередине
        page = book[middle]
        print("  смотрим:", page)                # посмотреть на страницу
        if page == person:                       # условие: человек на странице?
            return "звоним: " + person
        elif person < page:                      # он раньше в книге?
            right = middle - 1                   # берём левую половину
        else:                                    # он позже в книге
            left = middle + 1                    # берём правую половину
    return "такого человека нет"                 # остался последний случай: выйти


for name in ("John Harvard", "Zed"):
    print("Ищем", name)
    print(" ", find(book, name))
