# stdin: 3


def main():
    x = int(input())
    print(f"{x} в квадрате: {square(x)}")


def square(n):
    return n * n


if __name__ == "__main__":
    main()
