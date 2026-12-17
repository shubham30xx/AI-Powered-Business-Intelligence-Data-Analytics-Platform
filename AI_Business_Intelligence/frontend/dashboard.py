import os
import pandas as pd, plotly.express as px, requests, streamlit as st

API = os.getenv("API_URL", "http://127.0.0.1:8000")
st.set_page_config("AI Business Intelligence", "📊", layout="wide")
st.markdown("""<style>
.kpi{padding:18px 20px;border-radius:16px;color:#fff;box-shadow:0 6px 18px rgba(0,0,0,.35)}
.kpi h4{margin:0;font-weight:500;opacity:.9;font-size:.85rem;letter-spacing:.04em;text-transform:uppercase}.kpi h2{margin:6px 0 0;font-size:1.9rem}
.k1{background:linear-gradient(135deg,#7C5CFF,#4E8CFF)}.k2{background:linear-gradient(135deg,#00B894,#00CEC9)}
.k3{background:linear-gradient(135deg,#FF7675,#FDCB6E)}.k4{background:linear-gradient(135deg,#E17055,#D63031)}
.k5{background:linear-gradient(135deg,#6C5CE7,#FD79A8)}
.insight{background:#161B26;border-left:4px solid #7C5CFF;padding:10px 14px;border-radius:8px;margin-bottom:8px}
</style>""", unsafe_allow_html=True)
COLORS = px.colors.qualitative.Vivid

def hdr(): return {"Authorization": "Bearer " + st.session_state.token}
@st.cache_data(ttl=30, show_spinner=False)
def _get(token, path, params):
    r = requests.get(f"{API}{path}", params=params, headers={"Authorization": "Bearer " + token}, timeout=120); r.raise_for_status(); return r.json()
def G(path, **p): return _get(st.session_state.token, path, p)
def kpi(col, cls, title, val): col.markdown(f'<div class="kpi {cls}"><h4>{title}</h4><h2>{val}</h2></div>', unsafe_allow_html=True)

# ---------- login ----------
if "token" not in st.session_state:
    st.title("📊 AI Business Intelligence Platform")
    mid = st.columns([1, 1.2, 1])[1]
    with mid:
        u = st.text_input("Username"); p = st.text_input("Password", type="password"); a, b = st.columns(2)
        for btn, ep in ((a.button("Log in", use_container_width=True), "login"), (b.button("Register", use_container_width=True), "register")):
            if btn:
                try: r = requests.post(f"{API}/auth/{ep}", json={"username": u, "password": p}, timeout=30)
                except Exception: st.error(f"Backend not reachable at {API}"); st.stop()
                if r.ok: st.session_state.token = r.json()["token"]; st.session_state.user = u; st.rerun()
                else: st.error(r.json().get("detail", "Error") if r.headers.get("content-type", "").startswith("application/json") else "Error")
    st.stop()

st.title("📊 AI Business Intelligence Platform")
with st.sidebar:
    st.caption(f"👤 {st.session_state.user}")
    if st.button("Log out"): st.session_state.clear(); st.rerun()
    st.header("Data")
    up = st.file_uploader("Upload CSV / Excel", type=["csv", "xlsx", "xls"])
    if up and st.button("Run ETL pipeline", use_container_width=True):
        r = requests.post(f"{API}/upload", files={"file": (up.name, up.getvalue())}, headers=hdr(), timeout=300)
        if r.ok: j = r.json(); st.success(f"Loaded {j['loaded']:,} of {j['total']:,} rows · rejected {j['rejected']}")
        else: st.error(r.json()["detail"])
        st.cache_data.clear()
    ds = G("/datasets")
    if not ds: st.info("Upload a dataset, e.g. data/superstore.csv"); st.stop()
    did = st.selectbox("Dataset", [d["id"] for d in ds], format_func=lambda i: next(f"#{d['id']} · {d['name']}" for d in ds if d["id"] == i))
    cur = next(d for d in ds if d["id"] == did); st.caption(f"{cur['loaded']:,} rows · {cur['rejected']} rejected · {cur['uploaded_at'][:16]}")
    region = st.selectbox("Region", ["All"] + [r["region"] for r in G("/analytics/regions", dataset_id=did)])
    cat = st.selectbox("Category", ["All"] + [c["category"] for c in G("/analytics/categories", dataset_id=did)])
    mo = G("/analytics/monthly", dataset_id=did)
    lo, hi = pd.to_datetime(mo[0]["month"]).date(), (pd.to_datetime(mo[-1]["month"]) + pd.offsets.MonthEnd(0)).date()
    dr = st.date_input("Date range", (lo, hi), min_value=lo, max_value=hi)
    if st.button("🗑 Delete dataset", use_container_width=True):
        requests.delete(f"{API}/datasets/{did}", headers=hdr()); st.cache_data.clear(); st.rerun()

f = {"dataset_id": did}
if region != "All": f["region"] = region
if cat != "All": f["category"] = cat
if len(dr) == 2: f["start"], f["end"] = str(dr[0]), str(dr[1])
try: S = G("/analytics/summary", **f)
except Exception: st.warning("No data for these filters."); st.stop()

t1, t2, t3, t4, t5 = st.tabs(["📈 Overview", "🛍 Products & Customers", "🔮 Forecast", "🎯 Segments & Churn", "🤖 AI Assistant"])
with t1:
    c = st.columns(5)
    kpi(c[0], "k1", "Revenue", f"${S['revenue']:,.0f}"); kpi(c[1], "k2", "Profit", f"${S['profit']:,.0f}")
    kpi(c[2], "k3", "Orders", f"{S['orders']:,}"); kpi(c[3], "k4", "Profit margin", f"{S['margin']}%"); kpi(c[4], "k5", "Customers", f"{S['customers']:,}")
    st.write("")
    mm = pd.DataFrame(G("/analytics/monthly", **f))
    st.plotly_chart(px.line(mm, x="month", y=["sales", "profit"], markers=True, title="Monthly sales & profit trend", color_discrete_sequence=COLORS), use_container_width=True)
    a, b = st.columns(2)
    a.plotly_chart(px.pie(pd.DataFrame(G("/analytics/categories", **f)), names="category", values="revenue", hole=.55, title="Sales by category", color_discrete_sequence=COLORS), use_container_width=True)
    b.plotly_chart(px.bar(pd.DataFrame(G("/analytics/regions", **f)), x="region", y="revenue", color="region", text_auto=".3s", title="Regional performance", color_discrete_sequence=COLORS), use_container_width=True)
with t2:
    p = pd.DataFrame(G("/analytics/products", **f)).sort_values("revenue")
    a, b = st.columns(2)
    a.plotly_chart(px.bar(p, x="revenue", y="product_name", orientation="h", color="profit", title="Top 10 products", color_continuous_scale="Tealgrn"), use_container_width=True)
    sc = pd.DataFrame(G("/analytics/subcategories", **f)); sc[["category", "sub"]] = sc["cat"].str.split(" / ", expand=True)
    b.plotly_chart(px.treemap(sc, path=["category", "sub"], values="revenue", color="profit", color_continuous_scale="RdYlGn", title="Revenue by sub-category (colour = profit)"), use_container_width=True)
    st.subheader("Top customers"); st.dataframe(pd.DataFrame(G("/analytics/customers", **f)), use_container_width=True, hide_index=True)
with t3:
    n = st.slider("Months to forecast", 1, 12, 3)
    if st.button("Run forecast", type="primary"):
        r = requests.post(f"{API}/predict", json={"dataset_id": did, "months": n}, headers=hdr(), timeout=120)
        if not r.ok: st.error(r.json()["detail"])
        else:
            j = r.json(); h = pd.DataFrame(G("/analytics/monthly", dataset_id=did)); pr = pd.DataFrame(j["predictions"])
            fg = px.line(h, x="month", y="sales", title=f"Sales forecast · best model: {j['model']}", color_discrete_sequence=["#7C5CFF"])
            fg.add_scatter(x=pr.month, y=pr.predicted_sales, mode="lines+markers", name="Forecast", line=dict(color="#FF7675", dash="dash"))
            st.plotly_chart(fg, use_container_width=True)
            st.markdown("**Hold-out evaluation (chronological split) — compare with the naive baseline before trusting the model**")
            st.dataframe(pd.DataFrame(j["metrics"]).T, use_container_width=True)
with t4:
    a, b = st.columns(2)
    try:
        seg = pd.DataFrame(G("/ml/segments", **f))
        a.plotly_chart(px.scatter(seg, x="frequency", y="monetary", color="segment", size="monetary", hover_name="customer_name", title="Customer segments (KMeans on RFM)", color_discrete_sequence=COLORS), use_container_width=True)
        b.plotly_chart(px.pie(seg.segment.value_counts().reset_index(), names="segment", values="count", hole=.5, title="Segment sizes", color_discrete_sequence=COLORS), use_container_width=True)
    except Exception: st.info("Not enough customers for segmentation with these filters.")
    try:
        ch = G("/ml/churn", dataset_id=did)
        st.markdown(f"**Churn model** — churned = no purchase in last {ch['window_days']} days · base rate {ch['churn_rate']:.0%} · cross-validated AUC {ch['auc_cv']}")
        st.dataframe(pd.DataFrame(ch["at_risk"]), use_container_width=True, hide_index=True)
    except Exception: st.info("Not enough history to model churn.")
with t5:
    for i in G("/analytics/insights", **f): st.markdown(f'<div class="insight">💡 {i}</div>', unsafe_allow_html=True)
    st.caption("Ask in plain English. Only read-only SELECT queries run, on your own dataset. Try: “Why did sales decrease this quarter?”")
    st.session_state.setdefault("msgs", [])
    for r_, t in st.session_state.msgs: st.chat_message(r_).markdown(t)
    if q := st.chat_input("e.g. Which region performed best?"):
        st.chat_message("user").markdown(q)
        j = requests.post(f"{API}/chat", json={"question": q, "dataset_id": did}, headers=hdr(), timeout=120).json()
        a_ = j.get("answer", str(j)) + (f"\n\n`{j['sql_query']}`" if j.get("sql_query") else "")
        st.chat_message("assistant").markdown(a_); st.session_state.msgs += [("user", q), ("assistant", a_)]
