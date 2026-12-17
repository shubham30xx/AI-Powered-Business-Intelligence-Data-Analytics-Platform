import joblib
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from ml.preprocessing import make_features

def train(series, dataset_id: int) -> dict:
    d = make_features(series).dropna()
    if len(d) < 12: raise ValueError("Need at least ~15 months of history to forecast.")
    cut = int(len(d) * 0.8); tr, te = d.iloc[:cut], d.iloc[cut:]  # chronological split
    X = [c for c in d.columns if c != "y"]
    sc = lambda y, p: {"MAE": mean_absolute_error(y, p), "RMSE": mean_squared_error(y, p) ** .5, "R2": r2_score(y, p)}
    metrics = {"Naive baseline": sc(te.y, te.lag1)}
    models = {"Linear Regression": LinearRegression(), "Random Forest": RandomForestRegressor(200, random_state=42)}
    for n, m in models.items():
        m.fit(tr[X], tr.y); metrics[n] = sc(te.y, m.predict(te[X]))
    best = min(models, key=lambda n: metrics[n]["MAE"])
    models[best].fit(d[X], d.y)
    bundle = {"model": models[best], "features": X, "name": best,
              "metrics": {k: {a: round(float(b), 3) for a, b in v.items()} for k, v in metrics.items()}}
    joblib.dump(bundle, f"models/forecast_{dataset_id}.pkl")
    return bundle
