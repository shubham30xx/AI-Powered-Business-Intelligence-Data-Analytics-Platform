import numpy as np, pandas as pd
rng = np.random.default_rng(7)
n = 6000
dates = pd.to_datetime("2021-01-01") + pd.to_timedelta(rng.integers(0, 1460, n), unit="D")
cat = rng.choice(["Technology", "Furniture", "Office Supplies"], n, p=[.3, .25, .45])
prod = {"Technology": ["Smart Phone", "Laptop", "Monitor", "Headset"], "Furniture": ["Office Chair", "Desk", "Bookcase"],
        "Office Supplies": ["Binder", "Paper Pack", "Printer Ink", "Stapler"]}
qty = rng.integers(1, 8, n)
base = np.where(cat == "Technology", 220, np.where(cat == "Furniture", 160, 35))
season = 1 + .35 * np.isin(dates.month, [11, 12]) + .1 * (dates.year - 2021)
sales = (base * qty * season * rng.uniform(.7, 1.3, n)).round(2)
pd.DataFrame({"Order ID": [f"ORD-{i//2:05d}" for i in range(n)], "Order Date": dates, "Customer Name": rng.choice([f"Customer {i}" for i in range(1, 151)], n),
  "Product Name": [rng.choice(prod[c]) for c in cat], "Category": cat, "Region": rng.choice(["West", "East", "Central", "South"], n, p=[.32, .28, .22, .18]),
  "Sales": sales, "Profit": (sales * rng.normal(.15, .12, n)).round(2), "Quantity": qty}).sort_values("Order Date").to_csv("data/superstore_sample.csv", index=False)
print("data/superstore_sample.csv created")
