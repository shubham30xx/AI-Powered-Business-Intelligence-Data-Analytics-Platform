"""Natural language -> SQL -> validate -> execute read-only on an in-memory copy of the user's own dataset (with row + time limits)."""
import re, sqlite3, time
import pandas as pd
from ai.llm import get_llm

FORBIDDEN = re.compile(r"\b(drop|delete|update|insert|alter|create|attach|pragma|replace|truncate|grant|vacuum)\b", re.I)
SCHEMA = ("sales(order_id, order_date, customer_id, customer_name, segment, region, product_name, category, "
          "sub_category, sales, profit, quantity, discount)")
RULES = [
    (r"total (sales|revenue)|revenue", "SELECT ROUND(SUM(sales),2) AS total_revenue FROM sales"),
    (r"profit", "SELECT product_name, ROUND(SUM(profit),2) AS profit FROM sales GROUP BY product_name ORDER BY profit DESC LIMIT 5"),
    (r"region", "SELECT region, ROUND(SUM(sales),2) AS revenue FROM sales GROUP BY region ORDER BY revenue DESC"),
    (r"categor", "SELECT category, ROUND(SUM(sales),2) AS revenue FROM sales GROUP BY category ORDER BY revenue DESC"),
    (r"customer", "SELECT customer_name, ROUND(SUM(sales),2) AS revenue FROM sales GROUP BY customer_name ORDER BY revenue DESC LIMIT 5"),
    (r"product", "SELECT product_name, ROUND(SUM(sales),2) AS revenue FROM sales GROUP BY product_name ORDER BY revenue DESC LIMIT 5"),
    (r"orders?", "SELECT COUNT(DISTINCT order_id) AS orders FROM sales"),
]

def validate(sql: str) -> str:
    sql = re.sub(r"```(sql)?", "", sql).strip().rstrip(";").strip()
    if not sql.lower().startswith("select") or ";" in sql or FORBIDDEN.search(sql):
        raise ValueError("Only a single read-only SELECT query is allowed.")
    return sql if re.search(r"\blimit\b", sql, re.I) else sql + " LIMIT 100"

def execute(df: pd.DataFrame, sql: str, timeout: float = 5.0) -> pd.DataFrame:
    con = sqlite3.connect(":memory:")
    df.assign(order_date=df.order_date.astype(str)).to_sql("sales", con, index=False)
    end = time.time() + timeout
    con.set_progress_handler(lambda: 1 if time.time() > end else 0, 10000)
    try: return pd.read_sql(sql, con)
    finally: con.close()

def generate_sql(question: str):
    llm = get_llm()
    if llm:
        try: return llm.invoke(f"Write ONE SQLite SELECT query for table {SCHEMA}. Return only SQL.\nQuestion: {question}").content, "llm"
        except Exception: pass
    return next((s for p, s in RULES if re.search(p, question, re.I)), None), "rules"

def run(df, question):
    sql, mode = generate_sql(question)
    if not sql: return {"status": "unsupported", "answer": "Try asking about revenue, profit, regions, categories, products, customers or orders."}
    sql = validate(sql); res = execute(df, sql)
    return {"status": "success", "mode": mode, "sql_query": sql, "rows": res.to_dict("records"),
            "answer": res.head(10).to_markdown(index=False) if not res.empty else "No results."}
