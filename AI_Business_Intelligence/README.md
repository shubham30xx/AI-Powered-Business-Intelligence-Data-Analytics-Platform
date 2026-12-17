# AI-Powered Business Intelligence & Data Analytics Platform
Upload CSV/Excel → ETL → MySQL → analytics API → interactive Streamlit dashboard → ML (forecast, segmentation, churn) → LLM chatbot.

**Stack:** Python 3.11 · FastAPI · MySQL · SQLAlchemy · Pandas/NumPy · Plotly · Scikit-learn · LangChain + LLM API · Streamlit · Pytest · Postman · Docker

## Dataset
`data/superstore.csv` / `.xlsx` — the Sample Superstore Orders sheet (9,994 rows; Kaggle "Superstore Dataset"), downloaded from the public GitHub repo `afcks/SampleData`.

## Run (local)
```
python -m venv .venv && .\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env        # set DATABASE_URL password, SECRET_KEY, optional LLM_API_KEY
# MySQL:  CREATE DATABASE business_intelligence;
uvicorn backend.main:app --reload       # Swagger: http://127.0.0.1:8000/docs
streamlit run frontend/dashboard.py     # http://localhost:8501

```
Register in the dashboard → upload `data/superstore.csv` → explore. Run `docker compose up --build` for all three containers. Tests: `pytest -q`. Postman: import `docs/postman_collection.json`.

## Features
ETL with validation, de-duplication, rejected-row logs (`logs/`), duplicate-file blocking · per-user datasets · SQL JOIN analytics · filters (date/region/category) · forecast (Linear Regression vs Random Forest vs naive baseline, chronological split, MAE/RMSE/R²) · KMeans RFM segments · churn model (cross-validated) · chatbot: NL→SQL, single read-only SELECT, row/time limits, runs on the user's own dataset only · auto insights and "why did sales change" analysis. Without `LLM_API_KEY` the chatbot uses rule-based SQL.

## Future improvements
JWT/refresh tokens, Alembic migrations, scheduled ETL, cloud deployment with a managed database.
