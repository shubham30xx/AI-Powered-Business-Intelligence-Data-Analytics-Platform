import pandas as pd
from sqlalchemy import text
from database.connection import engine
from database.models import Dataset

def load(df: pd.DataFrame, user_id: int, name: str, file_hash: str, total: int) -> int:
    with engine.begin() as con:
        did = con.execute(Dataset.__table__.insert().values(user_id=user_id, name=name, file_hash=file_hash, total=total,
              loaded=len(df), rejected=total - len(df), status="success")).inserted_primary_key[0]
        c = df.drop_duplicates(["customer_id", "region"])[["customer_id", "customer_name", "segment", "region"]].assign(dataset_id=did)
        p = df.drop_duplicates(["product_id", "product_name"])[["product_id", "product_name", "category", "sub_category"]].assign(dataset_id=did)
        c.to_sql("customers", con, if_exists="append", index=False, chunksize=1000)
        p.to_sql("products", con, if_exists="append", index=False, chunksize=1000)
        cm = pd.read_sql(text("SELECT id AS customer_pk, customer_id, region FROM customers WHERE dataset_id=:d"), con, params={"d": did})
        pm = pd.read_sql(text("SELECT id AS product_pk, product_id, product_name FROM products WHERE dataset_id=:d"), con, params={"d": did})
        o = df.merge(cm, on=["customer_id", "region"]).merge(pm, on=["product_id", "product_name"]).assign(dataset_id=did)
        o[["dataset_id", "order_id", "order_date", "ship_date", "customer_pk", "product_pk", "sales", "profit", "quantity", "discount"]] \
            .to_sql("orders", con, if_exists="append", index=False, chunksize=1000)
    return did
