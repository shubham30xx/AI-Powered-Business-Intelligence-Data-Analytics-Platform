# Architecture
```
User uploads dataset -> FastAPI -> ETL (Pandas) -> MySQL (users, datasets, customers, products, orders)
                                                     |-> Analytics (SQL JOIN + Pandas) -> Streamlit/Plotly dashboard
                                                     |-> ML (forecast, RFM segmentation, churn)
                                                     |-> LLM chatbot (NL -> validated read-only SQL)
```
Streamlit talks to FastAPI only over REST. Every endpoint except `/`, `/health`, `/auth/*` needs a Bearer token; datasets are private per user.
