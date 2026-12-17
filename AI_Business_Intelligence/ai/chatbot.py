import re
import pandas as pd
from ai import sql_agent
from ai.llm import get_llm

def _delta(df, col):
    q = df.assign(q=df.order_date.dt.to_period("Q")); qs = sorted(q.q.unique())[-2:]
    g = q[q.q.isin(qs)].pivot_table(index=col, columns="q", values="sales", aggfunc="sum").fillna(0)
    return qs, (g[qs[1]] - g[qs[0]]).sort_values()

def explain_change(df) -> str:
    q = df.assign(q=df.order_date.dt.to_period("Q")).groupby("q").sales.sum()
    if len(q) < 2: return "Need at least two quarters of data."
    a, b = q.iloc[-2], q.iloc[-1]; pct = (b - a) / a * 100
    lines = [f"Sales in {q.index[-1]} were {b:,.0f} vs {a:,.0f} in {q.index[-2]} ({pct:+.1f}%)."]
    for col in ["category", "region"]:
        _, d = _delta(df, col); w, bst = d.index[0], d.index[-1]
        lines.append(f"By {col}: biggest decline in **{w}** ({d.iloc[0]:+,.0f}); biggest gain in **{bst}** ({d.iloc[-1]:+,.0f}).")
    lines.append("_Note: the latest quarter may be incomplete if the data ends mid-quarter._")
    return "\n\n".join(lines)

def insights(df) -> list:
    m = df.set_index("order_date").sales.resample("MS").sum()
    top = lambda c: df.groupby(c).sales.sum().idxmax()
    out = [f"Top category by revenue: {top('category')}.", f"Best region: {top('region')}.", f"Best-selling product: {top('product_name')}.",
           f"Most profitable sub-category: {df.groupby('sub_category').profit.sum().idxmax()}."]
    if len(m) > 1: out.append(f"Last month vs previous: {(m.iloc[-1]-m.iloc[-2])/m.iloc[-2]*100:+.1f}% revenue.")
    low = df.groupby("sub_category").profit.sum(); neg = low[low < 0]
    if len(neg): out.append(f"Loss-making sub-categories: {', '.join(neg.index)}.")
    return out

def ask(df: pd.DataFrame, question: str) -> dict:
    if re.search(r"\bwhy\b|decreas|declin|dropp?ed|increas", question, re.I):
        return {"status": "success", "mode": "analysis", "answer": explain_change(df)}
    r = sql_agent.run(df, question); llm = get_llm()
    if llm and r["status"] == "success":
        try: r["answer"] = llm.invoke(f"Question: {question}\nSQL result: {r['rows'][:20]}\nAnswer briefly using the numbers.").content
        except Exception: pass
    return r
