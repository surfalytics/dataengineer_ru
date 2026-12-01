balance = 0


def main():
    print("Balance:", balance)
    deposit(100)
    withdraw(50)
    print("Balance:", balance)
    shadow()
    print("После shadow:", balance)


def deposit(n):
    global balance  # говорим: balance — глобальная, её и меняем
    balance += n


def withdraw(n):
    global balance
    balance -= n


def shadow():
    balance = 999  # без global это новая локальная переменная
    print("Внутри shadow:", balance)


if __name__ == "__main__":
    main()
