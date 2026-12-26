"""Tests verifying synthetic incident injection, Z-score detection, briefs, and copilot Q&A."""

from __future__ import annotations

from src.anomaly_detector import detect_city_anomalies
from src.copilot import answer_copilot_question, build_incident_brief
from src.data_gen import generate_kpi_data


def test_detects_injected_pune_sla_and_bengaluru_conversion_anomalies() -> None:
    df = generate_kpi_data()
    alerts = detect_city_anomalies(df)
    assert len(alerts) >= 3
    assert any(a.city == "Pune" and a.metric == "sla_breach_pct" for a in alerts)
    assert any(a.city == "Bengaluru" and a.metric == "checkout_conv_pct" for a in alerts)


def test_incident_brief_and_copilot_answer() -> None:
    df = generate_kpi_data()
    alerts = detect_city_anomalies(df)
    brief = build_incident_brief(alerts)
    assert brief.total_alerts == len(alerts)
    assert brief.recommended_actions

    sla_reply = answer_copilot_question("Which city had the worst SLA anomaly?", df, alerts)
    assert "Pune" in sla_reply
    conv_reply = answer_copilot_question("What happened to checkout conversion?", df, alerts)
    assert "Bengaluru" in conv_reply
