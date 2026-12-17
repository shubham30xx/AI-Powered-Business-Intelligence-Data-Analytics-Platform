import numpy as np, pandas as pd

def monthly_series(df: pd.DataFrame) -> pd.Series:
    return df.set_index("order_date")["sales"].resample("MS").sum().asfreq("MS").fillna(0)

def make_features(s: pd.Series) -> pd.DataFrame:
    d = pd.DataFrame({"y": s})
    for l in (1, 2, 3): d[f"lag{l}"] = s.shift(l)
    d["month"] = s.index.month; d["trend"] = np.arange(len(s))
    return d
