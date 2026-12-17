import os, tempfile
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/t.db"
import pandas as pd
from fastapi.testclient import TestClient
from backend.main import app
from etl.transform import transform

c = TestClient(app)
def user(name):
    r = c.post("/auth/register", json={"username": name, "password": "secret1"}); assert r.status_code == 200
    return {"Authorization": "Bearer " + r.json()["token"]}

def test_transform_rejects_bad_rows():
    df = pd.read_csv("data/superstore.csv").head(50)
    df.loc[0, "Order Date"] = "not-a-date"; df = pd.concat([df, df.iloc[[1]]])
    good, bad = transform(df)
    assert len(bad) == 1 and len(good) == 49

def test_missing_columns():
    c_h = user("user0"); r = c.post("/upload", files={"file": ("x.csv", b"a,b\n1,2")}, headers=c_h); assert r.status_code == 400

def test_auth_required():
    assert c.get("/datasets").status_code == 401 and c.post("/auth/login", json={"username": "nobody", "password": "secret1"}).status_code == 401

def test_full_flow_and_isolation():
    h = user("alice"); f = lambda: ("superstore.csv", open("data/superstore.csv", "rb"))
    r = c.post("/upload", files={"file": f()}, headers=h); assert r.status_code == 200, r.text
    d = r.json()["dataset_id"]; assert r.json()["loaded"] > 9000
    assert c.post("/upload", files={"file": f()}, headers=h).status_code == 400          # duplicate blocked
    q = {"dataset_id": d}
    assert c.get("/analytics/summary", params=q, headers=h).json()["revenue"] > 2_000_000
    assert len(c.get("/analytics/regions", params=q, headers=h).json()) == 4
    assert len(c.get("/analytics/monthly", params={**q, "region": "West"}, headers=h).json()) >= 40
    p = c.post("/predict", json={**q, "months": 3}, headers=h).json(); assert len(p["predictions"]) == 3
    assert len(c.get("/ml/segments", params=q, headers=h).json()) > 500
    assert "auc_cv" in c.get("/ml/churn", params=q, headers=h).json()
    assert c.post("/chat", json={**q, "question": "Which region performed best?"}, headers=h).json()["status"] == "success"
    assert "quarter" in c.post("/chat", json={**q, "question": "Why did sales decrease this quarter?"}, headers=h).json()["answer"].lower()
    b = user("bob"); assert c.get("/analytics/summary", params=q, headers=b).status_code == 404   # other users can't see it
    assert c.delete(f"/datasets/{d}", headers=h).status_code == 200

def test_sql_validation():
    from ai.sql_agent import validate
    import pytest
    for bad in ["DROP TABLE sales", "SELECT 1; DELETE FROM sales", "UPDATE sales SET sales=0"]:
        with pytest.raises(ValueError): validate(bad)
    assert validate("SELECT * FROM sales").endswith("LIMIT 100")
