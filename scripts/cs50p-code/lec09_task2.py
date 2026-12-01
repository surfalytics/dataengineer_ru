# args: --min 100 --top 2
import argparse

orders = [
    {"id": 1, "amount": 120},
    {"id": 2, "amount": 80},
    {"id": 3, "amount": 45},
    {"id": 4, "amount": 300},
    {"id": 5, "amount": 150},
]

parser = argparse.ArgumentParser(prog="top_orders.py", description="Самые крупные заказы")
parser.add_argument("--min", type=int, default=0, help="минимальная сумма")
parser.add_argument("--top", type=int, default=3, help="сколько заказов показать")
args = parser.parse_args()

big = [order for order in orders if order["amount"] >= args.min]
big = sorted(big, key=lambda order: order["amount"], reverse=True)
for place, order in enumerate(big[: args.top], start=1):
    print(place, "заказ", order["id"], "сумма", order["amount"])
