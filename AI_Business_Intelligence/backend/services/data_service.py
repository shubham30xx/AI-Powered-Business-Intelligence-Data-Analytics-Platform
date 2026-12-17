import pandas as pd
from fastapi import HTTPException
from sqlalchemy import text
from database.connection import engine

JOINED = """SELECT o.order_id, o.order_date, o.ship_date, c.customer_id, c.customer_name, c.segment, c.region,
 p.product_name, p.category, p.sub_category, o.sales, o.profit, o.quantity, o.discount
 FROM orders o JOIN customers c ON o.customer_pk = c.id JOIN products p ON o.product_pk = p.id WHERE o.dataset_id = :d"""

def get_frame(uid, dataset_id, region=None, category=None, start=None, end=None) -> pd.DataFrame:
    with engine.connect() as con:  # ownership check: users only see their own datasets
        if not con.execute(text("SELECT 1 FROM datasets WHERE id=:d AND user_id=:u"), {"d": dataset_id, "u": uid}).first():
            raise HTTPException(404, "Dataset not found")
    q, p = JOINED, {"d": dataset_id}
    if region: q += " AND c.region = :r"; p["r"] = region
    if category: q += " AND p.category = :c"; p["c"] = category
    df = pd.read_sql(text(q), engine, params=p, parse_dates=["order_date", "ship_date"])
    if start: df = df[df.order_date >= start]
    if end: df = df[df.order_date <= end]
    if df.empty: raise HTTPException(404, "No data for the selected filters")
    return df
