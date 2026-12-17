import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

def rfm(df, end=None):
    end = end or df.order_date.max()
    return df.groupby("customer_id").agg(customer_name=("customer_name", "first"), recency=("order_date", lambda x: (end - x.max()).days),
                                         frequency=("order_id", "nunique"), monetary=("sales", "sum"))

def segment(df):
    r = rfm(df)
    if len(r) < 10: raise ValueError("Need at least 10 customers for segmentation.")
    Z = StandardScaler().fit_transform(np.log1p(r[["recency", "frequency", "monetary"]]))
    r["cluster"] = KMeans(4, n_init=10, random_state=42).fit_predict(Z)
    order = r.groupby("cluster").monetary.mean().sort_values(ascending=False).index  # segments ranked by average spend
    names = dict(zip(order, ["Top spenders", "Regulars", "Occasional", "Low value"]))
    r["segment"] = r.cluster.map(names)
    return r.round(2).reset_index().drop(columns="cluster")
