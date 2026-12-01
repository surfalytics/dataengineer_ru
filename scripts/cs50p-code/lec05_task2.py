def format_summary(orders):
    total = sum(order["amount"] for order in orders)
    return f"заказов: {len(orders)}, сумма: {total:.2f}"


def test_summary():
    orders = [{"amount": 10.5}, {"amount": 20}, {"amount": 4.25}]
    assert format_summary(orders) == "заказов: 3, сумма: 34.75"


def test_empty():
    assert format_summary([]) == "заказов: 0, сумма: 0.00"


def main():
    print(format_summary([{"amount": 10.5}, {"amount": 20}]))


for name, func in list(globals().items()):
    if name.startswith("test_"):
        func()
        print("PASS", name)

main()
