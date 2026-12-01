def meow(n: int) -> None:
    for _ in range(n):
        print("meow")


def main() -> None:
    number: int = "3"  # как будто input() вернул строку
    try:
        meow(number)
    except TypeError as error:
        print("TypeError:", error)
    meows: str = meow(2)  # meow только печатает и ничего не возвращает
    print("meows =", meows)


main()
