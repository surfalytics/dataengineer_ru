balance = 0


def main():
    print("Balance:", balance)  # читать глобальную переменную можно
    try:
        deposit(100)
    except UnboundLocalError as error:
        print("Ошибка:", error)


def deposit(n):
    balance += n  # присваивание делает balance локальной переменной


if __name__ == "__main__":
    main()
