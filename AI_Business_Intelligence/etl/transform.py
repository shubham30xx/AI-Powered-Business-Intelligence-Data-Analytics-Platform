import pandas as pd
REQ = ["Order ID", "Order Date", "Customer ID", "Customer Name", "Product Name", "Category", "Region", "Sales", "Profit", "Quantity"]
OPT = {"Ship Date": None, "Segment": "Consumer", "Sub-Category": "General", "Product ID": None, "Discount": 0}

def validate(df):
    missing = [c for c in REQ if c not in df.columns]
    if missing: raise ValueError(f"Missing required columns: {missing}")

def transform(df):
    """Returns (clean_df, rejected_df). Rejected = invalid rows; exact duplicates are dropped."""
    validate(df); df = df.copy()
    for c, d in OPT.items():
        if c not in df: df[c] = d
    df["Product ID"] = df["Product ID"].fillna(df["Product Name"])
    df = df.drop_duplicates()
    for c in ["Order Date", "Ship Date"]: df[c] = pd.to_datetime(df[c], errors="coerce")
    for c in ["Sales", "Profit", "Quantity", "Discount"]: df[c] = pd.to_numeric(df[c], errors="coerce")
    for c in ["Customer ID", "Customer Name", "Product Name", "Category", "Region", "Segment", "Sub-Category", "Order ID"]:
        df[c] = df[c].astype("string").str.strip()
    bad = df[["Order ID", "Order Date", "Customer ID", "Sales", "Quantity"]].isna().any(axis=1) | (df["Sales"] < 0)
    good = df[~bad].copy()
    good["Profit"] = good["Profit"].fillna(0); good["Discount"] = good["Discount"].fillna(0)
    good.columns = [c.lower().replace("-", "_").replace(" ", "_") for c in good.columns]
    return good, df[bad]
