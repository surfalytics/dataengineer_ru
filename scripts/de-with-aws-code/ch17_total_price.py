"""Глава 17: пример CodeWhisperer: колонка total_price. Локальная версия на pandas."""
import pandas as pd

df = pd.DataFrame({"item": ["a", "b", "c"], "quantity": [2, 5, 1], "price": [9.5, 3.0, 20.0]})

# Add a column to calculate the total price
df["total_price"] = df["quantity"] * df["price"]
print(df.to_string(index=False))
