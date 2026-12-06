"""Глава 15: как сократить память в notebook: нужные типы и категории вместо строк."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(15)
n = 100_000
df = pd.DataFrame({
    "qty": rng.integers(1, 50, n).astype("int64"),
    "price": rng.integers(1, 1000, n).astype("float64"),
    "status": rng.choice(["new", "paid", "shipped", "returned"], n).astype(object),
})
before = df.memory_usage(deep=True).sum()

small = df.assign(
    qty=df["qty"].astype("int8"),
    price=df["price"].astype("float32"),
    status=df["status"].astype("category"),
)
after = small.memory_usage(deep=True).sum()

print("до, МБ:", round(before / 1e6, 1))
print("после, МБ:", round(after / 1e6, 1))
print("меньше в", round(before / after), "раз")
