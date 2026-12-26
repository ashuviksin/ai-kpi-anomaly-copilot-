"""Interactive Streamlit KPI Monitoring Dashboard + Anomaly Copilot."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.anomaly_detector import detect_city_anomalies
from src.copilot import answer_copilot_question, build_incident_brief
from src.data_gen import generate_kpi_data

st.set_page_config(page_title="AI KPI Anomaly Copilot", page_icon="📊", layout="wide")
st.title("📊 AI KPI Monitoring & Anomaly Detection Copilot")
st.caption("50 synthetic hyperlocal clusters • Rolling 14-day Z-score alerts • Structured incident briefs & Q&A")

df = generate_kpi_data()
warn_z = st.sidebar.slider("Warning Z-score threshold", 1.8, 4.0, 2.5, 0.1)
alerts = detect_city_anomalies(df, warn_z=warn_z)
brief = build_incident_brief(alerts)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Active Alerts", brief.total_alerts)
c2.metric("Critical Alerts", brief.critical_count)
c3.metric("Total Orders (45d)", f"{int(df['orders'].sum()):,}")
c4.metric("Avg AOV", f"INR {df['aov_inr'].mean():.0f}")

st.info(brief.headline)

tab_dash, tab_copilot = st.tabs(["KPI Trends & Alerts", "Incident Copilot Chat"])

with tab_dash:
    metric_pick = st.selectbox(
        "Metric Trend by City",
        ["sla_breach_pct", "avg_fulfillment_min", "checkout_conv_pct", "cancel_pct", "orders"],
    )
    pivot = df.groupby(["date", "city"])[metric_pick].mean().unstack()
    st.line_chart(pivot)

    st.subheader("Detected Anomaly Alerts")
    st.dataframe(pd.DataFrame([a.model_dump() for a in alerts]), use_container_width=True)

    st.subheader("Structured Executive Brief (JSON)")
    st.json(brief.model_dump())

with tab_copilot:
    if "kpi_chat" not in st.session_state:
        st.session_state.kpi_chat = []
    for m in st.session_state.kpi_chat:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
    q = st.chat_input("Ask: 'Give me an incident brief', 'critical anomalies', 'worst SLA city', or 'checkout conversion'")
    if q:
        st.session_state.kpi_chat.append({"role": "user", "content": q})
        st.session_state.kpi_chat.append({"role": "assistant", "content": answer_copilot_question(q, df, alerts)})
        st.rerun()
