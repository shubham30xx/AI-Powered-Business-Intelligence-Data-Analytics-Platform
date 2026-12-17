import os, joblib, pandas as pd
from ml.preprocessing import monthly_series
from ml.train import train

def predict(df, dataset_id: int, months: int = 3) -> dict:
    s = monthly_series(df); path = f"models/forecast_{dataset_id}.pkl"
    b = joblib.load(path) if os.path.exists(path) else train(s, dataset_id)
    hist = list(s.values); idx = s.index[-1]; out = []
    for _ in range(months):
        idx = idx + pd.offsets.MonthBegin(1)
        row = pd.DataFrame([{"lag1": hist[-1], "lag2": hist[-2], "lag3": hist[-3], "month": idx.month, "trend": len(hist)}])[b["features"]]
        v = float(max(b["model"].predict(row)[0], 0)); hist.append(v)
        out.append({"month": idx.strftime("%Y-%m"), "predicted_sales": round(v, 2)})
    return {"model": b["name"], "metrics": b["metrics"], "predictions": out}
