from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import cross_val_predict
import pandas as pd
from ml.segmentation import rfm

def churn(df, window: int = 180) -> dict:
    """Churned = no purchase in the last `window` days. Features are built only from data before that cutoff."""
    cut = df.order_date.max() - pd.Timedelta(days=window)
    f = rfm(df[df.order_date <= cut], end=cut)
    f["churned"] = (~f.index.isin(df[df.order_date > cut].customer_id)).astype(int)
    if len(f) < 30 or f.churned.nunique() < 2: raise ValueError("Not enough history to model churn.")
    X = f[["recency", "frequency", "monetary"]]
    p = cross_val_predict(RandomForestClassifier(200, random_state=42, class_weight="balanced"), X, f.churned, cv=5, method="predict_proba")[:, 1]
    f["churn_probability"] = p.round(3)
    top = f.sort_values("churn_probability", ascending=False).head(15).reset_index()
    return {"window_days": window, "churn_rate": round(float(f.churned.mean()), 3), "auc_cv": round(float(roc_auc_score(f.churned, p)), 3),
            "at_risk": top[["customer_id", "customer_name", "recency", "frequency", "monetary", "churn_probability"]].round(2).to_dict("records")}
