def yell_loop(*words):
    uppercased = []
    for word in words:
        uppercased.append(word.upper())
    print(*uppercased)


def yell_map(*words):
    print(*map(str.upper, words))


def yell_comprehension(*words):
    print(*[word.upper() for word in words])


yell_loop("this", "is", "python")
yell_map("this", "is", "python")
yell_comprehension("this", "is", "python")

orders = [
    {"id": 1, "status": "paid", "amount": 120},
    {"id": 2, "status": "new", "amount": 80},
    {"id": 3, "status": "paid", "amount": 45},
    {"id": 4, "status": "paid", "amount": 300},
]

# list comprehension с условием
paid_ids = [order["id"] for order in orders if order["status"] == "paid"]
print(paid_ids)

# то же самое через filter и lambda
paid = filter(lambda order: order["status"] == "paid", orders)
by_amount = sorted(paid, key=lambda order: order["amount"], reverse=True)
print([order["id"] for order in by_amount])

# условие внутри выражения: if/else слева от for
labels = ["big" if order["amount"] >= 100 else "small" for order in orders]
print(labels)
