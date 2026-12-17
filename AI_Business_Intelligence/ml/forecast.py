import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def _features(s: pd.Series) -> pd.DataFrame:
    d = pd.DataFrame({"y": s})
    for l in (1, 2, 3): d[f"lag{l}"] = s.shift(l)
    d["month"] = s.index.month; d["trend"] = np.arange(len(s))
    return d

def forecast(monthly: pd.Series, months: int = 3) -> dict:
    s = monthly.asfreq("MS").fillna(0)
    d = _features(s).dropna()
    if len(d) < 8:
        raise ValueError("Need at least ~12 months of history to forecast.")
    cut = int(len(d) * 0.8)  # chronological split
    tr, te = d.iloc[:cut], d.iloc[cut:]
    X = [c for c in d.columns if c != "y"]
    models = {"Linear Regression": LinearRegression(), "Random Forest": RandomForestRegressor(200, random_state=42)}
    metrics = {"Naive baseline": {
        "MAE": mean_absolute_error(te.y, te.lag1), "RMSE": mean_squared_error(te.y, te.lag1) ** .5, "R2": r2_score(te.y, te.lag1)}}
    for n, m in models.items():
        m.fit(tr[X], tr.y); p = m.predict(te[X])
        metrics[n] = {"MAE": mean_absolute_error(te.y, p), "RMSE": mean_squared_error(te.y, p) ** .5, "R2": r2_score(te.y, p)}
    best = min(models, key=lambda n: metrics[n]["MAE"])
    model = models[best]; model.fit(d[X], d.y)
    hist = list(s.values); idx = s.index[-1]; out = []
    for i in range(months):
        idx = idx + pd.offsets.MonthBegin(1)
        row = pd.DataFrame([{"lag1": hist[-1], "lag2": hist[-2], "lag3": hist[-3], "month": idx.month, "trend": len(hist)}])[X]
        v = float(max(model.predict(row)[0], 0)); hist.append(v)
        out.append({"month": idx.strftime("%Y-%m"), "predicted_sales": round(v, 2)})
    return {"model": best, "metrics": {k: {a: round(b, 3) for a, b in v.items()} for k, v in metrics.items()}, "predictions": out}
