def summary(df):
    s, p = df.sales.sum(), df.profit.sum()
    return {"revenue": round(s, 2), "profit": round(p, 2), "orders": int(df.order_id.nunique()), "quantity": int(df.quantity.sum()),
            "customers": int(df.customer_id.nunique()), "margin": round(p / s * 100, 2) if s else 0}

def group(df, col, n=None):
    g = df.groupby(col).agg(revenue=("sales", "sum"), profit=("profit", "sum")).round(2).sort_values("revenue", ascending=False)
    return g.head(n).reset_index().to_dict("records")

def monthly(df):
    m = df.set_index("order_date").resample("MS").agg({"sales": "sum", "profit": "sum"}).round(2)
    return [{"month": i.strftime("%Y-%m"), **r} for i, r in m.iterrows()]
